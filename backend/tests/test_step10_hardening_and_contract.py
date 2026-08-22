import datetime
import decimal
import io
import pytest
from pypdf import PdfReader

from app.models.paint_brand import PaintBrand
from app.models.paint_product import PaintProduct


async def _register_and_login(client, name: str, email: str, password: str = "Password123!"):
    reg_res = await client.post(
        "/api/v1/auth/register",
        json={"name": name, "email": email, "password": password},
    )
    assert reg_res.status_code == 201

    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_step10_end_to_end_user_journey(client, db_session):
    """End-to-end smoke test verifying the complete user flow from auth to quotation history."""
    headers = await _register_and_login(client, "Journey User", "journey@example.com")

    # 1. Check Me
    me_res = await client.get("/api/v1/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "journey@example.com"

    # 2. Customer
    cust_res = await client.post(
        "/api/v1/customers",
        json={"name": "E2E Cust", "email": "e2e_cust@example.com", "phone": "+91 99999 11111"},
        headers=headers,
    )
    assert cust_res.status_code == 201
    cust_id = cust_res.json()["id"]

    # 3. Building & Room
    b_res = await client.post(
        "/api/v1/buildings",
        json={"customer_id": cust_id, "name": "E2E Villa", "building_type": "RESIDENTIAL", "number_of_floors": 1},
        headers=headers,
    )
    assert b_res.status_code == 201
    b_id = b_res.json()["id"]

    r_res = await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "Master Room", "length": 15.0, "width": 12.0, "height": 10.0},
        headers=headers,
    )
    assert r_res.status_code == 201

    # 4. Catalog setup
    brand = PaintBrand(name=f"E2E Brand {datetime.datetime.now().timestamp()}")
    db_session.add(brand)
    await db_session.flush()

    product = PaintProduct(
        brand_id=brand.id,
        name="E2E Paint",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal("500.00"),
    )
    db_session.add(product)
    await db_session.flush()
    prod_id = str(product.id)
    await db_session.commit()

    # 5. Estimate calculation & Finalization
    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": cust_id, "building_id": b_id, "title": "E2E Estimate"},
        headers=headers,
    )
    assert est_res.status_code == 201
    est_id = est_res.json()["id"]

    calc_res = await client.post(
        f"/api/v1/estimates/{est_id}/calculate",
        json={"paint": [{"paint_product_id": prod_id, "coats": 2}]},
        headers=headers,
    )
    assert calc_res.status_code == 200

    fin_res = await client.post(f"/api/v1/estimates/{est_id}/finalize", headers=headers)
    assert fin_res.status_code == 200
    assert fin_res.json()["status"] == "FINALIZED"

    # 6. Quotation V1 Creation & Workflow Issue
    q1_res = await client.post("/api/v1/quotations", json={"estimate_id": est_id}, headers=headers)
    assert q1_res.status_code == 201
    q1_data = q1_res.json()
    q1_id = q1_data["id"]

    issue_res = await client.post(f"/api/v1/quotations/{q1_id}/issue", headers=headers)
    assert issue_res.status_code == 200
    assert issue_res.json()["status"] == "ISSUED"

    # 7. Quotation PDF Generation
    pdf_res = await client.get(f"/api/v1/quotations/{q1_id}/pdf", headers=headers)
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] == "application/pdf"
    pdf_reader = PdfReader(io.BytesIO(pdf_res.content))
    assert len(pdf_reader.pages) >= 1

    # 8. Quotation Revision (V2)
    est2_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": cust_id, "building_id": b_id, "title": "E2E Estimate V2"},
        headers=headers,
    )
    est2_id = est2_res.json()["id"]
    await client.post(
        f"/api/v1/estimates/{est2_id}/calculate",
        json={"paint": [{"paint_product_id": prod_id, "coats": 2}]},
        headers=headers,
    )
    await client.post(f"/api/v1/estimates/{est2_id}/finalize", headers=headers)

    rev_res = await client.post(
        f"/api/v1/quotations/{q1_id}/revise",
        json={"estimate_id": est2_id},
        headers=headers,
    )
    assert rev_res.status_code == 201
    q2_data = rev_res.json()
    assert q2_data["revision_number"] == 2
    assert q2_data["parent_quotation_id"] == q1_id

    # 9. Quotation History List & Detail
    hist_list_res = await client.get("/api/v1/quotations/history", headers=headers)
    assert hist_list_res.status_code == 200
    assert hist_list_res.json()["total"] >= 2

    hist_detail_res = await client.get(f"/api/v1/quotations/{q1_id}/history", headers=headers)
    assert hist_detail_res.status_code == 200
    assert len(hist_detail_res.json()["events"]) >= 1


@pytest.mark.asyncio
async def test_step10_complete_idor_cross_tenant_security_audit(client, db_session):
    """Verify complete IDOR protection across all user-owned resource types."""
    headers_a = await _register_and_login(client, "User A IDOR", "usera_idor@example.com")
    headers_b = await _register_and_login(client, "User B IDOR", "userb_idor@example.com")

    # User A creates customer, building, room, estimate, paint calculation, finalized quotation
    c_res = await client.post(
        "/api/v1/customers",
        json={"name": "User A Cust", "email": "usera_cust_idor@example.com"},
        headers=headers_a,
    )
    cust_a_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={"customer_id": cust_a_id, "name": "User A Bldg", "building_type": "RESIDENTIAL", "number_of_floors": 1},
        headers=headers_a,
    )
    bldg_a_id = b_res.json()["id"]

    r_res = await client.post(
        f"/api/v1/buildings/{bldg_a_id}/rooms",
        json={"name": "User A Room", "length": 10.0, "width": 10.0, "height": 10.0},
        headers=headers_a,
    )
    room_a_id = r_res.json()["id"]

    brand = PaintBrand(name=f"IDOR Brand {datetime.datetime.now().timestamp()}")
    db_session.add(brand)
    await db_session.flush()

    product = PaintProduct(
        brand_id=brand.id,
        name="IDOR Paint",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal("500.00"),
    )
    db_session.add(product)
    await db_session.flush()
    prod_id = str(product.id)
    await db_session.commit()

    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": cust_a_id, "building_id": bldg_a_id, "title": "User A Est"},
        headers=headers_a,
    )
    est_a_id = est_res.json()["id"]
    await client.post(
        f"/api/v1/estimates/{est_a_id}/calculate",
        json={"paint": [{"paint_product_id": prod_id, "coats": 2}]},
        headers=headers_a,
    )
    await client.post(f"/api/v1/estimates/{est_a_id}/finalize", headers=headers_a)

    q_res = await client.post("/api/v1/quotations", json={"estimate_id": est_a_id}, headers=headers_a)
    assert q_res.status_code == 201
    q_a_id = q_res.json()["id"]

    # User B attempts accessing User A's resources -> MUST receive 404
    assert (await client.get(f"/api/v1/customers/{cust_a_id}", headers=headers_b)).status_code == 404
    assert (await client.get(f"/api/v1/buildings/{bldg_a_id}", headers=headers_b)).status_code == 404
    assert (await client.get(f"/api/v1/rooms/{room_a_id}", headers=headers_b)).status_code == 404
    assert (await client.get(f"/api/v1/estimates/{est_a_id}", headers=headers_b)).status_code == 404
    assert (await client.get(f"/api/v1/quotations/{q_a_id}", headers=headers_b)).status_code == 404
    assert (await client.get(f"/api/v1/quotations/{q_a_id}/pdf", headers=headers_b)).status_code == 404
    assert (await client.get(f"/api/v1/quotations/{q_a_id}/history", headers=headers_b)).status_code == 404
    assert (await client.get(f"/api/v1/quotations/{q_a_id}/revisions", headers=headers_b)).status_code == 404


@pytest.mark.asyncio
async def test_step10_cors_headers(client):
    """Verify CORS middleware responds with correct headers for allowed origins."""
    res = await client.options(
        "/health",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert res.status_code == 200
    assert res.headers.get("access-control-allow-origin") == "http://localhost:3000"
