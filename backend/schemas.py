from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8)

    education: str | None = None
    experience_level: str | None = None
    career_interest: str | None = None


class UserUpdate(BaseModel):
    name: str | None = None
    education: str | None = None
    experience_level: str | None = None
    career_interest: str | None = None