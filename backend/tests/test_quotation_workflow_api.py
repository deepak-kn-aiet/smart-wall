import datetime
import decimal
from uuid import UUID
import pytest

from app.models.customer import Customer
from app.models.paint_brand import PaintBrand
from app.models.paint_product import PaintProduct
from app.models.quotation import QuotationStatus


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


async def _create_customer_building_and_finalized_estimate(client, headers, db_session):
    c_res = await client.post(
        "/api/v1/customers",
        json={"name": "WF Cust", "email": f"wf_cust_{datetime.datetime.now().timestamp()}@example.com"},
        headers=headers,
    )
    c_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={"customer_id": c_id, "name": "WF Build", "building_type": "RESIDENTIAL", "number_of_floors": 1},
        headers=headers,
    )
    b_id = b_res.json()["id"]

    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "WF Room", "length": 10.0, "width": 10.0, "height": 10.0},
        headers=headers,
    )

    brand = PaintBrand(name=f"WF Brand {datetime.datetime.now().timestamp()}")
    db_session.add(brand)
    await db_session.flush()

    product = PaintProduct(
        brand_id=brand.id,
        name="WF Paint",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal("500.00"),
    )
    db_session.add(product)
    await db_session.flush()
    prod_id_str = str(product.id)
    await db_session.commit()

    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c_id, "building_id": b_id, "title": "WF Est"},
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
async def test_quotation_workflow_issue_accept_flow(client, db_session):
    headers = await _register_and_login(client, "WF User 1", "wf_user1@example.com")
    est_id = await _create_customer_building_and_finalized_estimate(client, headers, db_session)

    # 1. Create quotation (DRAFT)
    q_res = await client.post("/api/v1/quotations", json={"estimate_id": est_id}, headers=headers)
    assert q_res.status_code == 201
    q_data = q_res.json()
    q_id = q_data["id"]
    assert q_data["status"] == "DRAFT"
    assert q_data["issued_at"] is None

    # 2. Invalid transitions from DRAFT
    assert (await client.post(f"/api/v1/quotations/{q_id}/accept", headers=headers)).status_code == 400
    assert (await client.post(f"/api/v1/quotations/{q_id}/reject", headers=headers)).status_code == 400
    assert (await client.post(f"/api/v1/quotations/{q_id}/expire", headers=headers)).status_code == 400

    # 3. Issue quotation (DRAFT -> ISSUED)
    issue_res = await client.post(f"/api/v1/quotations/{q_id}/issue", headers=headers)
    assert issue_res.status_code == 200
    issue_data = issue_res.json()
    assert issue_data["status"] == "ISSUED"
    assert issue_data["issued_at"] is not None

    # Cannot re-issue
    assert (await client.post(f"/api/v1/quotations/{q_id}/issue", headers=headers)).status_code == 400

    # 4. Accept quotation (ISSUED -> ACCEPTED)
    accept_res = await client.post(f"/api/v1/quotations/{q_id}/accept", headers=headers)
    assert accept_res.status_code == 200
    accept_data = accept_res.json()
    assert accept_data["status"] == "ACCEPTED"
    assert accept_data["accepted_at"] is not None

    # 5. Terminal state (ACCEPTED) immutability checks
    assert (await client.post(f"/api/v1/quotations/{q_id}/issue", headers=headers)).status_code == 400
    assert (await client.post(f"/api/v1/quotations/{q_id}/accept", headers=headers)).status_code == 400
    assert (await client.post(f"/api/v1/quotations/{q_id}/reject", headers=headers)).status_code == 400
    assert (await client.post(f"/api/v1/quotations/{q_id}/cancel", headers=headers)).status_code == 400
    assert (await client.post(f"/api/v1/quotations/{q_id}/expire", headers=headers)).status_code == 400


@pytest.mark.asyncio
async def test_quotation_workflow_reject_and_cancel(client, db_session):
    headers = await _register_and_login(client, "WF User 2", "wf_user2@example.com")
    est_id = await _create_customer_building_and_finalized_estimate(client, headers, db_session)

    q_res = await client.post("/api/v1/quotations", json={"estimate_id": est_id}, headers=headers)
    q_id = q_res.json()["id"]

    # DRAFT -> CANCELLED
    cancel_res = await client.post(f"/api/v1/quotations/{q_id}/cancel", json={"reason": "Not required"}, headers=headers)
    assert cancel_res.status_code == 200
    assert cancel_res.json()["status"] == "CANCELLED"
    assert cancel_res.json()["cancelled_at"] is not None


@pytest.mark.asyncio
async def test_quotation_workflow_expiration(client, db_session):
    headers = await _register_and_login(client, "WF User 3", "wf_user3@example.com")
    est_id = await _create_customer_building_and_finalized_estimate(client, headers, db_session)

    yesterday = datetime.date.today() - datetime.timedelta(days=1)
    tomorrow = datetime.date.today() + datetime.timedelta(days=1)

    # 1. Quotation with valid_until = tomorrow
    q_res1 = await client.post("/api/v1/quotations", json={"estimate_id": est_id, "valid_until": str(tomorrow)}, headers=headers)
    q1_id = q_res1.json()["id"]

    await client.post(f"/api/v1/quotations/{q1_id}/issue", headers=headers)

    # Expire attempt when valid_until is tomorrow -> 400
    assert (await client.post(f"/api/v1/quotations/{q1_id}/expire", headers=headers)).status_code == 400

    # 2. Manually test expired validity rule on ISSUED quotation:
    # Set valid_until = yesterday directly in DB
    from app.models.quotation import Quotation
    q_db = await db_session.get(Quotation, UUID(q1_id))
    q_db.valid_until = yesterday
    await db_session.commit()

    # Attempt to accept expired ISSUED quotation -> 400
    assert (await client.post(f"/api/v1/quotations/{q1_id}/accept", headers=headers)).status_code == 400

    # Expire quotation (ISSUED -> EXPIRED)
    exp_res = await client.post(f"/api/v1/quotations/{q1_id}/expire", headers=headers)
    assert exp_res.status_code == 200
    assert exp_res.json()["status"] == "EXPIRED"
    assert exp_res.json()["expired_at"] is not None


@pytest.mark.asyncio
async def test_quotation_workflow_cross_tenant_isolation(client, db_session):
    headers1 = await _register_and_login(client, "WF User A", "wf_user_a@example.com")
    headers2 = await _register_and_login(client, "WF User B", "wf_user_b@example.com")
    est_id = await _create_customer_building_and_finalized_estimate(client, headers1, db_session)

    q_res = await client.post("/api/v1/quotations", json={"estimate_id": est_id}, headers=headers1)
    q_id = q_res.json()["id"]

    # User B attempts workflow actions on User A's quotation -> 404
    assert (await client.post(f"/api/v1/quotations/{q_id}/issue", headers=headers2)).status_code == 404
    assert (await client.post(f"/api/v1/quotations/{q_id}/accept", headers=headers2)).status_code == 404
    assert (await client.post(f"/api/v1/quotations/{q_id}/reject", headers=headers2)).status_code == 404
    assert (await client.post(f"/api/v1/quotations/{q_id}/cancel", headers=headers2)).status_code == 404
    assert (await client.post(f"/api/v1/quotations/{q_id}/expire", headers=headers2)).status_code == 404
