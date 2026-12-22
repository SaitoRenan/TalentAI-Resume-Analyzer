from pydantic import BaseModel, Field


class MatchRequest(BaseModel):
    resume_text: str = Field(min_length=30, max_length=50_000)
    job_description: str = Field(min_length=20, max_length=20_000)


class CandidateProfile(BaseModel):
    skills: list[str] = Field(default_factory=list)
    summary: str = Field(max_length=1_000)
    education: list[str] = Field(default_factory=list)
    experience: list[str] = Field(default_factory=list)
    extraction_method: str


class MatchResponse(BaseModel):
    match_score: float = Field(ge=0, le=100)
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    detected_resume_skills: list[str] = Field(default_factory=list)
    job_required_skills: list[str] = Field(default_factory=list)
    explanation: str


class ResumeMatchResponse(BaseModel):
    profile: CandidateProfile
    match: MatchResponse
