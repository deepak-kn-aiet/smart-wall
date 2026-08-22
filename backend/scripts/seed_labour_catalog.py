import asyncio
import decimal
import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal, engine
from app.models.labour_rate import LabourRate
from app.models.labour_role import LabourRole
from app.models.labour_work_type import LabourWorkType

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SAMPLE_ROLES = [
    {"name": "Painter", "description": "Skilled wall and ceiling painter"},
    {"name": "Helper", "description": "Assistant for surface prep and masking"},
    {"name": "Putty Worker", "description": "Specialist in putty application and sanding"},
    {"name": "Waterproofing Specialist", "description": "Expert in moisture sealing coatings"},
]

SAMPLE_WORK_TYPES = [
    {"name": "Interior Painting", "description": "Internal wall and ceiling emulsion painting"},
    {"name": "Exterior Painting", "description": "Weather-proof exterior wall painting"},
    {"name": "Wall Putty", "description": "Surface levelling and smooth putty application"},
    {"name": "Primer Application", "description": "Undercoat primer application"},
    {"name": "Waterproofing", "description": "Moisture barrier chemical treatment"},
]

SAMPLE_RATES = [
    {
        "role_name": "Painter",
        "work_type_name": "Interior Painting",
        "rate": decimal.Decimal("8.50"),
        "unit": "PER_SQFT",
        "description": "Standard interior painting labour per sq.ft",
    },
    {
        "role_name": "Helper",
        "work_type_name": "Interior Painting",
        "rate": decimal.Decimal("4.00"),
        "unit": "PER_SQFT",
        "description": "Helper assistance for interior painting per sq.ft",
    },
    {
        "role_name": "Painter",
        "work_type_name": "Exterior Painting",
        "rate": decimal.Decimal("11.00"),
        "unit": "PER_SQFT",
        "description": "Exterior wall painting labour per sq.ft",
    },
    {
        "role_name": "Putty Worker",
        "work_type_name": "Wall Putty",
        "rate": decimal.Decimal("7.00"),
        "unit": "PER_SQFT",
        "description": "Wall putty application per sq.ft",
    },
    {
        "role_name": "Painter",
        "work_type_name": "Interior Painting",
        "rate": decimal.Decimal("900.00"),
        "unit": "PER_DAY",
        "description": "Daily painter labour rate",
    },
]


async def seed_labour_catalog_data(db: AsyncSession) -> None:
    """Idempotently seed labour roles, work types, and rates."""
    role_map = {}
    for r_data in SAMPLE_ROLES:
        stmt = select(LabourRole).where(LabourRole.name == r_data["name"])
        res = await db.execute(stmt)
        role = res.scalar_one_or_none()
        if not role:
            role = LabourRole(name=r_data["name"], description=r_data["description"])
            db.add(role)
            await db.flush()
            logger.info("Seeded labour role: %s", role.name)
        role_map[role.name] = role

    work_type_map = {}
    for wt_data in SAMPLE_WORK_TYPES:
        stmt = select(LabourWorkType).where(LabourWorkType.name == wt_data["name"])
        res = await db.execute(stmt)
        wt = res.scalar_one_or_none()
        if not wt:
            wt = LabourWorkType(name=wt_data["name"], description=wt_data["description"])
            db.add(wt)
            await db.flush()
            logger.info("Seeded work type: %s", wt.name)
        work_type_map[wt.name] = wt

    for rate_data in SAMPLE_RATES:
        role = role_map[rate_data["role_name"]]
        wt = work_type_map[rate_data["work_type_name"]]
        stmt = select(LabourRate).where(
            LabourRate.labour_role_id == role.id,
            LabourRate.work_type_id == wt.id,
            LabourRate.unit == rate_data["unit"],
            LabourRate.rate == rate_data["rate"],
        )
        res = await db.execute(stmt)
        rate_item = res.scalar_one_or_none()
        if not rate_item:
            rate_item = LabourRate(
                labour_role_id=role.id,
                work_type_id=wt.id,
                rate=rate_data["rate"],
                unit=rate_data["unit"],
                description=rate_data["description"],
            )
            db.add(rate_item)
            logger.info(
                "Seeded rate: %s + %s = ₹%s %s",
                role.name,
                wt.name,
                rate_data["rate"],
                rate_data["unit"],
            )

    await db.commit()
    logger.info("Labour catalog seed complete!")


async def main():
    async with AsyncSessionLocal() as db:
        await seed_labour_catalog_data(db)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
