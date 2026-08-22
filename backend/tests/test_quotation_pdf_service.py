import datetime
import io
from uuid import uuid4
import pytest
from pypdf import PdfReader

from app.models.quotation import Quotation, QuotationStatus
from app.models.quotation_item import QuotationItem
from app.services.quotation_pdf_service import quotation_pdf_service


def _build_dummy_quotation(num_items: int = 3) -> Quotation:
    q = Quotation(
        id=uuid4(),
        quotation_number="QT-2026-999999",
        estimate_id=uuid4(),
        customer_id=uuid4(),
        revision_number=1,
        status=QuotationStatus.ISSUED,
        issue_date=datetime.date(2026, 8, 12),
        valid_until=datetime.date(2026, 9, 12),
        subtotal=10000.00,
        discount_percentage=5.00,
        discount_amount=500.00,
        tax_percentage=18.00,
        tax_amount=1710.00,
        final_total=11210.00,
        customer_name_snapshot="John Doe",
        customer_email_snapshot="john.doe@example.com",
        customer_phone_snapshot="+91 99999 88888",
        customer_address_snapshot="Flat 101, Sunshine Apartments, Bengaluru",
        building_name_snapshot="Sunshine Residency",
        notes="Please confirm approval via signature.",
    )

    types = ["PAINT", "MATERIAL", "LABOUR"]
    for i in range(num_items):
        t = types[i % 3]
        item = QuotationItem(
            id=uuid4(),
            quotation_id=q.id,
            item_type=t,
            source_id=uuid4(),
            description=f"Sample Item Description {i+1}",
            quantity=10.0 * (i + 1),
            unit="L" if t == "PAINT" else ("KG" if t == "MATERIAL" else "SQFT"),
            unit_price=100.00,
            total_price=1000.00 * (i + 1),
        )
        q.items.append(item)

    return q


def test_pdf_generation_basic():
    q = _build_dummy_quotation(num_items=3)
    pdf_bytes = quotation_pdf_service.generate_quotation_pdf(q)

    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 0
    assert pdf_bytes.startswith(b"%PDF")

    reader = PdfReader(io.BytesIO(pdf_bytes))
    assert len(reader.pages) >= 1

    page1_text = reader.pages[0].extract_text()
    assert "QT-2026-999999" in page1_text
    assert "John Doe" in page1_text
    assert "Sunshine Residency" in page1_text
    assert "PAINTING ESTIMATE" in page1_text
    assert "QUOTATION" in page1_text


def test_pdf_generation_multi_page():
    q = _build_dummy_quotation(num_items=60)
    pdf_bytes = quotation_pdf_service.generate_quotation_pdf(q)

    assert pdf_bytes.startswith(b"%PDF")
    reader = PdfReader(io.BytesIO(pdf_bytes))
    assert len(reader.pages) > 1

    for page in reader.pages:
        txt = page.extract_text()
        assert "Page" in txt
