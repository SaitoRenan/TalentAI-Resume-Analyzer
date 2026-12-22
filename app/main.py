import os
from pathlib import Path

import pymupdf
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, JSONResponse

from app.schemas import CandidateProfile, MatchRequest, MatchResponse, ResumeMatchResponse
from app.services.analyzer import analyze_resume, match_resume_to_job

load_dotenv()


def read_upload_limit_mb() -> int:
    value = os.getenv("MAX_UPLOAD_SIZE_MB") or "5"
    if not value.isdecimal() or int(value) == 0:
        raise RuntimeError("MAX_UPLOAD_SIZE_MB must be a whole number greater than zero.")
    return int(value)


MAX_UPLOAD_BYTES = read_upload_limit_mb() * 1024 * 1024
INDEX_PAGE = Path(__file__).parent / "static" / "index.html"

app = FastAPI(
    title="TalentAI Resume Analyzer",
    description="An AI-assisted API for resume information extraction and explainable job-skill matching.",
    version="1.3.0",
)


@app.middleware("http")
async def reject_large_requests(request: Request, call_next):
    """Refuse big uploads by their declared size, before the body is received."""
    declared = request.headers.get("content-length", "")
    # The extra 64 KB leaves room for the job description and the form fields.
    if declared.isdecimal() and int(declared) > MAX_UPLOAD_BYTES + 64 * 1024:
        return JSONResponse(status_code=413, content={"detail": "File exceeds the upload size limit."})
    return await call_next(request)


@app.get("/health", tags=["system"])
def health_check():
    return {"status": "ok", "service": "TalentAI Resume Analyzer"}


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(INDEX_PAGE)


async def read_resume_text(file: UploadFile) -> str:
    """Validate the uploaded PDF and return its text. The API does not keep the file after the request."""
    content = await file.read(MAX_UPLOAD_BYTES + 1)

    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds the upload size limit.")
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if not content.startswith(b"%PDF-"):
        raise HTTPException(status_code=415, detail="The uploaded file is not a valid PDF.")

    text = await run_in_threadpool(extract_pdf_text, content)
    if not text.strip():
        raise HTTPException(status_code=422, detail="No readable text found. Scanned PDFs require OCR.")
    return text


def extract_pdf_text(content: bytes) -> str:
    try:
        with pymupdf.open(stream=content, filetype="pdf") as document:
            if document.needs_pass:
                raise HTTPException(status_code=422, detail="The PDF is password-protected.")
            return "\n".join(page.get_text() for page in document)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail="The PDF could not be read.") from exc


@app.post("/api/v1/resumes/analyze", response_model=CandidateProfile, tags=["resumes"])
async def analyze_resume_file(file: UploadFile = File(...)):
    text = await read_resume_text(file)
    # The LLM call blocks, so it runs in a thread to keep the API responsive.
    return await run_in_threadpool(analyze_resume, text)


@app.post("/api/v1/resumes/match", response_model=ResumeMatchResponse, tags=["matching"])
async def match_resume_file(
    file: UploadFile = File(...),
    job_description: str = Form(min_length=20, max_length=20_000),
):
    text = await read_resume_text(file)
    profile = await run_in_threadpool(analyze_resume, text)
    return {"profile": profile, "match": match_resume_to_job(text, job_description)}


@app.post("/api/v1/matches", response_model=MatchResponse, tags=["matching"])
def match_resume(request: MatchRequest):
    return match_resume_to_job(request.resume_text, request.job_description)
