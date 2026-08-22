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


async def _create_project_helper(client, headers, db_session, suffix: str = "exp1"):
    c_res = await client.post(
        "/api/v1/customers",
        json={
            "name": f"Exp Customer {suffix}",
            "email": f"exp_cust_{suffix}@test.com",
            "phone": "9999999999",
            "address": "123 Expense St",
        },
        headers=headers,
    )
    customer_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={
            "customer_id": customer_id,
            "name": f"Exp Building {suffix}",
            "building_type": "RESIDENTIAL",
            "number_of_floors": 1,
        },
        headers=headers,
    )
    building_id = b_res.json()["id"]

    await client.post(
        f"/api/v1/buildings/{building_id}/rooms",
        json={"name": "Main Room", "length": 10.0, "width": 10.0, "height": 9.0},
        headers=headers,
    )

    brand = PaintBrand(name=f"Exp Brand {suffix}")
    db_session.add(brand)
    await db_session.flush()

    product = PaintProduct(
        brand_id=brand.id,
        name=f"Exp Paint {suffix}",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        price_per_litre=30.0,
    )
    db_session.add(product)
    await db_session.flush()
    prod_id_str = str(product.id)
    await db_session.commit()

    est_res = await client.post(
        "/api/v1/estimates",
        json={
            "customer_id": customer_id,
            "building_id": building_id,
            "title": f"Exp Estimate {suffix}",
        },
        headers=headers,
    )
    estimate_id = est_res.json()["id"]

    await client.post(
        f"/api/v1/estimates/{estimate_id}/calculate",
        json={"paint": [{"paint_product_id": prod_id_str, "coats": 2}]},
        headers=headers,
    )

    await client.post(f"/api/v1/estimates/{estimate_id}/finalize", headers=headers)

    quot_res = await client.post(
        "/api/v1/quotations",
        json={"estimate_id": estimate_id},
        headers=headers,
    )
    quotation_id = quot_res.json()["id"]

    await client.post(f"/api/v1/quotations/{quotation_id}/issue", headers=headers)
    await client.post(f"/api/v1/quotations/{quotation_id}/accept", headers=headers)

    proj_res = await client.post(
        "/api/v1/projects",
        json={
            "name": f"Expense Project {suffix}",
            "customer_id": customer_id,
            "building_id": building_id,
            "quotation_id": quotation_id,
        },
        headers=headers,
    )
    return proj_res.json()["id"]


@pytest.mark.asyncio
async def test_project_expense_unauthenticated(client, db_session):
    headers = await _register_and_login(client, "Exp User 1", "exp1@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="unauth")

    res = await client.get(f"/api/v1/projects/{project_id}/expenses")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_create_project_expense_success(client, db_session):
    headers = await _register_and_login(client, "Exp User 2", "exp2@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="create")

    res = await client.post(
        f"/api/v1/projects/{project_id}/expenses",
        json={
            "category": "Equipment Rental",
            "description": "Scaffolding tower rental for 3 days",
            "amount": 250.0,
            "expense_date": "2026-08-20",
        },
        headers=headers,
    )
    assert res.status_code == 201
    data = res.json()
    assert data["project_id"] == project_id
    assert data["category"] == "Equipment Rental"
    assert data["description"] == "Scaffolding tower rental for 3 days"
    assert data["amount"] == 250.0
    assert data["expense_date"] == "2026-08-20"
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


@pytest.mark.asyncio
async def test_invalid_amount_rejected(client, db_session):
    headers = await _register_and_login(client, "Exp User 3", "exp3@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="amount")

    # Zero amount
    res1 = await client.post(
        f"/api/v1/projects/{project_id}/expenses",
        json={
            "category": "Transport",
            "description": "Vehicle fuel",
            "amount": 0.0,
            "expense_date": "2026-08-20",
        },
        headers=headers,
    )
    assert res1.status_code == 422

    # Negative amount
    res2 = await client.post(
        f"/api/v1/projects/{project_id}/expenses",
        json={
            "category": "Transport",
            "description": "Vehicle fuel",
            "amount": -50.0,
            "expense_date": "2026-08-20",
        },
        headers=headers,
    )
    assert res2.status_code == 422


@pytest.mark.asyncio
async def test_missing_required_fields_rejected(client, db_session):
    headers = await _register_and_login(client, "Exp User 4", "exp4@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="missing")

    # Missing category
    res = await client.post(
        f"/api/v1/projects/{project_id}/expenses",
        json={
            "description": "Incomplete expense record",
            "amount": 100.0,
            "expense_date": "2026-08-20",
        },
        headers=headers,
    )
    assert res.status_code == 422


@pytest.mark.asyncio
async def test_invalid_project_or_expense_rejected(client, db_session):
    headers = await _register_and_login(client, "Exp User 5", "exp5@example.com")

    fake_uuid = "00000000-0000-0000-0000-000000000000"

    # Non-existent project
    res1 = await client.get(f"/api/v1/projects/{fake_uuid}/expenses", headers=headers)
    assert res1.status_code == 404

    project_id = await _create_project_helper(client, headers, db_session, suffix="inval")

    # Non-existent expense
    res2 = await client.get(f"/api/v1/projects/{project_id}/expenses/{fake_uuid}", headers=headers)
    assert res2.status_code == 404


@pytest.mark.asyncio
async def test_list_and_get_project_expenses(client, db_session):
    headers = await _register_and_login(client, "Exp User 6", "exp6@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="list")

    create_res = await client.post(
        f"/api/v1/projects/{project_id}/expenses",
        json={
            "category": "Waste Disposal",
            "description": "Debris removal bin charge",
            "amount": 150.0,
            "expense_date": "2026-08-21",
        },
        headers=headers,
    )
    exp_id = create_res.json()["id"]

    # List
    list_res = await client.get(f"/api/v1/projects/{project_id}/expenses", headers=headers)
    assert list_res.status_code == 200
    assert list_res.json()["total"] == 1
    assert list_res.json()["items"][0]["id"] == exp_id

    # Get Single
    get_res = await client.get(f"/api/v1/projects/{project_id}/expenses/{exp_id}", headers=headers)
    assert get_res.status_code == 200
    assert get_res.json()["id"] == exp_id
    assert get_res.json()["category"] == "Waste Disposal"
    assert get_res.json()["amount"] == 150.0


@pytest.mark.asyncio
async def test_update_and_delete_project_expense(client, db_session):
    headers = await _register_and_login(client, "Exp User 7", "exp7@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="crud")

    create_res = await client.post(
        f"/api/v1/projects/{project_id}/expenses",
        json={
            "category": "Transport",
            "description": "Site van fuel",
            "amount": 40.0,
            "expense_date": "2026-08-21",
        },
        headers=headers,
    )
    exp_id = create_res.json()["id"]

    # Update
    up_res = await client.put(
        f"/api/v1/projects/{project_id}/expenses/{exp_id}",
        json={"amount": 45.5, "description": "Updated site van fuel"},
        headers=headers,
    )
    assert up_res.status_code == 200
    assert up_res.json()["amount"] == 45.5
    assert up_res.json()["description"] == "Updated site van fuel"

    # Delete
    del_res = await client.delete(f"/api/v1/projects/{project_id}/expenses/{exp_id}", headers=headers)
    assert del_res.status_code == 204

    # Verify deleted -> 404
    get_del = await client.get(f"/api/v1/projects/{project_id}/expenses/{exp_id}", headers=headers)
    assert get_del.status_code == 404


@pytest.mark.asyncio
async def test_cross_user_isolation(client, db_session):
    headers1 = await _register_and_login(client, "Owner Exp User", "exp_owner@example.com")
    headers2 = await _register_and_login(client, "Other Exp User", "exp_other@example.com")
    project_id = await _create_project_helper(client, headers1, db_session, suffix="iso")

    create_res = await client.post(
        f"/api/v1/projects/{project_id}/expenses",
        json={
            "category": "Misc",
            "description": "Tape and safety goggles",
            "amount": 35.0,
            "expense_date": "2026-08-22",
        },
        headers=headers1,
    )
    exp_id = create_res.json()["id"]

    # User 2 list User 1's project expenses -> 404
    assert (await client.get(f"/api/v1/projects/{project_id}/expenses", headers=headers2)).status_code == 404

    # User 2 get User 1's project expense -> 404
    assert (await client.get(f"/api/v1/projects/{project_id}/expenses/{exp_id}", headers=headers2)).status_code == 404

    # User 2 update User 1's project expense -> 404
    assert (await client.put(f"/api/v1/projects/{project_id}/expenses/{exp_id}", json={"amount": 99.0}, headers=headers2)).status_code == 404

    # User 2 delete User 1's project expense -> 404
    assert (await client.delete(f"/api/v1/projects/{project_id}/expenses/{exp_id}", headers=headers2)).status_code == 404
