---
name: talentai-resume-analyzer
description: Analyze a resume against a job description, extract stated skills, and produce an explainable keyword-overlap comparison. Use when a user wants resume feedback or to compare their resume with a specific role.
---

# TalentAI Resume Analyzer

Help a person understand how their resume text relates to a job description. This is an informational career-support tool, not a hiring or candidate-ranking system.

## Workflow

1. Ask the user to provide their resume as a PDF or paste its text, and provide the target job description.
2. If a PDF is provided, extract selectable text locally in the user's session when supported. You may use the bundled `scripts/extract_pdf_text.py` if Python and PyMuPDF are available. If extraction is unavailable or the PDF is scanned, ask the user to paste the text or provide an accessible text version. Never claim OCR was performed when it was not.
3. Ask for confirmation before sending resume content to any external service. Prefer local processing. Do not upload or transmit personal resume data without the user's informed consent.
4. Use `scripts/match_resume.py` to calculate the deterministic keyword overlap. Pass JSON on standard input with `resume_text` and `job_description`. The script returns JSON.
5. Explain the results in plain language:
   - skills found in both texts;
   - skills mentioned in the job description but not detected in the resume;
   - skills detected in the resume;
   - the keyword-overlap percentage and its limitations.
6. Offer practical suggestions to make relevant, truthful experience easier to find in the resume. Never invent skills, credentials, employers, dates, or achievements.

## Important limitations

- The score is the percentage of detected job-description keywords also detected in the resume. It is not a measure of candidate quality, employability, seniority, or probability of being hired.
- The built-in dictionary is limited. Synonyms, equivalent technologies, context, proficiency, and transferable skills may be missed.
- A missing keyword does not prove the person lacks that skill.
- Do not use this output to make or automate hiring, rejection, ranking, or other consequential decisions.
- Do not infer or evaluate age, gender, ethnicity, health, disability, religion, or other sensitive/protected traits.
- Do not reproduce unnecessary personal details from a resume in the response.

## Script usage

Send JSON to the matcher:

```json
{
  "resume_text": "Python developer with FastAPI and SQL experience.",
  "job_description": "Looking for Python, FastAPI, PostgreSQL and Docker."
}
```

Run:

```bash
python scripts/match_resume.py
```

For PDF extraction (requires PyMuPDF installed in the user's environment):

```bash
python scripts/extract_pdf_text.py path/to/resume.pdf
```
