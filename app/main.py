import os

import pymupdf
from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool

from app.schemas import CandidateProfile, MatchRequest, MatchResponse
from app.services.analyzer import analyze_resume, match_resume_to_job

load_dotenv()

app = FastAPI(
    title="TalentAI Resume Analyzer",
    description="An AI-assisted API for resume information extraction and explainable job-skill matching.",
    version="1.2.0",
)


@app.get("/health", tags=["system"])
def health_check():
    return {"status": "ok", "service": "TalentAI Resume Analyzer"}


@app.post("/api/v1/resumes/analyze", response_model=CandidateProfile, tags=["resumes"])
async def analyze_resume_file(file: UploadFile = File(...)):
    max_size = int(os.getenv("MAX_UPLOAD_SIZE_MB", "5")) * 1024 * 1024
    content = await file.read(max_size + 1)

    if len(content) > max_size:
        raise HTTPException(status_code=413, detail="File exceeds the upload size limit.")
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if not content.startswith(b"%PDF-"):
        raise HTTPException(status_code=415, detail="The uploaded file is not a valid PDF.")

    try:
        with pymupdf.open(stream=content, filetype="pdf") as document:
            if document.needs_pass:
                raise HTTPException(status_code=422, detail="The PDF is password-protected.")
            if document.page_count == 0:
                raise HTTPException(status_code=422, detail="The PDF has no pages.")
            text = "\n".join(page.get_text() for page in document)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail="The PDF could not be read.") from exc

    if not text.strip():
        raise HTTPException(status_code=422, detail="No readable text found. Scanned PDFs require OCR.")

    # The LLM call blocks, so it runs in a thread to keep the API responsive.
    return await run_in_threadpool(analyze_resume, text)


@app.post("/api/v1/matches", response_model=MatchResponse, tags=["matching"])
def match_resume(request: MatchRequest):
    return match_resume_to_job(request.resume_text, request.job_description)
