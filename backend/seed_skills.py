import asyncio

from sqlalchemy import select

from backend.database import engine, SessionLocal
from backend.models import Skill
from backend.skill_data import AVAILABLE_SKILLS


async def seed_skills():
    async with SessionLocal() as db:

        for skill_data in AVAILABLE_SKILLS:

            result = await db.execute(
                select(Skill).where(
                    Skill.skill_name == skill_data["skill_name"]
                )
            )

            existing_skill = result.scalar_one_or_none()

            if not existing_skill:
                new_skill = Skill(
                    skill_name=skill_data["skill_name"],
                    category=skill_data["category"]
                )

                db.add(new_skill)

        await db.commit()

    await engine.dispose()
    print("Skills added successfully!")


asyncio.run(seed_skills())