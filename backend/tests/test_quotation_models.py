import datetime
import decimal
from uuid import uuid4
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer import Customer
from app.models.estimate import Estimate, EstimateStatus
from app.models.quotation import Quotation, QuotationStatus
from app.models.quotation_item import QuotationItem
from app.models.user import User


@pytest.mark.asyncio
async def test_quotation_models(db_session: AsyncSession):
    user = User(name="Q User", email="q_user_model@example.com", hashed_password="pw")
    db_session.add(user)
    await db_session.commit()

    customer = Customer(user_id=user.id, name="Q Customer", email="q_cust@example.com")
    db_session.add(customer)
    await db_session.commit()

    estimate = Estimate(
        customer_id=customer.id,
        building_id=uuid4(),
        estimate_number="EST-2026-999999",
        title="Test Estimate",
        status=EstimateStatus.FINALIZED,
        subtotal=decimal.Decimal("1000.00"),
        total=decimal.Decimal("1000.00"),
    )
    db_session.add(estimate)
    await db_session.commit()

    quotation = Quotation(
        quotation_number="QT-2026-000001",
        estimate_id=estimate.id,
        customer_id=customer.id,
        status=QuotationStatus.DRAFT,
        issue_date=datetime.date.today(),
        subtotal=decimal.Decimal("1000.00"),
        final_total=decimal.Decimal("1000.00"),
        customer_name_snapshot="Q Customer",
    )
    db_session.add(quotation)
    await db_session.commit()

    item = QuotationItem(
        quotation_id=quotation.id,
        item_type="PAINT",
        description="Test Paint",
        quantity=decimal.Decimal("2.00"),
        unit="LITRE",
        unit_price=decimal.Decimal("500.00"),
        total_price=decimal.Decimal("1000.00"),
    )
    db_session.add(item)
    await db_session.commit()

    assert quotation.id is not None
    assert quotation.quotation_number == "QT-2026-000001"
    assert item.id is not None
    assert item.total_price == decimal.Decimal("1000.00")
