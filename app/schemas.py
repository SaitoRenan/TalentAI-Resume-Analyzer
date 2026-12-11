from pydantic import BaseModel, Field


class MatchRequest(BaseModel):
    resume_text: str = Field(min_length=30, max_length=50_000)
    job_description: str = Field(min_length=20, max_length=20_000)


class CandidateProfile(BaseModel):
    skills: list[str]
    summary: str
    education: list[str] = []
    experience: list[str] = []
    extraction_method: str


class MatchResponse(BaseModel):
    match_score: float
    matched_skills: list[str]
    missing_skills: list[str]
    detected_resume_skills: list[str]
    job_required_skills: list[str]
    explanation: str
