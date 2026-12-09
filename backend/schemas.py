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



class UserSkillCreate(BaseModel):
    skill_name: str = Field(min_length=1, max_length=100)
    proficiency: str = "Beginner"   


# Job skill response
class JobSkillResponse(BaseModel):
    skill_name: str
    category: str
    requirement_type: str
    importance: int


# Job response
class JobResponse(BaseModel):
    job_id: int
    title: str
    category: str
    description: str
    experience_level: str
    skills: list[JobSkillResponse]
