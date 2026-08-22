import datetime
import decimal
import pytest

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


async def _create_finalized_estimate_and_quotation(client, headers, db_session, cust_name: str = "Hist Cust", title: str = "Hist Est"):
    c_res = await client.post(
        "/api/v1/customers",
        json={"name": cust_name, "email": f"hist_cust_{datetime.datetime.now().timestamp()}@example.com"},
        headers=headers,
    )
    c_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={"customer_id": c_id, "name": "Hist Villa", "building_type": "RESIDENTIAL", "number_of_floors": 1},
        headers=headers,
    )
    b_id = b_res.json()["id"]

    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "Hist Room", "length": 10.0, "width": 10.0, "height": 10.0},
        headers=headers,
    )

    brand = PaintBrand(name=f"Hist Brand {datetime.datetime.now().timestamp()}")
    db_session.add(brand)
    await db_session.flush()

    product = PaintProduct(
        brand_id=brand.id,
        name="Hist Paint",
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
        json={"customer_id": c_id, "building_id": b_id, "title": title},
        headers=headers,
    )
    est_id = est_res.json()["id"]

    await client.post(
        f"/api/v1/estimates/{est_id}/calculate",
        json={"paint": [{"paint_product_id": prod_id_str, "coats": 2}]},
        headers=headers,
    )
    await client.post(f"/api/v1/estimates/{est_id}/finalize", headers=headers)

    q_res = await client.post("/api/v1/quotations", json={"estimate_id": est_id}, headers=headers)
    return q_res.json()["id"], c_id


@pytest.mark.asyncio
async def test_quotation_history_listing_and_filtering(client, db_session):
    headers = await _register_and_login(client, "Hist User 1", "hist_user1@example.com")
    
    q1_id, c1_id = await _create_finalized_estimate_and_quotation(client, headers, db_session, cust_name="Alice Smith", title="Est 1")
    q2_id, c2_id = await _create_finalized_estimate_and_quotation(client, headers, db_session, cust_name="Bob Jones", title="Est 2")

    # Issue Q1 and accept it
    await client.post(f"/api/v1/quotations/{q1_id}/issue", headers=headers)
    await client.post(f"/api/v1/quotations/{q1_id}/accept", headers=headers)

    # 1. List history default
    hist_res = await client.get("/api/v1/quotations/history", headers=headers)
    assert hist_res.status_code == 200
    hist_data = hist_res.json()
    assert hist_data["total"] == 2
    assert len(hist_data["items"]) == 2

    # 2. Status filter = ACCEPTED
    acc_res = await client.get("/api/v1/quotations/history?status=ACCEPTED", headers=headers)
    assert acc_res.status_code == 200
    acc_data = acc_res.json()
    assert acc_data["total"] == 1
    assert acc_data["items"][0]["id"] == q1_id

    # 3. Search filter = "Alice"
    search_res = await client.get("/api/v1/quotations/history?search=Alice", headers=headers)
    assert search_res.status_code == 200
    assert search_res.json()["total"] == 1
    assert search_res.json()["items"][0]["customer_name"] == "Alice Smith"

    # 4. Invalid date range validation -> 422
    today = datetime.date.today()
    yesterday = today - datetime.timedelta(days=1)
    invalid_date_res = await client.get(f"/api/v1/quotations/history?created_from={today}&created_to={yesterday}", headers=headers)
    assert invalid_date_res.status_code == 422


@pytest.mark.asyncio
async def test_quotation_history_timeline_and_security(client, db_session):
    headers1 = await _register_and_login(client, "Hist User A", "hist_user_a@example.com")
    headers2 = await _register_and_login(client, "Hist User B", "hist_user_b@example.com")

    q_id, _ = await _create_finalized_estimate_and_quotation(client, headers1, db_session)

    # Issue and Accept Q
    await client.post(f"/api/v1/quotations/{q_id}/issue", headers=headers1)
    await client.post(f"/api/v1/quotations/{q_id}/accept", headers=headers1)

    # 1. Unauthenticated timeline request -> 401
    assert (await client.get(f"/api/v1/quotations/{q_id}/history")).status_code == 401

    # 2. Cross-tenant timeline request -> 404
    assert (await client.get(f"/api/v1/quotations/{q_id}/history", headers=headers2)).status_code == 404

    # 3. Authenticated owner timeline request -> 200 with chronological events
    detail_res = await client.get(f"/api/v1/quotations/{q_id}/history", headers=headers1)
    assert detail_res.status_code == 200
    detail_data = detail_res.json()
    assert detail_data["quotation_id"] == q_id
    assert detail_data["status"] == "ACCEPTED"
    events = detail_data["events"]
    assert len(events) == 2
    assert events[0]["to_status"] == "ISSUED"
    assert events[1]["to_status"] == "ACCEPTED"
