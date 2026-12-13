
import json

from app.services.recommendation import generate_recommendations


# Load the 30 jobs from jobs.json
with open("backend/data/jobs.json", "r", encoding="utf-8") as file:
    jobs = json.load(file)


# Sample student profile
profile = {
    "education": "B.Tech Computer Science",
    "career_interest": "Python Backend Development",
    "experience_level": "Fresher"
}

# Skills already known by the student
user_skills = [
    {"skill_name": "Python"},
    {"skill_name": "SQL"},
    {"skill_name": "FastAPI"},
    {"skill_name": "Git"}
]


# Generate recommendations
results = generate_recommendations(
    profile,
    user_skills,
    jobs
)


# Display results
for job in results:
    print("\nJob:", job["title"])
    print("Text Similarity:", job["text_similarity"])
    print("Final Match Score:", job["match_score"], "%")
    print("Skill Coverage:", job["skill_coverage"])
    print("Matched Skills:", job["matched_skills"])
    print("Missing Skills:", job["missing_skills"])
    print("-" * 50)
