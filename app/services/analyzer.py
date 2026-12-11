import json
import os
import re

from openai import OpenAI

SKILL_TERMS = {
    "c#", ".net", "asp.net", "java", "javascript", "typescript", "python",
    "sql", "postgresql", "mysql", "mongodb", "fastapi", "django", "flask",
    "rest", "restful api", "docker", "kubernetes", "git", "github",
    "machine learning", "deep learning", "natural language processing",
    "nlp", "artificial intelligence", "generative ai", "llm", "openai",
    "pytorch", "tensorflow", "scikit-learn", "pandas", "numpy",
    "html", "css", "react", "node.js", "aws", "azure", "linux",
}


def _find_terms(text: str) -> list[str]:
    normalized = text.lower()
    found = []
    for term in sorted(SKILL_TERMS, key=len, reverse=True):
        pattern = r"(?<![a-z0-9+#.])" + re.escape(term) + r"(?![a-z0-9+#.])"
        if re.search(pattern, normalized):
            found.append(term)
    return sorted(set(found))


def analyze_resume_text(text: str) -> dict:
    """Extract a baseline profile without sending data to an external service."""
    skills = _find_terms(text)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    education = [
        line for line in lines
        if any(word in line.lower() for word in ("university", "college", "institute", "bachelor", "degree", "education"))
    ][:5]
    experience = [
        line for line in lines
        if any(word in line.lower() for word in ("developer", "engineer", "intern", "experience", "worked"))
    ][:5]
    summary = " ".join(lines[:3])[:500] or "No readable summary found."
    return {
        "skills": skills,
        "summary": summary,
        "education": education,
        "experience": experience,
        "extraction_method": "baseline",
    }


def analyze_with_llm(text: str) -> dict:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return analyze_resume_text(text)

    client = OpenAI(api_key=api_key)
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    response = client.chat.completions.create(
        model=model,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "Extract factual information from the resume. Return JSON with "
                    "skills (array of strings), summary (string), education (array), "
                    "and experience (array). Do not infer age, gender, ethnicity, "
                    "health, or other sensitive traits. Use only information stated "
                    "in the document. If a field is absent, return an empty value."
                ),
            },
            {"role": "user", "content": text[:18_000]},
        ],
    )
    data = json.loads(response.choices[0].message.content or "{}")
    return {
        "skills": sorted({str(x).strip().lower() for x in data.get("skills", []) if str(x).strip()}),
        "summary": str(data.get("summary", ""))[:1000],
        "education": [str(x)[:300] for x in data.get("education", [])[:10]],
        "experience": [str(x)[:300] for x in data.get("experience", [])[:10]],
        "extraction_method": "openai",
    }


def match_resume_to_job(resume_text: str, job_description: str) -> dict:
    resume_skills = _find_terms(resume_text)
    job_skills = _find_terms(job_description)
    matched = sorted(set(resume_skills) & set(job_skills))
    missing = sorted(set(job_skills) - set(resume_skills))
    score = round((len(matched) / len(job_skills)) * 100, 1) if job_skills else 0.0
    return {
        "match_score": score,
        "matched_skills": matched,
        "missing_skills": missing,
        "detected_resume_skills": resume_skills,
        "job_required_skills": job_skills,
        "explanation": (
            "The score represents the percentage of detected job-description skills "
            "also found in the resume text. It is an explainable keyword-overlap "
            "baseline, not a measure of candidate quality or job performance."
        ),
    }
