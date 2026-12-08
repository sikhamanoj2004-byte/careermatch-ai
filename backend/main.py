from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import engine, Base, get_db
from backend import models
from backend.schemas import UserCreate,UserUpdate
from backend.security import (
    hash_password,
    verify_password,
    create_access_token
)
from backend.auth import get_current_user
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