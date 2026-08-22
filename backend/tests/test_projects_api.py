import pytest
from uuid import uuid4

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


async def _create_accepted_quotation(client, headers, db_session, suffix: str = "1"):
    c_res = await client.post(
        "/api/v1/customers",
        json={
            "name": f"Project Customer {suffix}",
            "email": f"proj_cust_{suffix}@test.com",
            "phone": "9999999999",
            "address": "123 Project St",
        },
        headers=headers,
    )
    customer_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={
            "customer_id": customer_id,
            "name": f"Project Building {suffix}",
            "building_type": "RESIDENTIAL",
            "number_of_floors": 1,
        },
        headers=headers,
    )
    building_id = b_res.json()["id"]

    await client.post(
        f"/api/v1/buildings/{building_id}/rooms",
        json={"name": "Master Room", "length": 12.0, "width": 10.0, "height": 9.0},
        headers=headers,
    )

    brand = PaintBrand(name=f"Brand {suffix}")
    db_session.add(brand)
    await db_session.flush()

    product = PaintProduct(
        brand_id=brand.id,
        name=f"Paint {suffix}",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        price_per_litre=25.0,
    )
    db_session.add(product)
    await db_session.flush()
    product_id_str = str(product.id)
    await db_session.commit()

    est_res = await client.post(
        "/api/v1/estimates",
        json={
            "customer_id": customer_id,
            "building_id": building_id,
            "title": f"Project Estimate {suffix}",
        },
        headers=headers,
    )
    estimate_id = est_res.json()["id"]

    await client.post(
        f"/api/v1/estimates/{estimate_id}/calculate",
        json={"paint": [{"paint_product_id": product_id_str, "coats": 2}], "discount_percentage": 5.0, "tax_percentage": 10.0},
        headers=headers,
    )

    await client.post(
        f"/api/v1/estimates/{estimate_id}/finalize",
        headers=headers,
    )

    quot_res = await client.post(
        "/api/v1/quotations",
        json={"estimate_id": estimate_id, "notes": "Project terms"},
        headers=headers,
    )
    quotation_id = quot_res.json()["id"]

    # Issue quotation
    await client.post(f"/api/v1/quotations/{quotation_id}/issue", headers=headers)

    # Accept quotation
    acc_res = await client.post(f"/api/v1/quotations/{quotation_id}/accept", headers=headers)
    assert acc_res.status_code == 200

    return customer_id, building_id, quotation_id


@pytest.mark.asyncio
async def test_project_creation_success(client, db_session):
    headers = await _register_and_login(client, "Project User 1", "proj1@example.com")
    c_id, b_id, q_id = await _create_accepted_quotation(client, headers, db_session, suffix="s1")

    proj_res = await client.post(
        "/api/v1/projects",
        json={
            "name": "Luxury Home Painting Execution",
            "customer_id": c_id,
            "building_id": b_id,
            "quotation_id": q_id,
        },
        headers=headers,
    )

    assert proj_res.status_code == 201
    data = proj_res.json()
    assert data["name"] == "Luxury Home Painting Execution"
    assert data["customer_id"] == c_id
    assert data["building_id"] == b_id
    assert data["quotation_id"] == q_id
    assert data["status"] == "PLANNING"
    assert "id" in data


@pytest.mark.asyncio
async def test_project_creation_requires_accepted_quotation(client, db_session):
    headers = await _register_and_login(client, "Project User 2", "proj2@example.com")
    
    # Create non-accepted quotation (DRAFT)
    c_res = await client.post(
        "/api/v1/customers",
        json={"name": "Draft Customer", "email": "draft@test.com"},
        headers=headers,
    )
    c_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={"customer_id": c_id, "name": "Draft Building", "building_type": "COMMERCIAL"},
        headers=headers,
    )
    b_id = b_res.json()["id"]

    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "Office Room", "length": 10.0, "width": 10.0, "height": 8.0},
        headers=headers,
    )

    brand = PaintBrand(name="Draft Brand")
    db_session.add(brand)
    await db_session.flush()

    product = PaintProduct(
        brand_id=brand.id,
        name="Draft Paint",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        price_per_litre=20.0,
    )
    db_session.add(product)
    await db_session.flush()
    prod_id_str = str(product.id)
    await db_session.commit()

    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c_id, "building_id": b_id, "title": "Draft Est"},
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

    # Attempt project creation with DRAFT quotation
    res = await client.post(
        "/api/v1/projects",
        json={
            "name": "Invalid Project",
            "customer_id": c_id,
            "building_id": b_id,
            "quotation_id": quotation_id,
        },
        headers=headers,
    )
    assert res.status_code == 400
    assert "ACCEPTED" in res.json()["detail"]


@pytest.mark.asyncio
async def test_project_duplicate_quotation_rejected(client, db_session):
    headers = await _register_and_login(client, "Project User 3", "proj3@example.com")
    c_id, b_id, q_id = await _create_accepted_quotation(client, headers, db_session, suffix="dup")

    # First creation succeeds
    res1 = await client.post(
        "/api/v1/projects",
        json={"name": "Project 1", "customer_id": c_id, "building_id": b_id, "quotation_id": q_id},
        headers=headers,
    )
    assert res1.status_code == 201

    # Second creation fails with 409 Conflict
    res2 = await client.post(
        "/api/v1/projects",
        json={"name": "Project 2 Duplicate", "customer_id": c_id, "building_id": b_id, "quotation_id": q_id},
        headers=headers,
    )
    assert res2.status_code == 409
    assert "already been created" in res2.json()["detail"]


@pytest.mark.asyncio
async def test_project_get_list_update_delete(client, db_session):
    headers = await _register_and_login(client, "Project User 4", "proj4@example.com")
    c_id, b_id, q_id = await _create_accepted_quotation(client, headers, db_session, suffix="crud")

    create_res = await client.post(
        "/api/v1/projects",
        json={"name": "Initial Project Name", "customer_id": c_id, "building_id": b_id, "quotation_id": q_id},
        headers=headers,
    )
    project_id = create_res.json()["id"]

    # GET project by ID
    get_res = await client.get(f"/api/v1/projects/{project_id}", headers=headers)
    assert get_res.status_code == 200
    assert get_res.json()["name"] == "Initial Project Name"

    # LIST projects
    list_res = await client.get("/api/v1/projects", headers=headers)
    assert list_res.status_code == 200
    assert list_res.json()["total"] == 1
    assert list_res.json()["items"][0]["id"] == project_id

    # UPDATE project name
    upd_res = await client.put(
        f"/api/v1/projects/{project_id}",
        json={"name": "Updated Project Name"},
        headers=headers,
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["name"] == "Updated Project Name"

    # DELETE project
    del_res = await client.delete(f"/api/v1/projects/{project_id}", headers=headers)
    assert del_res.status_code == 204

    # GET after delete -> 404
    get_after = await client.get(f"/api/v1/projects/{project_id}", headers=headers)
    assert get_after.status_code == 404


@pytest.mark.asyncio
async def test_project_ownership_and_unauthorized_access(client, db_session):
    headers1 = await _register_and_login(client, "Owner User", "owner@example.com")
    headers2 = await _register_and_login(client, "Other User", "other@example.com")

    c_id, b_id, q_id = await _create_accepted_quotation(client, headers1, db_session, suffix="own")

    create_res = await client.post(
        "/api/v1/projects",
        json={"name": "Owner Project", "customer_id": c_id, "building_id": b_id, "quotation_id": q_id},
        headers=headers1,
    )
    project_id = create_res.json()["id"]

    # Unauthenticated GET -> 401
    unauth_res = await client.get(f"/api/v1/projects/{project_id}")
    assert unauth_res.status_code == 401

    # User 2 GET User 1's project -> 404
    cross_res = await client.get(f"/api/v1/projects/{project_id}", headers=headers2)
    assert cross_res.status_code == 404
