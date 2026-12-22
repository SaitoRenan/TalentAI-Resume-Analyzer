# TalentAI — Resume Analyzer

An AI-assisted resume analysis and job-match API built with **Python, FastAPI, and OpenAI**. It extracts structured information from PDF resumes, identifies skills, and compares a candidate profile with a job description.

> Portfolio project: designed to demonstrate API engineering, document processing, LLM integration, validation, testing, and privacy-aware data handling. It is not an automated hiring decision system.

![TalentAI web page comparing a sample resume with a job description](docs/screenshot.png)

## Features

- Web page to upload a resume, paste a job description, and see matched and missing skills.
- Upload a PDF resume and extract its text.
- Generate a structured candidate profile (skills, experience summary, education) using an LLM when configured.
- Run a deterministic skills-based analysis when no LLM API key is configured.
- Compare a resume with a job description and return an explainable match score, matched skills, and missing skills.
- Interactive API documentation with Swagger UI.
- Input validation, clear error responses, automated tests, and Docker support.
- Works with resumes and job descriptions in English and Brazilian Portuguese.
- Recognizes common spellings of the same skill (`Postgres`/`PostgreSQL`, `React.js`/`React`).
- Uploaded documents are not kept by the API after the request.

## Tech stack

- Python 3.11+
- FastAPI + Pydantic
- PyMuPDF for PDF text extraction
- OpenAI API (optional; configured through environment variables)
- pytest + HTTPX
- Docker

## Quick start

### 1. Create an environment

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

```bash
cp .env.example .env
```

Set `OPENAI_API_KEY` to enable LLM-based profile extraction. The API also works without a key using its deterministic baseline, and falls back to it if the LLM call fails. The `extraction_method` field tells you which one ran: `openai`, `baseline`, or `baseline_fallback`. Never commit real API keys.

### 4. Run the API

```bash
uvicorn app.main:app --reload
```

Open [http://localhost:8000](http://localhost:8000) for the web page, or [http://localhost:8000/docs](http://localhost:8000/docs) for the interactive API documentation.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/v1/resumes/analyze` | Analyze a PDF resume |
| POST | `/api/v1/resumes/match` | Compare a PDF resume with a job description |
| POST | `/api/v1/matches` | Compare resume text with a job description |

### Analyze a resume

```bash
curl -X POST "http://localhost:8000/api/v1/resumes/analyze" \
  -F "file=@resume.pdf"
```

### Match a resume to a job

```bash
curl -X POST "http://localhost:8000/api/v1/matches" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Python developer with FastAPI, SQL and Docker experience.",
    "job_description": "We are looking for a Python engineer with FastAPI, PostgreSQL and Docker."
  }'
```

## Example response

```json
{
  "match_score": 75.0,
  "matched_skills": ["docker", "fastapi", "python"],
  "missing_skills": ["postgresql"],
  "detected_resume_skills": ["docker", "fastapi", "python", "sql"],
  "job_required_skills": ["docker", "fastapi", "postgresql", "python"],
  "explanation": "The score represents the percentage of detected job-description skills also found in the resume text. ..."
}
```

Scores are simple skill-overlap indicators, not predictions of job performance or suitability. The system should support human review, never replace it.

## Docker

```bash
docker build -t talentai-api .
docker run --rm -p 8000:8000 --env-file .env talentai-api
```

## Run tests

```bash
pytest -q
```

## Project structure

```text
app/
  __init__.py
  main.py
  schemas.py
  static/
    index.html
  services/
    __init__.py
    analyzer.py
    skills.py
tests/
  conftest.py
  test_api.py
  test_analyzer.py
.env.example
.gitignore
Dockerfile
pytest.ini
requirements.txt
```

## Privacy and responsible use

- Resume content can contain personal data. Use synthetic or consented documents when testing.
- The application does not keep uploaded files. The web framework may use a temporary file for larger uploads while the request runs.
- When `OPENAI_API_KEY` is set, up to 18,000 characters of the resume text, including personal data, are sent to OpenAI. Leave the key empty to keep the analysis local.
- Skill detection is keyword based and does not understand negation: "no Java required" still counts as Java.
- Do not upload resumes without the candidate's permission.
- AI-generated summaries can be inaccurate and must be checked by a person.
- Do not use the match score as the sole basis for hiring, rejection, ranking, or other consequential decisions.
- This project does not infer protected traits or make hiring decisions.

## Roadmap

- [ ] Add optional PostgreSQL persistence with explicit consent and retention controls.
- [ ] Add evaluation datasets and precision/recall metrics for extraction quality.
- [ ] Add rate limiting and authentication for production deployments.

## Author

**Renan Saito** — IT Technician and Full Stack Developer, interested in Artificial Intelligence and practical software engineering.

GitHub: [@SaitoRenan](https://github.com/SaitoRenan)
