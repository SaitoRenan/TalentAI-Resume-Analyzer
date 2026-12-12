# TalentAI Resume Analyzer — Agensi skill package

This folder contains a self-contained adaptation of the original TalentAI Resume Analyzer for an agent skill marketplace.

## Contents
- `SKILL.md`: agent instructions and workflow.
- `scripts/match_resume.py`: standalone keyword-overlap analysis; standard library only.
- `scripts/extract_pdf_text.py`: optional selectable-text PDF extraction; requires PyMuPDF.
- `references/privacy-and-scoring.md`: privacy and score limitations.

## Difference from the original project
The original repository remains a FastAPI application with optional OpenAI-based profile extraction. This skill does not require that API server or an OpenAI key. It guides the agent through the workflow and uses a local standalone script for deterministic matching. PDF extraction is optional and depends on PyMuPDF being available in the user's environment.

The result is a keyword-overlap aid, not a hiring recommendation or objective candidate score.
