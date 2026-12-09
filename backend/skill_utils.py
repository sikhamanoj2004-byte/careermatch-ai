# Standard skill names and their aliases
SKILL_ALIASES = {
    "js": "JavaScript",
    "javascript": "JavaScript",
    "react.js": "React",
    "reactjs": "React",
    "python": "Python",
    "py": "Python",
    "c++": "C++",
    "html": "HTML",
    "css": "CSS",
    "sql": "SQL"
}


def normalize_skill(skill_name: str) -> str:
    # Remove extra spaces and convert to lowercase
    cleaned_name = skill_name.strip().lower()

    # Convert aliases into standard skill names
    return SKILL_ALIASES.get(cleaned_name, skill_name.strip().title())