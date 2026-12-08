from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column

from backend.database import Base


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    education: Mapped[str | None] = mapped_column(String(150), nullable=True)
    experience_level: Mapped[str | None] = mapped_column(String(100), nullable=True)
    career_interest: Mapped[str | None] = mapped_column(String(150), nullable=True)