import pytest
from app.models.material import Material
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


async def _create_project_and_material_helper(client, headers, db_session, suffix: str = "pm1"):
    c_res = await client.post(
        "/api/v1/customers",
        json={
            "name": f"PM Customer {suffix}",
            "email": f"pm_cust_{suffix}@test.com",
            "phone": "9999999999",
            "address": "123 PM St",
        },
        headers=headers,
    )
    customer_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={
            "customer_id": customer_id,
            "name": f"PM Building {suffix}",
            "building_type": "RESIDENTIAL",
            "number_of_floors": 1,
        },
        headers=headers,
    )
    building_id = b_res.json()["id"]

    await client.post(
        f"/api/v1/buildings/{building_id}/rooms",
        json={"name": "Main Hall", "length": 15.0, "width": 10.0, "height": 9.0},
        headers=headers,
    )

    brand = PaintBrand(name=f"PM Brand {suffix}")
    db_session.add(brand)
    await db_session.flush()

    product = PaintProduct(
        brand_id=brand.id,
        name=f"PM Paint {suffix}",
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
            "title": f"PM Estimate {suffix}",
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
            "name": f"PM Project Execution {suffix}",
            "customer_id": customer_id,
            "building_id": building_id,
            "quotation_id": quotation_id,
        },
        headers=headers,
    )
    project_id = proj_res.json()["id"]

    material = Material(
        name=f"PM Masking Tape {suffix}",
        category="Consumable",
        unit="Roll",
        price=5.0,
    )
    db_session.add(material)
    await db_session.commit()

    return project_id, str(material.id)


@pytest.mark.asyncio
async def test_project_materials_unauthenticated(client, db_session):
    headers = await _register_and_login(client, "PM User 1", "pm1@example.com")
    project_id, _ = await _create_project_and_material_helper(client, headers, db_session, suffix="unauth")

    res = await client.get(f"/api/v1/projects/{project_id}/materials")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_create_project_material_success_and_remaining_quantity(client, db_session):
    headers = await _register_and_login(client, "PM User 2", "pm2@example.com")
    project_id, material_id = await _create_project_and_material_helper(client, headers, db_session, suffix="create")

    res = await client.post(
        f"/api/v1/projects/{project_id}/materials",
        json={
            "material_id": material_id,
            "delivered_quantity": 100.0,
            "consumed_quantity": 60.0,
        },
        headers=headers,
    )
    assert res.status_code == 201
    data = res.json()
    assert data["project_id"] == project_id
    assert data["material_id"] == material_id
    assert data["delivered_quantity"] == 100.0
    assert data["consumed_quantity"] == 60.0
    assert data["remaining_quantity"] == 40.0
    assert data["material_name"] is not None


@pytest.mark.asyncio
async def test_consumed_exceeds_delivered_rejected(client, db_session):
    headers = await _register_and_login(client, "PM User 3", "pm3@example.com")
    project_id, material_id = await _create_project_and_material_helper(client, headers, db_session, suffix="exceed")

    res = await client.post(
        f"/api/v1/projects/{project_id}/materials",
        json={
            "material_id": material_id,
            "delivered_quantity": 100.0,
            "consumed_quantity": 110.0,
        },
        headers=headers,
    )
    assert res.status_code == 400
    assert "cannot exceed delivered" in res.json()["detail"]


@pytest.mark.asyncio
async def test_duplicate_project_material_rejected(client, db_session):
    headers = await _register_and_login(client, "PM User 4", "pm4@example.com")
    project_id, material_id = await _create_project_and_material_helper(client, headers, db_session, suffix="dup")

    # First creation
    await client.post(
        f"/api/v1/projects/{project_id}/materials",
        json={"material_id": material_id, "delivered_quantity": 50.0, "consumed_quantity": 10.0},
        headers=headers,
    )

    # Duplicate creation -> 409 Conflict
    dup_res = await client.post(
        f"/api/v1/projects/{project_id}/materials",
        json={"material_id": material_id, "delivered_quantity": 50.0, "consumed_quantity": 10.0},
        headers=headers,
    )
    assert dup_res.status_code == 409


@pytest.mark.asyncio
async def test_list_and_get_project_materials(client, db_session):
    headers = await _register_and_login(client, "PM User 5", "pm5@example.com")
    project_id, material_id = await _create_project_and_material_helper(client, headers, db_session, suffix="list")

    create_res = await client.post(
        f"/api/v1/projects/{project_id}/materials",
        json={"material_id": material_id, "delivered_quantity": 80.0, "consumed_quantity": 25.0},
        headers=headers,
    )
    pm_id = create_res.json()["id"]

    # List
    list_res = await client.get(f"/api/v1/projects/{project_id}/materials", headers=headers)
    assert list_res.status_code == 200
    assert list_res.json()["total"] == 1
    assert list_res.json()["items"][0]["id"] == pm_id

    # Get Single
    get_res = await client.get(f"/api/v1/projects/{project_id}/materials/{pm_id}", headers=headers)
    assert get_res.status_code == 200
    assert get_res.json()["id"] == pm_id
    assert get_res.json()["remaining_quantity"] == 55.0


@pytest.mark.asyncio
async def test_update_and_delete_project_material(client, db_session):
    headers = await _register_and_login(client, "PM User 6", "pm6@example.com")
    project_id, material_id = await _create_project_and_material_helper(client, headers, db_session, suffix="crud")

    create_res = await client.post(
        f"/api/v1/projects/{project_id}/materials",
        json={"material_id": material_id, "delivered_quantity": 50.0, "consumed_quantity": 10.0},
        headers=headers,
    )
    pm_id = create_res.json()["id"]

    # Invalid update (consumed > delivered)
    bad_up = await client.put(
        f"/api/v1/projects/{project_id}/materials/{pm_id}",
        json={"consumed_quantity": 60.0},
        headers=headers,
    )
    assert bad_up.status_code == 400

    # Valid update
    good_up = await client.put(
        f"/api/v1/projects/{project_id}/materials/{pm_id}",
        json={"delivered_quantity": 100.0, "consumed_quantity": 40.0},
        headers=headers,
    )
    assert good_up.status_code == 200
    assert good_up.json()["delivered_quantity"] == 100.0
    assert good_up.json()["consumed_quantity"] == 40.0
    assert good_up.json()["remaining_quantity"] == 60.0

    # Delete
    del_res = await client.delete(f"/api/v1/projects/{project_id}/materials/{pm_id}", headers=headers)
    assert del_res.status_code == 204

    # Verify deleted -> 404
    get_del = await client.get(f"/api/v1/projects/{project_id}/materials/{pm_id}", headers=headers)
    assert get_del.status_code == 404


@pytest.mark.asyncio
async def test_cross_user_isolation(client, db_session):
    headers1 = await _register_and_login(client, "Owner PM User", "pm_owner@example.com")
    headers2 = await _register_and_login(client, "Other PM User", "pm_other@example.com")
    project_id, material_id = await _create_project_and_material_helper(client, headers1, db_session, suffix="iso")

    create_res = await client.post(
        f"/api/v1/projects/{project_id}/materials",
        json={"material_id": material_id, "delivered_quantity": 50.0, "consumed_quantity": 10.0},
        headers=headers1,
    )
    pm_id = create_res.json()["id"]

    # User 2 list User 1's project materials -> 404
    assert (await client.get(f"/api/v1/projects/{project_id}/materials", headers=headers2)).status_code == 404

    # User 2 get User 1's project material -> 404
    assert (await client.get(f"/api/v1/projects/{project_id}/materials/{pm_id}", headers=headers2)).status_code == 404

    # User 2 update User 1's project material -> 404
    assert (await client.put(f"/api/v1/projects/{project_id}/materials/{pm_id}", json={"delivered_quantity": 200.0}, headers=headers2)).status_code == 404

    # User 2 delete User 1's project material -> 404
    assert (await client.delete(f"/api/v1/projects/{project_id}/materials/{pm_id}", headers=headers2)).status_code == 404
