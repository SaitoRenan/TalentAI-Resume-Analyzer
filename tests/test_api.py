import pymupdf
import pytest
from fastapi.testclient import TestClient

from app.main import MAX_UPLOAD_BYTES, app, read_upload_limit_mb
from app.services.analyzer import match_resume_to_job

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_match_returns_explainable_skill_overlap():
    result = match_resume_to_job(
        "Python developer with FastAPI and Docker experience.",
        "Looking for Python, FastAPI, Docker and PostgreSQL skills.",
    )
    assert result["match_score"] == 75.0
    assert set(result["matched_skills"]) == {"python", "fastapi", "docker"}
    assert result["missing_skills"] == ["postgresql"]


def test_match_endpoint_validates_payload():
    response = client.post(
        "/api/v1/matches",
        json={
            "resume_text": "too short",
            "job_description": "also too short",
        },
    )
    assert response.status_code == 422


def test_resume_endpoint_rejects_non_pdf():
    response = client.post(
        "/api/v1/resumes/analyze",
        files={"file": ("resume.txt", b"hello world", "text/plain")},
    )
    assert response.status_code == 415


def _pdf(text, **save_options):
    document = pymupdf.open()
    document.new_page().insert_text((50, 60), text)
    return document.tobytes(**save_options)


def _upload(content):
    return client.post(
        "/api/v1/resumes/analyze",
        files={"file": ("resume.pdf", content, "application/pdf")},
    )


def test_resume_endpoint_analyzes_pdf():
    response = _upload(_pdf("Ana Souza\nJunior Developer\nPython, C#, SQL."))
    assert response.status_code == 200
    assert response.json()["skills"] == ["c#", "python", "sql"]
    assert response.json()["extraction_method"] == "baseline"


def test_resume_endpoint_rejects_pdf_without_text():
    assert _upload(_pdf("")).status_code == 422


def test_resume_endpoint_rejects_password_protected_pdf():
    content = _pdf("secret", encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="1234", owner_pw="1234")
    response = _upload(content)
    assert response.status_code == 422
    assert "password" in response.json()["detail"]


def test_readme_example():
    response = client.post(
        "/api/v1/matches",
        json={
            "resume_text": "Python developer with FastAPI, SQL and Docker experience.",
            "job_description": "We are looking for a Python engineer with FastAPI, PostgreSQL and Docker.",
        },
    )
    assert response.json()["match_score"] == 75.0
    assert response.json()["missing_skills"] == ["postgresql"]


def test_index_page_is_served():
    response = client.get("/")
    assert response.status_code == 200
    assert "TalentAI" in response.text


def test_match_pdf_against_job():
    response = client.post(
        "/api/v1/resumes/match",
        files={"file": ("resume.pdf", _pdf("Ana Souza\nPython, SQL."), "application/pdf")},
        data={"job_description": "We need Python, SQL, Docker and AWS experience."},
    )
    body = response.json()
    assert response.status_code == 200
    assert body["match"]["match_score"] == 50.0
    assert body["match"]["missing_skills"] == ["aws", "docker"]
    assert body["profile"]["skills"] == ["python", "sql"]


def test_match_pdf_requires_a_job_description():
    response = client.post(
        "/api/v1/resumes/match",
        files={"file": ("resume.pdf", _pdf("Python"), "application/pdf")},
        data={"job_description": "short"},
    )
    assert response.status_code == 422


def test_resume_endpoint_rejects_corrupted_pdf():
    assert _upload(b"%PDF-1.7 not really a pdf").status_code in (400, 422)


def test_oversized_upload_is_rejected():
    assert _upload(b"%PDF-" + b"0" * MAX_UPLOAD_BYTES).status_code == 413
    assert _upload(b"%PDF-" + b"0" * (MAX_UPLOAD_BYTES * 2)).status_code == 413


@pytest.mark.parametrize("value", ["abc", "0.5", "0", "-1"])
def test_invalid_upload_limit_stops_the_startup(monkeypatch, value):
    monkeypatch.setenv("MAX_UPLOAD_SIZE_MB", value)
    with pytest.raises(RuntimeError):
        read_upload_limit_mb()


def test_empty_upload_limit_uses_the_default(monkeypatch):
    monkeypatch.setenv("MAX_UPLOAD_SIZE_MB", "")
    assert read_upload_limit_mb() == 5
