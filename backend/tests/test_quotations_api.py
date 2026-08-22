import datetime
import decimal
from uuid import UUID, uuid4
import pytest

from app.models.customer import Customer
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


async def _create_customer_and_building(client, headers, c_name: str, b_name: str):
    c_res = await client.post(
        "/api/v1/customers",
        json={"name": c_name, "email": f"{c_name.lower().replace(' ', '')}@test.com", "phone": "9999999999", "address": "Test Address"},
        headers=headers,
    )
    customer_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={"customer_id": customer_id, "name": b_name, "building_type": "RESIDENTIAL", "number_of_floors": 1},
        headers=headers,
    )
    building_id = b_res.json()["id"]
    return customer_id, building_id


@pytest.mark.asyncio
async def test_quotation_creation_and_snapshot_lifecycle(client, db_session):
    headers = await _register_and_login(client, "Quotation User", "q_user@example.com")

    c_id, b_id = await _create_customer_and_building(client, headers, "Quotation Customer", "Quotation Building")

    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "Living Room", "length": 10.0, "width": 10.0, "height": 10.0},
        headers=headers,
    )

    brand = PaintBrand(name="Q Brand")
    db_session.add(brand)
    await db_session.commit()

    product = PaintProduct(
        brand_id=brand.id,
        name="Q Paint",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal("500.00"),
    )
    db_session.add(product)
    await db_session.commit()
    prod_id_str = str(product.id)

    # Create estimate
    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c_id, "building_id": b_id, "title": "Quotation Estimate"},
        headers=headers,
    )
    est_id = est_res.json()["id"]

    # 1. Attempt quotation on DRAFT estimate -> 400
    q_draft_res = await client.post(
        "/api/v1/quotations",
        json={"estimate_id": est_id},
        headers=headers,
    )
    assert q_draft_res.status_code == 400

    # Calculate estimate
    await client.post(
        f"/api/v1/estimates/{est_id}/calculate",
        json={"paint": [{"paint_product_id": prod_id_str, "coats": 2}], "discount_percentage": 10.0, "tax_percentage": 18.0},
        headers=headers,
    )

    # Finalize estimate
    await client.post(f"/api/v1/estimates/{est_id}/finalize", headers=headers)

    # 2. Create quotation from FINALIZED estimate -> 201
    q_res = await client.post(
        "/api/v1/quotations",
        json={"estimate_id": est_id, "notes": "Valid for 30 days"},
        headers=headers,
    )
    assert q_res.status_code == 201
    data = q_res.json()

    assert data["quotation_number"].startswith("QT-")
    assert data["estimate_id"] == est_id
    assert data["customer"]["name"] == "Quotation Customer"
    assert data["customer"]["phone"] == "9999999999"
    assert data["building_name"] == "Quotation Building"
    assert data["notes"] == "Valid for 30 days"
    assert len(data["items"]) == 1

    quotation_id = data["id"]
    quotation_number = data["quotation_number"]

    # 3. Duplicate quotation creation attempt -> 409 Conflict
    dup_res = await client.post(
        "/api/v1/quotations",
        json={"estimate_id": est_id},
        headers=headers,
    )
    assert dup_res.status_code == 409

    # 4. Get quotation by ID
    get_by_id_res = await client.get(f"/api/v1/quotations/{quotation_id}", headers=headers)
    assert get_by_id_res.status_code == 200
    assert get_by_id_res.json()["quotation_number"] == quotation_number

    # 5. Get quotation by number
    get_by_num_res = await client.get(f"/api/v1/quotations/number/{quotation_number}", headers=headers)
    assert get_by_num_res.status_code == 200
    assert get_by_num_res.json()["id"] == quotation_id

    # 6. List quotations
    list_res = await client.get("/api/v1/quotations", headers=headers)
    assert list_res.status_code == 200
    assert list_res.json()["total"] >= 1

    # 7. Historical price and customer snapshot preservation test:
    # Mutate catalog paint price in DB to 800
    product.price_per_litre = decimal.Decimal("800.00")
    # Mutate Customer record in DB
    customer_db = await db_session.get(Customer, UUID(c_id))
    customer_db.name = "Mutated Customer Name"
    await db_session.commit()

    # Re-fetch quotation: snapshot MUST preserve original values
    snapshot_res = await client.get(f"/api/v1/quotations/{quotation_id}", headers=headers)
    assert snapshot_res.status_code == 200
    snap_data = snapshot_res.json()

    assert snap_data["customer"]["name"] == "Quotation Customer"
    assert snap_data["items"][0]["unit_price"] == "500.00"


@pytest.mark.asyncio
async def test_quotation_cross_tenant_isolation(client, db_session):
    headers1 = await _register_and_login(client, "Q User A", "q_user_a@example.com")
    headers2 = await _register_and_login(client, "Q User B", "q_user_b@example.com")

    c1_id, b1_id = await _create_customer_and_building(client, headers1, "Cust Q A", "Build Q A")

    await client.post(
        f"/api/v1/buildings/{b1_id}/rooms",
        json={"name": "Room A", "length": 10.0, "width": 10.0, "height": 10.0},
        headers=headers1,
    )

    brand = PaintBrand(name="Brand Q A")
    db_session.add(brand)
    await db_session.commit()

    product = PaintProduct(
        brand_id=brand.id,
        name="Paint Q A",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal("400.00"),
    )
    db_session.add(product)
    await db_session.commit()
    prod_id_str = str(product.id)

    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c1_id, "building_id": b1_id, "title": "Est Q A"},
        headers=headers1,
    )
    est_id = est_res.json()["id"]

    await client.post(
        f"/api/v1/estimates/{est_id}/calculate",
        json={"paint": [{"paint_product_id": prod_id_str, "coats": 2}]},
        headers=headers1,
    )
    await client.post(f"/api/v1/estimates/{est_id}/finalize", headers=headers1)

    # User A creates quotation
    q_res = await client.post(
        "/api/v1/quotations",
        json={"estimate_id": est_id},
        headers=headers1,
    )
    assert q_res.status_code == 201
    q_data = q_res.json()
    q_id = q_data["id"]
    q_num = q_data["quotation_number"]

    # User B attempts to access User A's quotation -> 404
    assert (await client.get(f"/api/v1/quotations/{q_id}", headers=headers2)).status_code == 404
    assert (await client.get(f"/api/v1/quotations/number/{q_num}", headers=headers2)).status_code == 404

    # User B attempts to create quotation for User A's estimate -> 404
    assert (
        await client.post(
            "/api/v1/quotations",
            json={"estimate_id": est_id},
            headers=headers2,
        )
    ).status_code == 404
