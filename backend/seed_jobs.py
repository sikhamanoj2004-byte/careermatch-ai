
import asyncio
import json
from pathlib import Path

from sqlalchemy import select

from backend.database import engine, SessionLocal
from backend.models import Job, JobSkill, Skill


async def seed_jobs():
    file_path = Path(__file__).parent / "data" / "jobs.json"

    with open(file_path, "r", encoding="utf-8") as file:
        jobs_data = json.load(file)

    async with SessionLocal() as db:
        added_count = 0

        for job_data in jobs_data:

            # Avoid inserting the same job title twice
            result = await db.execute(
                select(Job).where(Job.title == job_data["title"])
            )

            if result.scalar_one_or_none():
                continue

            new_job = Job(
                title=job_data["title"],
                category=job_data["category"],
                description=job_data["description"],
                experience_level=job_data["experience_level"]
            )

            db.add(new_job)
            await db.flush()

            for skill_data in job_data["skills"]:

                result = await db.execute(
                    select(Skill).where(
                        Skill.skill_name == skill_data["skill_name"]
                    )
                )

                skill = result.scalar_one_or_none()

                if not skill:
                    raise ValueError(
                        f"Skill not found: {skill_data['skill_name']}"
                    )

                job_skill = JobSkill(
                    job_id=new_job.job_id,
                    skill_id=skill.skill_id,
                    requirement_type=skill_data["requirement_type"],
                    importance=skill_data["importance"]
                )

                db.add(job_skill)

            added_count += 1

        await db.commit()

    await engine.dispose()

    print(f"Jobs added successfully: {added_count}")


if __name__ == "__main__":
    asyncio.run(seed_jobs())
