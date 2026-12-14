
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def prepare_job_text(job):
    """
    Combine job title, description and skills into one text.
    """

    skill_names = [
        skill["skill_name"]
        for skill in job["skills"]
    ]

    job_text = (
        job["title"] + " " +
        job["description"] + " " +
        " ".join(skill_names)
    )

    return job_text


def prepare_user_text(profile, skills):
    """
    Combine student profile information and skills into one text.
    """

    skill_names = [
        skill["skill_name"]
        for skill in skills
    ]

    user_text = (
        profile.get("education", "") + " " +
        profile.get("career_interest", "") + " " +
        profile.get("experience_level", "") + " " +
        " ".join(skill_names)
    )

    return user_text


def calculate_text_similarity(user_text, jobs):
    """
    Calculate how similar a student's profile is to each job.
    """

    if not jobs:
        return []

    job_texts = [
        prepare_job_text(job)
        for job in jobs
    ]

    # Handle an empty student profile
    if not user_text.strip():
        return [0.0] * len(jobs)

    # Convert student and job text into TF-IDF vectors
    vectorizer = TfidfVectorizer()

    all_texts = [user_text] + job_texts

    tfidf_matrix = vectorizer.fit_transform(all_texts)

    # Compare student profile with every job
    similarity_scores = cosine_similarity(
        tfidf_matrix[0:1],
        tfidf_matrix[1:]
    )[0]

    return similarity_scores.tolist()


def calculate_skill_coverage(user_skills, job):
    """
    Calculate the percentage of required job skills
    that the student already has.
    """

    user_skill_names = {
        skill["skill_name"].strip().lower()
        for skill in user_skills
    }

    required_skills = [
        skill["skill_name"].strip().lower()
        for skill in job["skills"]
        if skill["requirement_type"].lower() == "required"
    ]

    # Handle jobs without required skills
    if not required_skills:
        return {
            "matched_skills": [],
            "missing_skills": [],
            "coverage": 0.0
        }

    matched_skills = [
        skill for skill in required_skills
        if skill in user_skill_names
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill not in user_skill_names
    ]

    coverage = len(matched_skills) / len(required_skills)

    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "coverage": coverage
    }


def calculate_match_score(text_similarity, skill_coverage):
    """
    Calculate the final job match score out of 100.
    Text similarity weight: 30%
    Skill coverage weight: 70%
    """

    text_score = text_similarity * 100
    skill_score = skill_coverage * 100

    match_score = (
        (0.30 * text_score) +
        (0.70 * skill_score)
    )

    return round(match_score, 2)


def generate_recommendations(profile, user_skills, jobs):
    """
    Calculate text similarity and skill coverage for every job.
    """

    user_text = prepare_user_text(profile, user_skills)

    similarity_scores = calculate_text_similarity(
        user_text,
        jobs
    )

    recommendations = []

    for index, job in enumerate(jobs):

        skill_result = calculate_skill_coverage(
            user_skills,
            job
        )

        recommendations.append({
           "job_id": job.get("job_id", index + 1),
            "title": job["title"],
            "text_similarity": round(
                float(similarity_scores[index]), 4
            ),
            "skill_coverage": round(
                skill_result["coverage"], 4
            ),
            "match_score": calculate_match_score(
              similarity_scores[index],
              skill_result["coverage"]
            ),
            "matched_skills": skill_result["matched_skills"],
            "missing_skills": skill_result["missing_skills"]
        })

    recommendations.sort(
      key=lambda job: job["match_score"],
      reverse=True
    )
    return recommendations
def analyze_skill_gap(user_skills, job):
    """
    Compare a user's skills with the skills required for one job.
    Separate required and preferred skills.
    """

    user_skill_names = {
        skill["skill_name"].strip().lower()
        for skill in user_skills
    }

    matched_required = []
    missing_required = []
    missing_preferred = []

    for skill in job["skills"]:
        skill_name = skill["skill_name"]
        requirement_type = skill["requirement_type"].lower()

        if requirement_type == "required":
            if skill_name.strip().lower() in user_skill_names:
                matched_required.append(skill_name)
            else:
                missing_required.append(skill_name)

        elif requirement_type == "preferred":
            if skill_name.strip().lower() not in user_skill_names:
                missing_preferred.append(skill_name)

    return {
        "job_title": job["title"],
        "matched_required_skills": matched_required,
        "missing_required_skills": missing_required,
        "missing_preferred_skills": missing_preferred
    }