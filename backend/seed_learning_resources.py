
import json

from sqlalchemy import select

from backend.database import SessionLocal
from backend.models import Skill, LearningResource


async def seed_learning_resources():
    # Load learning resources from JSON
    with open(
        "backend/data/learning_resources.json",
        "r",
        encoding="utf-8"
    ) as file:
        resources = json.load(file)

    async with SessionLocal() as db:
        added_count = 0

        for resource in resources:
            # Find the matching skill
            result = await db.execute(
                select(Skill).where(
                    Skill.skill_name == resource["skill_name"]
                )
            )

            skill = result.scalar_one_or_none()

            if skill is None:
                print(
                    f"Skill not found: {resource['skill_name']}"
                )
                continue

            # Check whether this resource already exists
            result = await db.execute(
                select(LearningResource).where(
                    LearningResource.skill_id == skill.skill_id,
                    LearningResource.title == resource["title"]
                )
            )

            existing_resource = result.scalar_one_or_none()

            if existing_resource:
                continue

            # Create new learning resource
            new_resource = LearningResource(
                skill_id=skill.skill_id,
                title=resource["title"],
                provider=resource["provider"],
                url=resource["url"],
                resource_type=resource["resource_type"]
            )

            db.add(new_resource)
            added_count += 1

        await db.commit()

        print(
            f"Learning resources added successfully: {added_count}"
        )


if __name__ == "__main__":
    import asyncio
    asyncio.run(seed_learning_resources())
