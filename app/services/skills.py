"""Skill dictionary and keyword detection."""

import re
import unicodedata

# Canonical skill name -> other spellings that mean the same thing.
SKILL_ALIASES: dict[str, tuple[str, ...]] = {
    "c#": ("csharp", "c sharp"),
    "c++": (),
    ".net": ("dotnet", ".net core"),
    "asp.net": ("asp.net core",),
    "blazor": (),
    "entity framework": ("ef core",),
    "java": (),
    "javascript": (),
    "typescript": (),
    "python": (),
    "sql": (),
    "postgresql": ("postgres",),
    "mysql": (),
    "sqlite": (),
    "sql server": (),
    "mongodb": (),
    "fastapi": (),
    "django": (),
    "flask": (),
    # "rest" alone is a common English word, so only explicit forms count.
    "rest api": ("rest apis", "restful", "api rest", "apis rest"),
    "docker": (),
    "kubernetes": ("k8s",),
    "git": (),
    "github": (),
    "machine learning": ("aprendizado de maquina",),
    "deep learning": (),
    "nlp": ("natural language processing",),
    "artificial intelligence": ("inteligencia artificial",),
    "generative ai": ("ia generativa",),
    "llm": ("llms",),
    "openai": (),
    "pytorch": (),
    "tensorflow": (),
    "scikit-learn": (),
    "pandas": (),
    "numpy": (),
    "html": ("html5",),
    "css": ("css3",),
    "react": ("react.js", "reactjs"),
    "node.js": ("nodejs",),
    "aws": (),
    "azure": (),
    "linux": (),
    "figma": (),
}


def normalize(text: str) -> str:
    """Lowercase the text and remove accents ("Estágio" -> "estagio")."""
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def _build_pattern(terms: tuple[str, ...]) -> re.Pattern[str]:
    options = "|".join(re.escape(term) for term in terms)
    # Before: no letter or digit, so ".net" is not found inside "asp.net".
    # After: a dot only blocks the match when more text follows it. This accepts
    # "Python." at the end of a sentence but keeps "node.js" in one piece.
    return re.compile(rf"(?<![a-z0-9])(?:{options})(?![a-z0-9+#]|\.[a-z0-9])")


_PATTERNS = {skill: _build_pattern((skill, *aliases)) for skill, aliases in SKILL_ALIASES.items()}


def find_skills(text: str) -> list[str]:
    """Return the known skills mentioned in the text, sorted by name."""
    normalized = normalize(text)
    return sorted(skill for skill, pattern in _PATTERNS.items() if pattern.search(normalized))
