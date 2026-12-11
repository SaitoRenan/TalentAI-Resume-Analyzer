from fastapi.testclient import TestClient

from app.main import app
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
