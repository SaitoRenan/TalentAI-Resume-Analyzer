#!/usr/bin/env python3
"""Deterministic, explainable resume/job keyword overlap. Reads JSON from stdin."""
import json
import re
import sys

SKILL_TERMS = {
    "c#", ".net", "asp.net", "java", "javascript", "typescript", "python",
    "sql", "postgresql", "mysql", "mongodb", "fastapi", "django", "flask",
    "rest", "restful api", "docker", "kubernetes", "git", "github",
    "machine learning", "deep learning", "natural language processing",
    "nlp", "artificial intelligence", "generative ai", "llm", "openai",
    "pytorch", "tensorflow", "scikit-learn", "pandas", "numpy",
    "html", "css", "react", "node.js", "aws", "azure", "linux",
}


def find_terms(text):
    normalized = text.lower()
    found = []
    for term in sorted(SKILL_TERMS, key=len, reverse=True):
        # Allow punctuation after a term (e.g. "Docker.") while preserving
        # boundaries around tokens such as C# and .NET.
        pattern = r"(?<![a-z0-9+#])" + re.escape(term) + r"(?![a-z0-9+#])"
        if re.search(pattern, normalized):
            found.append(term)
    return sorted(set(found))


def analyze(resume_text, job_description):
    resume_skills = find_terms(resume_text)
    job_skills = find_terms(job_description)
    matched = sorted(set(resume_skills) & set(job_skills))
    missing = sorted(set(job_skills) - set(resume_skills))
    score = round(len(matched) / len(job_skills) * 100, 1) if job_skills else 0.0
    return {
        "match_score": score,
        "matched_skills": matched,
        "missing_skills": missing,
        "detected_resume_skills": resume_skills,
        "job_required_skills": job_skills,
        "explanation": (
            "Percentage of detected job-description keywords also found in the "
            "resume text. This is a limited keyword-overlap indicator, not a "
            "measure of candidate quality or job performance."
        ),
    }


def main():
    try:
        payload = json.load(sys.stdin)
        resume = payload["resume_text"]
        job = payload["job_description"]
        if not isinstance(resume, str) or not isinstance(job, str):
            raise ValueError("resume_text and job_description must be strings")
        if not resume.strip() or not job.strip():
            raise ValueError("resume_text and job_description cannot be empty")
        print(json.dumps(analyze(resume, job), ensure_ascii=False, indent=2))
    except (KeyError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
