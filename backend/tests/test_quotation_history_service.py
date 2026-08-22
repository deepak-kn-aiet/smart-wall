import datetime
import decimal
from uuid import uuid4
import pytest

from app.core.exceptions import EstimateValidationException, QuotationNotFoundException
from app.models.customer import Customer
from app.models.quotation import Quotation, QuotationStatus
from app.models.quotation_status_history import QuotationStatusHistory
from app.services.quotation_history_service import quotation_history_service


@pytest.mark.asyncio
async def test_quotation_history_service_pagination_and_sorting(db_session):
    # Setup test user and customer
    user_id = uuid4()
    cust = Customer(
        id=uuid4(),
        user_id=user_id,
        name="Unit Test Cust",
        email=f"unit_cust_{uuid4()}@example.com",
    )
    db_session.add(cust)
    await db_session.flush()

    # Create 25 dummy quotations for pagination testing
    for i in range(25):
        q = Quotation(
            id=uuid4(),
            quotation_number=f"QT-UNIT-{i+1:03d}",
            estimate_id=uuid4(),
            customer_id=cust.id,
            revision_number=1,
            status=QuotationStatus.ISSUED if i % 2 == 0 else QuotationStatus.DRAFT,
            issue_date=datetime.date(2026, 8, 12),
            subtotal=decimal.Decimal(1000.00 * (i + 1)),
            discount_percentage=0.0,
            discount_amount=decimal.Decimal(0.0),
            tax_percentage=0.0,
            tax_amount=decimal.Decimal(0.0),
            final_total=decimal.Decimal(1000.00 * (i + 1)),
            customer_name_snapshot="Unit Test Cust",
            created_at=datetime.datetime(2026, 8, 12, 10, 0, 0) + datetime.timedelta(minutes=i),
            updated_at=datetime.datetime(2026, 8, 12, 10, 0, 0) + datetime.timedelta(minutes=i),
        )
        db_session.add(q)

    await db_session.commit()

    # Test Page 1, size 10
    res1 = await quotation_history_service.list_quotation_history(
        db_session, user_id=user_id, page=1, page_size=10
    )
    assert res1.total == 25
    assert len(res1.items) == 10
    assert res1.pages == 3

    # Test Page 3, size 10 -> 5 items
    res3 = await quotation_history_service.list_quotation_history(
        db_session, user_id=user_id, page=3, page_size=10
    )
    assert len(res3.items) == 5

    # Test Date validation exception
    with pytest.raises(EstimateValidationException):
        await quotation_history_service.list_quotation_history(
            db_session,
            user_id=user_id,
            created_from=datetime.date(2026, 8, 15),
            created_to=datetime.date(2026, 8, 10),
        )


@pytest.mark.asyncio
async def test_quotation_history_service_detail_not_found(db_session):
    user_id = uuid4()
    with pytest.raises(QuotationNotFoundException):
        await quotation_history_service.get_quotation_history_detail(
            db_session, user_id=user_id, quotation_id=uuid4()
        )
