from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from backend.database import Base


# User table
class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(
        String(150), unique=True, index=True, nullable=False
    )
    password_hash: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    education: Mapped[str | None] = mapped_column(
        String(150), nullable=True
    )
    experience_level: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )
    career_interest: Mapped[str | None] = mapped_column(
        String(150), nullable=True
    )


# Skills table
class Skill(Base):
    __tablename__ = "skills"

    skill_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )
    skill_name: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )
    category: Mapped[str] = mapped_column(
        String(100), nullable=False
    )


# UserSkills table
class UserSkill(Base):
    __tablename__ = "user_skills"

    user_skill_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.user_id"), nullable=False
    )

    skill_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("skills.skill_id"), nullable=False
    )

    proficiency: Mapped[str] = mapped_column(
        String(20), nullable=False, default="Beginner"
    )
# Jobs table
class Job(Base):
    __tablename__ = "jobs"

    job_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    title: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    description: Mapped[str] = mapped_column(
        String(1000), nullable=False
    )

    experience_level: Mapped[str] = mapped_column(
        String(100), nullable=False
    )  

# JobSkills table
class JobSkill(Base):
    __tablename__ = "job_skills"

    job_skill_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    job_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("jobs.job_id"), nullable=False
    )

    skill_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("skills.skill_id"), nullable=False
    )

    requirement_type: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    importance: Mapped[int] = mapped_column(
        Integer, nullable=False, default=1
    )      
# Learning Resources table
class LearningResource(Base):
    __tablename__ = "learning_resources"

    resource_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    skill_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("skills.skill_id"), nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(200), nullable=False
    )

    provider: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    url: Mapped[str] = mapped_column(
        String(500), nullable=False
    )

    resource_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )    