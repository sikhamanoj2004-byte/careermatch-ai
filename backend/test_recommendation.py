
import json

from backend.app.services.recommendation import (
    generate_recommendations,
    analyze_skill_gap
)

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


# --------------------------------
# TEST 1: JOB RECOMMENDATIONS
# --------------------------------

results = generate_recommendations(
    profile,
    user_skills,
    jobs
)

print("\n========== JOB RECOMMENDATIONS ==========")

for job in results:
    print("\nJob:", job["title"])
    print("Text Similarity:", job["text_similarity"])
    print("Final Match Score:", job["match_score"], "%")
    print("Skill Coverage:", job["skill_coverage"])
    print("Matched Skills:", job["matched_skills"])
    print("Missing Skills:", job["missing_skills"])
    print("-" * 50)


# --------------------------------
# TEST 2: SKILL GAP ANALYSIS
# --------------------------------

sample_user_skills = [
    {"skill_name": "Python"},
    {"skill_name": "SQL"}
]

sample_job = {
    "title": "Python Developer",
    "skills": [
        {"skill_name": "Python", "requirement_type": "required"},
        {"skill_name": "FastAPI", "requirement_type": "required"},
        {"skill_name": "SQL", "requirement_type": "preferred"},
        {"skill_name": "Docker", "requirement_type": "preferred"}
    ]
}

result = analyze_skill_gap(
    sample_user_skills,
    sample_job
)

print("\n========== SKILL GAP ANALYSIS ==========")
print("Job Title:", result["job_title"])
print("Matched Required Skills:", result["matched_required_skills"])
print("Missing Required Skills:", result["missing_required_skills"])
print("Missing Preferred Skills:", result["missing_preferred_skills"])
print("-" * 50)
