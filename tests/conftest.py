import pytest


@pytest.fixture(autouse=True)
def no_real_llm_calls(monkeypatch):
    """Tests must never spend API credits, even if a local .env has a key."""
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
