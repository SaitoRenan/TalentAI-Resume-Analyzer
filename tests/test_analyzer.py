import json
from types import SimpleNamespace

import pytest

from app.services import analyzer
from app.services.skills import find_skills


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("I know Python.", ["python"]),
        ("Skills: C#, .NET, SQL.", [".net", "c#", "sql"]),
        ("ASP.NET Core and Node.js.", ["asp.net", "node.js"]),
        ("React.js and Postgres", ["postgresql", "react"]),
        ("Experiência com APIs REST", ["rest api"]),
        ("JavaScript only", ["javascript"]),
        ("The rest of the team uses the internet", []),
        ("We react to customer needs", []),
        ("React and Vue.js", ["react", "vue"]),
        ("Skills: machine\nlearning, SQL\nServer", ["machine learning", "sql", "sql server"]),
        ("Python3, Java 8 and .NET8", [".net", "java", "python"]),
        ("C#.NET", [".net", "c#"]),
        ("sklearn, Node JS, Amazon Web Services", ["aws", "node.js", "scikit-learn"]),
    ],
)
def test_find_skills(text, expected):
    assert find_skills(text) == expected


def test_baseline_understands_portuguese():
    profile = analyzer.analyze_resume_text(
        "Ana Souza\nEstágio como desenvolvedora back-end\nInstituto Federal, Técnico em Informática\nPython."
    )
    assert profile["experience"] == ["Estágio como desenvolvedora back-end"]
    assert profile["education"] == ["Instituto Federal, Técnico em Informática"]
    assert profile["skills"] == ["python"]


@pytest.mark.parametrize(
    ("resume", "job"),
    [("PostgreSQL", "SQL knowledge"), ("ASP.NET Core", "Requires .NET"), ("GitHub", "Git")],
)
def test_specific_skill_covers_the_general_one(resume, job):
    assert analyzer.match_resume_to_job(resume, job)["match_score"] == 100.0


def test_general_skill_does_not_cover_the_specific_one():
    assert analyzer.match_resume_to_job("SQL", "PostgreSQL")["match_score"] == 0.0


def test_job_without_known_skills_is_explained():
    result = analyzer.match_resume_to_job("Python developer", "Looking for a friendly shop assistant")
    assert result["match_score"] == 0.0
    assert "nothing to compare" in result["explanation"]


def _fake_openai(content=None, error=None):
    def create(**_):
        if error:
            raise error
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    return lambda **_: client


def test_llm_result_with_unexpected_shapes_is_cleaned(monkeypatch):
    content = json.dumps(
        {"skills": ["Python", "python", None], "summary": None, "education": None,
         "experience": [{"role": "Intern", "company": "Acme"}]}
    )
    monkeypatch.setenv("OPENAI_API_KEY", "test")
    monkeypatch.setattr(analyzer, "OpenAI", _fake_openai(content))
    profile = analyzer.analyze_resume("any text")
    assert profile["skills"] == ["python"]
    assert profile["education"] == []
    assert profile["experience"] == ["Intern - Acme"]
    assert profile["extraction_method"] == "openai"


def test_llm_failure_falls_back_to_baseline(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test")
    monkeypatch.setattr(analyzer, "OpenAI", _fake_openai(error=RuntimeError("provider down")))
    profile = analyzer.analyze_resume("Python developer")
    assert profile["skills"] == ["python"]
    assert profile["extraction_method"] == "baseline_fallback"
