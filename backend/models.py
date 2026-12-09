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