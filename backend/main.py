from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import engine, Base, get_db
from backend import models
from backend.schemas import (
    UserCreate,
    UserUpdate,
    UserSkillCreate,
    JobResponse
)
from backend.security import (
    hash_password,
    verify_password,
    create_access_token
)
from backend.auth import get_current_user
from backend.skill_utils import normalize_skill
from backend.app.services.recommendation import (
    generate_recommendations,
    analyze_skill_gap
)
from backend.app.services.learning_recommendation import (
    generate_learning_recommendations
)
app = FastAPI()

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/")
def home():
    return {"message": "Welcome to CareerMatch AI!"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/jobs", response_model=list[JobResponse])
async def get_all_jobs(
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Job).order_by(models.Job.job_id)
    )

    jobs = result.scalars().all()

    job_list = []

    for job in jobs:
        skill_result = await db.execute(
            select(models.JobSkill, models.Skill)
            .join(
                models.Skill,
                models.JobSkill.skill_id == models.Skill.skill_id
            )
            .where(models.JobSkill.job_id == job.job_id)
        )

        job_skills = skill_result.all()

        job_list.append({
            "job_id": job.job_id,
            "title": job.title,
            "category": job.category,
            "description": job.description,
            "experience_level": job.experience_level,
            "skills": [
                {
                    "skill_name": skill.skill_name,
                    "category": skill.category,
                    "requirement_type": job_skill.requirement_type,
                    "importance": job_skill.importance
                }
                for job_skill, skill in job_skills
            ]
        })

    return job_list


@app.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job_by_id(
    job_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Job).where(models.Job.job_id == job_id)
    )

    job = result.scalar_one_or_none()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    skill_result = await db.execute(
        select(models.JobSkill, models.Skill)
        .join(
            models.Skill,
            models.JobSkill.skill_id == models.Skill.skill_id
        )
        .where(models.JobSkill.job_id == job_id)
    )

    job_skills = skill_result.all()

    return {
        "job_id": job.job_id,
        "title": job.title,
        "category": job.category,
        "description": job.description,
        "experience_level": job.experience_level,
        "skills": [
            {
                "skill_name": skill.skill_name,
                "category": skill.category,
                "requirement_type": job_skill.requirement_type,
                "importance": job_skill.importance
            }
            for job_skill, skill in job_skills
        ]
    }

@app.get("/skills")
async def get_available_skills(
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Skill).order_by(models.Skill.skill_name)
    )

    skills = result.scalars().all()

    return [
        {
            "skill_id": skill.skill_id,
            "skill_name": skill.skill_name,
            "category": skill.category
        }
        for skill in skills
    ]
@app.put("/my-skills/{skill_id}")
async def update_user_skill(
    skill_id: int,
    skill_data: UserSkillCreate,
    current_user: models.User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Validate proficiency
    proficiency = skill_data.proficiency.strip().capitalize()

    if proficiency not in ["Beginner", "Intermediate", "Advanced"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid proficiency level"
        )

    # Find the user's existing skill
    result = await db.execute(
        select(models.UserSkill).where(
            models.UserSkill.skill_id == skill_id,
            models.UserSkill.user_id == current_user.user_id
        )
    )

    user_skill = result.scalar_one_or_none()

    if not user_skill:
        raise HTTPException(
            status_code=404,
            detail="Skill not found in your profile"
        )

    # Update proficiency
    user_skill.proficiency = proficiency

    await db.commit()
    await db.refresh(user_skill)

    return {
        "message": "Skill proficiency updated successfully",
        "skill_id": skill_id,
        "proficiency": user_skill.proficiency
    }
@app.delete("/my-skills/{skill_id}")
async def delete_user_skill(
    skill_id: int,
    current_user: models.User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Find the skill belonging to the logged-in user
    result = await db.execute(
        select(models.UserSkill).where(
            models.UserSkill.skill_id == skill_id,
            models.UserSkill.user_id == current_user.user_id
        )
    )

    user_skill = result.scalar_one_or_none()

    if not user_skill:
        raise HTTPException(
            status_code=404,
            detail="Skill not found in your profile"
        )

    # Remove the user's skill association
    await db.delete(user_skill)
    await db.commit()

    return {
        "message": "Skill removed successfully",
        "skill_id": skill_id
    }
@app.post("/my-skills")
async def add_user_skill(
    skill_data: UserSkillCreate,
    current_user: models.User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Normalize the skill name
    skill_name = normalize_skill(skill_data.skill_name)

    # Validate proficiency
    proficiency = skill_data.proficiency.strip().capitalize()

    if proficiency not in ["Beginner", "Intermediate", "Advanced"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid proficiency level"
        )

    # Find the skill in the Skills table
    result = await db.execute(
        select(models.Skill).where(
            models.Skill.skill_name == skill_name
        )
    )
    skill = result.scalar_one_or_none()

    if not skill:
        raise HTTPException(
            status_code=404,
            detail="Skill not found"
        )

    # Check whether the user already has this skill
    result = await db.execute(
        select(models.UserSkill).where(
            models.UserSkill.user_id == current_user.user_id,
            models.UserSkill.skill_id == skill.skill_id
        )
    )
    existing_skill = result.scalar_one_or_none()

    if existing_skill:
        raise HTTPException(
            status_code=409,
            detail="You have already added this skill"
        )

    # Save the user's skill
    new_user_skill = models.UserSkill(
        user_id=current_user.user_id,
        skill_id=skill.skill_id,
        proficiency=proficiency
    )

    db.add(new_user_skill)
    await db.commit()
    await db.refresh(new_user_skill)

    return {
        "message": "Skill added successfully",
        "skill_name": skill.skill_name,
        "category": skill.category,
        "proficiency": new_user_skill.proficiency
    }
@app.get("/my-skills")
async def get_my_skills(
    current_user: models.User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.UserSkill, models.Skill)
        .join(
            models.Skill,
            models.UserSkill.skill_id == models.Skill.skill_id
        )
        .where(
            models.UserSkill.user_id == current_user.user_id
        )
    )

    user_skills = result.all()

    return [
        {
            "skill_id": skill.skill_id,
            "skill_name": skill.skill_name,
            "category": skill.category,
            "proficiency": user_skill.proficiency
        }
        for user_skill, skill in user_skills
    ]
@app.post("/register")
async def register_user(
    user: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    # Check whether the email already exists
    result = await db.execute(
        select(models.User).where(models.User.email == user.email)
    )
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    # Create a new user with a hashed password
    new_user = models.User(
        name=user.name,
        email=user.email,
        password_hash=hash_password(user.password),
        education=user.education,
        experience_level=user.experience_level,
        career_interest=user.career_interest
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return {
        "message": "User registered successfully",
        "user_id": new_user.user_id,
        "name": new_user.name,
        "email": new_user.email
    }


@app.post("/login")
async def login_user(
    email: str,
    password: str,
    db: AsyncSession = Depends(get_db)
):
    # Find user by email
    result = await db.execute(
        select(models.User).where(models.User.email == email)
    )
    user = result.scalar_one_or_none()

    # Check user and password
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Generate JWT token
    access_token = create_access_token(
        data={"sub": str(user.user_id)}
    )

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.user_id,
        "name": user.name
    }


@app.get("/profile")
async def get_profile(
    current_user: models.User = Depends(get_current_user)
):
    return {
        "user_id": current_user.user_id,
        "name": current_user.name,
        "email": current_user.email,
        "education": current_user.education,
        "experience_level": current_user.experience_level,
        "career_interest": current_user.career_interest
    }

@app.put("/profile")
async def update_profile(
    profile_data: UserUpdate,
    current_user: models.User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if profile_data.name is not None:
        current_user.name = profile_data.name

    if profile_data.education is not None:
        current_user.education = profile_data.education

    if profile_data.experience_level is not None:
        current_user.experience_level = profile_data.experience_level

    if profile_data.career_interest is not None:
        current_user.career_interest = profile_data.career_interest

    await db.commit()
    await db.refresh(current_user)

    return {
        "message": "Profile updated successfully",
        "user_id": current_user.user_id,
        "name": current_user.name,
        "email": current_user.email,
        "education": current_user.education,
        "experience_level": current_user.experience_level,
        "career_interest": current_user.career_interest
    }

@app.get("/recommendations")
async def get_recommendations(
    current_user: models.User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # 1. Fetch all jobs
    result = await db.execute(
        select(models.Job).order_by(models.Job.job_id)
    )
    jobs = result.scalars().all()

    job_list = []

    # 2. Fetch skills required for each job
    for job in jobs:
        skill_result = await db.execute(
            select(models.JobSkill, models.Skill)
            .join(
                models.Skill,
                models.JobSkill.skill_id == models.Skill.skill_id
            )
            .where(models.JobSkill.job_id == job.job_id)
        )

        job_skills = skill_result.all()

        job_list.append({
            "job_id": job.job_id,
            "title": job.title,
            "description": job.description,
            "skills": [
                {
                    "skill_name": skill.skill_name,
                    "requirement_type": job_skill.requirement_type,
                    "importance": job_skill.importance
                }
                for job_skill, skill in job_skills
            ]
        })

    # 3. Fetch the logged-in user's skills
    result = await db.execute(
        select(models.UserSkill, models.Skill)
        .join(
            models.Skill,
            models.UserSkill.skill_id == models.Skill.skill_id
        )
        .where(
            models.UserSkill.user_id == current_user.user_id
        )
    )

    user_skill_records = result.all()

    user_skills = [
        {
            "skill_name": skill.skill_name,
            "proficiency": user_skill.proficiency
        }
        for user_skill, skill in user_skill_records
    ]

    # 4. Prepare the student's profile
    profile = {
        "education": current_user.education or "",
        "career_interest": current_user.career_interest or "",
        "experience_level": current_user.experience_level or ""
    }

    # 5. Generate ranked recommendations
    recommendations = generate_recommendations(
        profile,
        user_skills,
        job_list
    )

    return {
        "total_jobs": len(recommendations),
        "recommendations": recommendations
    }

@app.get("/jobs/{job_id}/skill-gap")
async def get_job_skill_gap(
    job_id: int,
    current_user: models.User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # 1. Fetch selected job
    result = await db.execute(
        select(models.Job).where(models.Job.job_id == job_id)
    )
    job = result.scalar_one_or_none()

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    # 2. Fetch job skills
    skill_result = await db.execute(
        select(models.JobSkill, models.Skill)
        .join(
            models.Skill,
            models.JobSkill.skill_id == models.Skill.skill_id
        )
        .where(models.JobSkill.job_id == job_id)
    )

    job_skill_records = skill_result.all()

    job_skills = [
        {
            "skill_name": skill.skill_name,
            "requirement_type": job_skill.requirement_type,
            "importance": job_skill.importance
        }
        for job_skill, skill in job_skill_records
    ]

    # 3. Fetch logged-in user's skills
    user_result = await db.execute(
        select(models.UserSkill, models.Skill)
        .join(
            models.Skill,
            models.UserSkill.skill_id == models.Skill.skill_id
        )
        .where(
            models.UserSkill.user_id == current_user.user_id
        )
    )

    user_skill_records = user_result.all()

    user_skills = [
        {"skill_name": skill.skill_name}
        for user_skill, skill in user_skill_records
    ]

    # 4. Prepare selected job data
    job_data = {
        "title": job.title,
        "skills": job_skills
    }

    # 5. Analyze skill gaps
    skill_gap = analyze_skill_gap(user_skills, job_data)

    # 6. Return report
    return skill_gap

@app.get("/jobs/{job_id}/learning-resources")
async def get_job_learning_resources(
    job_id: int,
    current_user: models.User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # 1. Get the skill-gap report
    skill_gap = await get_job_skill_gap(
        job_id=job_id,
        current_user=current_user,
        db=db
    )

    # 2. Fetch all learning resources from database
    result = await db.execute(
        select(
            models.LearningResource,
            models.Skill
        )
        .join(
            models.Skill,
            models.LearningResource.skill_id == models.Skill.skill_id
        )
    )

    resource_records = result.all()

    # 3. Prepare resources for recommendation function
    resources = [
        {
            "skill_name": skill.skill_name,
            "title": resource.title,
            "provider": resource.provider,
            "url": resource.url,
            "resource_type": resource.resource_type
        }
        for resource, skill in resource_records
    ]

    # 4. Generate prioritized learning recommendations
    recommendations = generate_learning_recommendations(
        skill_gap,
        resources
    )

    # 5. Return learning plan
    return {
        "job_title": skill_gap["job_title"],
        "total_learning_resources": len(recommendations),
        "learning_recommendations": recommendations
    }
