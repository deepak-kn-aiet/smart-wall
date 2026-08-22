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


async def _create_finalized_estimate(client, headers, db_session, title: str = "Est", price: str = "500.00"):
    c_res = await client.post(
        "/api/v1/customers",
        json={"name": "Rev Cust", "email": f"rev_cust_{datetime.datetime.now().timestamp()}@example.com"},
        headers=headers,
    )
    c_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={"customer_id": c_id, "name": "Rev Build", "building_type": "RESIDENTIAL", "number_of_floors": 1},
        headers=headers,
    )
    b_id = b_res.json()["id"]

    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "Rev Room", "length": 10.0, "width": 10.0, "height": 10.0},
        headers=headers,
    )

    brand = PaintBrand(name=f"Rev Brand {datetime.datetime.now().timestamp()}")
    db_session.add(brand)
    await db_session.flush()

    product = PaintProduct(
        brand_id=brand.id,
        name="Rev Paint",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal(price),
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
    return est_id


@pytest.mark.asyncio
async def test_quotation_revision_lifecycle_and_immutability(client, db_session):
    headers = await _register_and_login(client, "Rev User 1", "rev_user1@example.com")
    
    # 1. Create first finalized estimate & quotation (Revision 1)
    est1_id = await _create_finalized_estimate(client, headers, db_session, title="Est 1", price="500.00")
    q1_res = await client.post("/api/v1/quotations", json={"estimate_id": est1_id}, headers=headers)
    assert q1_res.status_code == 201
    q1_data = q1_res.json()
    q1_id = q1_data["id"]

    assert q1_data["revision_number"] == 1
    assert q1_data["parent_quotation_id"] is None

    # Issue Q1
    await client.post(f"/api/v1/quotations/{q1_id}/issue", headers=headers)

    # 2. Create second finalized estimate & revise Q1 -> Q2 (Revision 2)
    est2_id = await _create_finalized_estimate(client, headers, db_session, title="Est 2", price="600.00")
    rev2_res = await client.post(
        f"/api/v1/quotations/{q1_id}/revise",
        json={"estimate_id": est2_id},
        headers=headers,
    )
    assert rev2_res.status_code == 201
    q2_data = rev2_res.json()
    q2_id = q2_data["id"]

    assert q2_data["revision_number"] == 2
    assert q2_data["parent_quotation_id"] == q1_id
    assert q2_data["quotation_number"] != q1_data["quotation_number"]
    assert q2_data["status"] == "DRAFT"

    # 3. Create third finalized estimate & revise Q2 -> Q3 (Revision 3)
    est3_id = await _create_finalized_estimate(client, headers, db_session, title="Est 3", price="700.00")
    rev3_res = await client.post(
        f"/api/v1/quotations/{q2_id}/revise",
        json={"estimate_id": est3_id},
        headers=headers,
    )
    assert rev3_res.status_code == 201
    q3_data = rev3_res.json()
    q3_id = q3_data["id"]

    assert q3_data["revision_number"] == 3
    assert q3_data["parent_quotation_id"] == q2_id

    # 4. Verify Original Quotation Q1 remains completely unchanged
    q1_get = (await client.get(f"/api/v1/quotations/{q1_id}", headers=headers)).json()
    assert q1_get["status"] == "ISSUED"
    assert q1_get["revision_number"] == 1
    assert q1_get["final_total"] == q1_data["final_total"]

    # 5. Retrieve revision chain
    revs_res = await client.get(f"/api/v1/quotations/{q2_id}/revisions", headers=headers)
    assert revs_res.status_code == 200
    revs_data = revs_res.json()
    assert revs_data["total"] == 3
    assert [r["revision_number"] for r in revs_data["items"]] == [1, 2, 3]


@pytest.mark.asyncio
async def test_quotation_revision_validation_and_cross_tenant(client, db_session):
    headers1 = await _register_and_login(client, "Rev User A", "rev_user_a@example.com")
    headers2 = await _register_and_login(client, "Rev User B", "rev_user_b@example.com")

    est1_id = await _create_finalized_estimate(client, headers1, db_session, title="Est A1")
    q1_res = await client.post("/api/v1/quotations", json={"estimate_id": est1_id}, headers=headers1)
    q1_id = q1_res.json()["id"]

    est_b = await _create_finalized_estimate(client, headers2, db_session, title="Est B1")

    # 1. User A attempting revision with User B's estimate -> 404
    assert (
        await client.post(
            f"/api/v1/quotations/{q1_id}/revise",
            json={"estimate_id": est_b},
            headers=headers1,
        )
    ).status_code == 404

    # 2. User B attempting revision of User A's quotation -> 404
    est2_id = await _create_finalized_estimate(client, headers1, db_session, title="Est A2")
    assert (
        await client.post(
            f"/api/v1/quotations/{q1_id}/revise",
            json={"estimate_id": est2_id},
            headers=headers2,
        )
    ).status_code == 404

    # 3. Revision using same estimate -> 400 Bad Request
    assert (
        await client.post(
            f"/api/v1/quotations/{q1_id}/revise",
            json={"estimate_id": est1_id},
            headers=headers1,
        )
    ).status_code == 400
