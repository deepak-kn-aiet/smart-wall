import decimal
import pytest
from app.models.labour_rate import LabourRate
from app.models.labour_role import LabourRole
from app.models.labour_work_type import LabourWorkType


@pytest.mark.asyncio
async def test_labour_models(db_session):
    role = LabourRole(name="Senior Painter", description="Experienced painter")
    wt = LabourWorkType(name="Texture Art", description="Textured wall finish")
    db_session.add_all([role, wt])
    await db_session.commit()
    await db_session.refresh(role)
    await db_session.refresh(wt)

    rate = LabourRate(
        labour_role_id=role.id,
        work_type_id=wt.id,
        rate=decimal.Decimal("15.50"),
        unit="PER_SQFT",
        description="Premium texture application rate",
    )
    db_session.add(rate)
    await db_session.commit()
    await db_session.refresh(rate)

    assert role.id is not None
    assert wt.id is not None
    assert rate.id is not None
    assert rate.rate == decimal.Decimal("15.50")
    assert rate.unit == "PER_SQFT"
