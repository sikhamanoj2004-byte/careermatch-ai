
def generate_learning_recommendations(skill_gap, resources):
    """
    Generate learning recommendations from a skill-gap report.

    Required missing skills are prioritized before preferred
    missing skills.
    """

    recommendations = []

    # Required skills come first
    required_skills = skill_gap.get(
        "missing_required_skills", []
    )

    # Preferred skills come after required skills
    preferred_skills = skill_gap.get(
        "missing_preferred_skills", []
    )

    # Process required skills first
    for skill_name in required_skills:
        for resource in resources:
            if resource["skill_name"].lower() == skill_name.lower():
                recommendations.append({
                    "skill_name": skill_name,
                    "priority": "High",
                    "requirement_type": "Required",
                    "title": resource["title"],
                    "provider": resource["provider"],
                    "url": resource["url"],
                    "resource_type": resource["resource_type"]
                })

    # Process preferred skills next
    for skill_name in preferred_skills:
        for resource in resources:
            if resource["skill_name"].lower() == skill_name.lower():
                recommendations.append({
                    "skill_name": skill_name,
                    "priority": "Medium",
                    "requirement_type": "Preferred",
                    "title": resource["title"],
                    "provider": resource["provider"],
                    "url": resource["url"],
                    "resource_type": resource["resource_type"]
                })

    return recommendations

# Sample skill-gap report
sample_skill_gap = {
    "missing_required_skills": ["Python", "SQL"],
    "missing_preferred_skills": ["FastAPI", "Git"]
}

# Sample learning resources
sample_resources = [
    {
        "skill_name": "Python",
        "title": "Python Tutorial",
        "provider": "W3Schools",
        "url": "https://www.w3schools.com/python/",
        "resource_type": "Tutorial"
    },
    {
        "skill_name": "SQL",
        "title": "SQL Tutorial",
        "provider": "W3Schools",
        "url": "https://www.w3schools.com/sql/",
        "resource_type": "Tutorial"
    },
    {
        "skill_name": "FastAPI",
        "title": "FastAPI Documentation",
        "provider": "FastAPI",
        "url": "https://fastapi.tiangolo.com/tutorial/",
        "resource_type": "Documentation"
    },
    {
        "skill_name": "Git",
        "title": "Git Documentation",
        "provider": "Git",
        "url": "https://git-scm.com/doc",
        "resource_type": "Documentation"
    }
]

# Generate recommendations
results = generate_learning_recommendations(
    sample_skill_gap,
    sample_resources
)

print("\nLEARNING RECOMMENDATIONS")

for resource in results:
    print(
        resource["skill_name"],
        "-",
        resource["priority"],
        "-",
        resource["title"]
    )