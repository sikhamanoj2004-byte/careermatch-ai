
# Standard skill names and their aliases
SKILL_ALIASES = {
    # Programming
    "python": "Python",
    "py": "Python",
    "c++": "C++",
    "java": "Java",

    # Frontend
    "html": "HTML",
    "css": "CSS",
    "js": "JavaScript",
    "javascript": "JavaScript",
    "react.js": "React",
    "reactjs": "React",
    "bootstrap": "Bootstrap",
    "tailwind css": "Tailwind CSS",
    "typescript": "TypeScript",

    # Backend
    "fastapi": "FastAPI",
    "django": "Django",
    "flask": "Flask",
    "node.js": "Node.js",
    "rest api": "REST API",

    # Database
    "sql": "SQL",
    "mysql": "MySQL",
    "sqlite": "SQLite",
    "postgresql": "PostgreSQL",
    "mongodb": "MongoDB",

    # Data Analysis
    "pandas": "Pandas",
    "numpy": "NumPy",
    "excel": "Excel",
    "power bi": "Power BI",

    # Tools
    "git": "Git",
    "github": "GitHub",
    "docker": "Docker",
    "linux": "Linux"
}


def normalize_skill(skill_name: str) -> str:
    """
    Normalize skill names and aliases.

    Examples:
        fastapi -> FastAPI
        js -> JavaScript
        react.js -> React
        power bi -> Power BI
    """
    cleaned_name = skill_name.strip().lower()

    return SKILL_ALIASES.get(
        cleaned_name,
        skill_name.strip()
    )
