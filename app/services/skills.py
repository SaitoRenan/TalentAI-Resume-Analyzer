"""Skill dictionary and keyword detection."""

import re
import unicodedata

# Canonical skill name -> other spellings that mean the same thing.
SKILL_ALIASES: dict[str, tuple[str, ...]] = {
    "c#": ("csharp", "c sharp"),
    "c++": (),
    ".net": ("dotnet", ".net core"),
    "asp.net": ("asp.net core", "asp .net"),
    "blazor": (),
    "entity framework": ("ef core",),
    "java": (),
    "javascript": (),
    "typescript": (),
    "python": (),
    "sql": (),
    "nosql": (),
    "postgresql": ("postgres",),
    "mysql": (),
    "sqlite": (),
    "sql server": ("ms sql", "mssql"),
    "mongodb": (),
    "fastapi": (),
    "django": (),
    "flask": (),
    # "rest" alone is a common English word, so only explicit forms count.
    "rest api": ("rest apis", "restful", "api rest", "apis rest", "servicos rest", "rest/json"),
    "docker": (),
    "kubernetes": ("k8s",),
    "git": (),
    "github": (),
    "machine learning": ("machine-learning", "aprendizado de maquina"),
    "deep learning": ("deep-learning",),
    "nlp": ("natural language processing",),
    "artificial intelligence": ("inteligencia artificial",),
    "generative ai": ("ia generativa",),
    "llm": ("llms",),
    "openai": (),
    "pytorch": (),
    "tensorflow": (),
    "scikit-learn": ("scikit learn", "sklearn"),
    "pandas": (),
    "numpy": (),
    "html": (),
    "css": (),
    "react": ("react.js", "reactjs"),
    "angular": (),
    "vue": ("vue.js", "vuejs"),
    "node.js": ("nodejs", "node js"),
    "aws": ("amazon web services",),
    "azure": (),
    "linux": (),
    "figma": (),
}

# Having the first skill also proves the second one. It applies to resumes only:
# a job that asks for SQL does not ask for PostgreSQL.
IMPLIED_SKILLS: dict[str, str] = {
    "postgresql": "sql",
    "mysql": "sql",
    "sqlite": "sql",
    "sql server": "sql",
    "asp.net": ".net",
    "github": "git",
}


def normalize(text: str) -> str:
    """Lowercase, remove accents ("Estágio" -> "estagio") and join wrapped lines."""
    decomposed = unicodedata.normalize("NFKD", text.lower())
    without_accents = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(without_accents.split())


def _build_pattern(terms: tuple[str, ...]) -> re.Pattern[str]:
    options = "|".join(re.escape(term) for term in terms)
    # Before: no letter or digit, so ".net" is not found inside "asp.net".
    # After: a dot only blocks the match when more text follows it. This accepts
    # "Python." at the end of a sentence but keeps "node.js" in one piece.
    # A version number may follow the name: "Python3", "Java 8", ".NET8".
    return re.compile(rf"(?<![a-z0-9])(?:{options})(?:\d+(?:\.\d+)*)?(?![a-z0-9+#]|\.(?!net\b)[a-z0-9])")


_PATTERNS = {skill: _build_pattern((skill, *aliases)) for skill, aliases in SKILL_ALIASES.items()}


def find_skills(text: str) -> list[str]:
    """Return the known skills mentioned in the text, sorted by name."""
    # "React" is also a verb, so the lowercase word on its own does not count.
    normalized = normalize(re.sub(r"\breact\b(?!\.?js)", " ", text))
    return sorted(skill for skill, pattern in _PATTERNS.items() if pattern.search(normalized))


def add_implied_skills(skills: list[str]) -> list[str]:
    return sorted({*skills, *(IMPLIED_SKILLS[skill] for skill in skills if skill in IMPLIED_SKILLS)})
