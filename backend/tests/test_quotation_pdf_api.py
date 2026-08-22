import datetime
import decimal
import io
import pytest
from pypdf import PdfReader

from app.models.paint_brand import PaintBrand
from app.models.paint_product import PaintProduct


async def _register_and_login(client, name: str, email: str, password: str = "Password123!"):
    await client.post(
        "/api/v1/auth/register",
        json={"name": name, "email": email, "password": password},
    )
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def _create_finalized_estimate(client, headers, db_session):
    c_res = await client.post(
        "/api/v1/customers",
        json={"name": "PDF Cust", "email": f"pdf_cust_{datetime.datetime.now().timestamp()}@example.com"},
        headers=headers,
    )
    c_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={"customer_id": c_id, "name": "PDF Villa", "building_type": "RESIDENTIAL", "number_of_floors": 1},
        headers=headers,
    )
    b_id = b_res.json()["id"]

    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "PDF Living Room", "length": 10.0, "width": 10.0, "height": 10.0},
        headers=headers,
    )

    brand = PaintBrand(name=f"PDF Brand {datetime.datetime.now().timestamp()}")
    db_session.add(brand)
    await db_session.flush()

    product = PaintProduct(
        brand_id=brand.id,
        name="PDF Premium Emulsion",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal("650.00"),
    )
    db_session.add(product)
    await db_session.flush()
    prod_id_str = str(product.id)
    await db_session.commit()

    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c_id, "building_id": b_id, "title": "PDF Est"},
        headers=headers,
    )
    est_id = est_res.json()["id"]

    await client.post(
        f"/api/v1/estimates/{est_id}/calculate",
        json={"paint": [{"paint_product_id": prod_id_str, "coats": 2}]},
        headers=headers,
    )
    await client.post(f"/api/v1/estimates/{est_id}/finalize", headers=headers)
    return est_id


@pytest.mark.asyncio
async def test_quotation_pdf_endpoint_success_and_security(client, db_session):
    headers1 = await _register_and_login(client, "PDF User A", "pdf_user_a@example.com")
    headers2 = await _register_and_login(client, "PDF User B", "pdf_user_b@example.com")

    est_id = await _create_finalized_estimate(client, headers1, db_session)
    q_res = await client.post("/api/v1/quotations", json={"estimate_id": est_id}, headers=headers1)
    assert q_res.status_code == 201
    q_data = q_res.json()
    q_id = q_data["id"]

    # 1. Unauthenticated request -> 401
    unauth_res = await client.get(f"/api/v1/quotations/{q_id}/pdf")
    assert unauth_res.status_code == 401

    # 2. Cross-tenant request (User B -> User A) -> 404
    cross_res = await client.get(f"/api/v1/quotations/{q_id}/pdf", headers=headers2)
    assert cross_res.status_code == 404

    # 3. Authenticated owner request -> 200 PDF
    pdf_res = await client.get(f"/api/v1/quotations/{q_id}/pdf", headers=headers1)
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] == "application/pdf"
    assert "attachment; filename=" in pdf_res.headers["content-disposition"]

    pdf_bytes = pdf_res.content
    assert pdf_bytes.startswith(b"%PDF")

    reader = PdfReader(io.BytesIO(pdf_bytes))
    assert len(reader.pages) >= 1
    page1_text = reader.pages[0].extract_text()
    assert q_data["quotation_number"] in page1_text
    assert "PDF Premium Emulsion" in page1_text
