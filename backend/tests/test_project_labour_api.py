import pytest
from app.models.labour_rate import LabourRate
from app.models.labour_role import LabourRole
from app.models.labour_work_type import LabourWorkType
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


async def _create_project_and_labour_catalog_helper(client, headers, db_session, suffix: str = "pl1"):
    c_res = await client.post(
        "/api/v1/customers",
        json={
            "name": f"PL Customer {suffix}",
            "email": f"pl_cust_{suffix}@test.com",
            "phone": "9999999999",
            "address": "123 PL St",
        },
        headers=headers,
    )
    customer_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={
            "customer_id": customer_id,
            "name": f"PL Building {suffix}",
            "building_type": "RESIDENTIAL",
            "number_of_floors": 1,
        },
        headers=headers,
    )
    building_id = b_res.json()["id"]

    await client.post(
        f"/api/v1/buildings/{building_id}/rooms",
        json={"name": "Living Room", "length": 12.0, "width": 10.0, "height": 9.0},
        headers=headers,
    )

    brand = PaintBrand(name=f"PL Brand {suffix}")
    db_session.add(brand)
    await db_session.flush()

    product = PaintProduct(
        brand_id=brand.id,
        name=f"PL Paint {suffix}",
        paint_type="INTERIOR_EMULSION",
        finish="SATIN",
        coverage_sqft_per_litre=110.0,
        price_per_litre=35.0,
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
            "title": f"PL Estimate {suffix}",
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
            "name": f"PL Project Execution {suffix}",
            "customer_id": customer_id,
            "building_id": building_id,
            "quotation_id": quotation_id,
        },
        headers=headers,
    )
    project_id = proj_res.json()["id"]

    # Catalog entries
    role = LabourRole(name=f"Painter Role {suffix}", description="Senior Painter")
    work_type = LabourWorkType(name=f"Wall Priming Work {suffix}", description="Surface preparation")
    db_session.add_all([role, work_type])
    await db_session.flush()

    rate = LabourRate(
        labour_role_id=role.id,
        work_type_id=work_type.id,
        rate=50.0,
        unit="PER_DAY",
        description="Daily painter rate",
    )
    db_session.add(rate)
    await db_session.commit()

    return project_id, str(role.id), str(work_type.id), str(rate.id)


@pytest.mark.asyncio
async def test_project_labour_unauthenticated(client, db_session):
    headers = await _register_and_login(client, "PL User 1", "pl1@example.com")
    project_id, _, _, _ = await _create_project_and_labour_catalog_helper(client, headers, db_session, suffix="unauth")

    res = await client.get(f"/api/v1/projects/{project_id}/labour")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_create_project_labour_success(client, db_session):
    headers = await _register_and_login(client, "PL User 2", "pl2@example.com")
    project_id, role_id, work_type_id, rate_id = await _create_project_and_labour_catalog_helper(client, headers, db_session, suffix="create")

    res = await client.post(
        f"/api/v1/projects/{project_id}/labour",
        json={
            "labour_role_id": role_id,
            "work_type_id": work_type_id,
            "labour_rate_id": rate_id,
            "planned_quantity": 2.5,
        },
        headers=headers,
    )
    assert res.status_code == 201
    data = res.json()
    assert data["project_id"] == project_id
    assert data["labour_role_id"] == role_id
    assert data["work_type_id"] == work_type_id
    assert data["labour_rate_id"] == rate_id
    assert data["planned_quantity"] == 2.5
    assert data["role_name"] is not None
    assert data["work_type_name"] is not None
    assert data["rate_amount"] == 50.0
    assert data["rate_unit"] == "PER_DAY"


@pytest.mark.asyncio
async def test_rate_relationship_mismatch_rejected(client, db_session):
    headers = await _register_and_login(client, "PL User 3", "pl3@example.com")
    project_id, role_id, work_type_id, rate_id = await _create_project_and_labour_catalog_helper(client, headers, db_session, suffix="mismatch")

    # Create another role
    other_role = LabourRole(name="Mismatched Helper Role", description="Helper")
    db_session.add(other_role)
    await db_session.commit()
    other_role_id = str(other_role.id)

    # Submit rate_id with a different role_id -> 400 Bad Request
    res = await client.post(
        f"/api/v1/projects/{project_id}/labour",
        json={
            "labour_role_id": other_role_id,
            "work_type_id": work_type_id,
            "labour_rate_id": rate_id,
            "planned_quantity": 1.0,
        },
        headers=headers,
    )
    assert res.status_code == 400
    assert "does not match" in res.json()["detail"]


@pytest.mark.asyncio
async def test_duplicate_project_labour_rejected(client, db_session):
    headers = await _register_and_login(client, "PL User 4", "pl4@example.com")
    project_id, role_id, work_type_id, rate_id = await _create_project_and_labour_catalog_helper(client, headers, db_session, suffix="dup")

    payload = {
        "labour_role_id": role_id,
        "work_type_id": work_type_id,
        "labour_rate_id": rate_id,
        "planned_quantity": 3.0,
    }

    # First creation
    await client.post(f"/api/v1/projects/{project_id}/labour", json=payload, headers=headers)

    # Duplicate -> 409
    dup_res = await client.post(f"/api/v1/projects/{project_id}/labour", json=payload, headers=headers)
    assert dup_res.status_code == 409


@pytest.mark.asyncio
async def test_list_and_get_project_labour(client, db_session):
    headers = await _register_and_login(client, "PL User 5", "pl5@example.com")
    project_id, role_id, work_type_id, rate_id = await _create_project_and_labour_catalog_helper(client, headers, db_session, suffix="list")

    create_res = await client.post(
        f"/api/v1/projects/{project_id}/labour",
        json={
            "labour_role_id": role_id,
            "work_type_id": work_type_id,
            "labour_rate_id": rate_id,
            "planned_quantity": 4.0,
        },
        headers=headers,
    )
    pl_id = create_res.json()["id"]

    # List
    list_res = await client.get(f"/api/v1/projects/{project_id}/labour", headers=headers)
    assert list_res.status_code == 200
    assert list_res.json()["total"] == 1
    assert list_res.json()["items"][0]["id"] == pl_id

    # Get Single
    get_res = await client.get(f"/api/v1/projects/{project_id}/labour/{pl_id}", headers=headers)
    assert get_res.status_code == 200
    assert get_res.json()["id"] == pl_id
    assert get_res.json()["planned_quantity"] == 4.0


@pytest.mark.asyncio
async def test_update_and_delete_project_labour(client, db_session):
    headers = await _register_and_login(client, "PL User 6", "pl6@example.com")
    project_id, role_id, work_type_id, rate_id = await _create_project_and_labour_catalog_helper(client, headers, db_session, suffix="crud")

    create_res = await client.post(
        f"/api/v1/projects/{project_id}/labour",
        json={
            "labour_role_id": role_id,
            "work_type_id": work_type_id,
            "labour_rate_id": rate_id,
            "planned_quantity": 2.0,
        },
        headers=headers,
    )
    pl_id = create_res.json()["id"]

    # Update
    up_res = await client.put(
        f"/api/v1/projects/{project_id}/labour/{pl_id}",
        json={"planned_quantity": 5.0},
        headers=headers,
    )
    assert up_res.status_code == 200
    assert up_res.json()["planned_quantity"] == 5.0

    # Delete
    del_res = await client.delete(f"/api/v1/projects/{project_id}/labour/{pl_id}", headers=headers)
    assert del_res.status_code == 204

    # Verify deleted -> 404
    get_del = await client.get(f"/api/v1/projects/{project_id}/labour/{pl_id}", headers=headers)
    assert get_del.status_code == 404


@pytest.mark.asyncio
async def test_cross_user_isolation(client, db_session):
    headers1 = await _register_and_login(client, "Owner PL User", "pl_owner@example.com")
    headers2 = await _register_and_login(client, "Other PL User", "pl_other@example.com")
    project_id, role_id, work_type_id, rate_id = await _create_project_and_labour_catalog_helper(client, headers1, db_session, suffix="iso")

    create_res = await client.post(
        f"/api/v1/projects/{project_id}/labour",
        json={
            "labour_role_id": role_id,
            "work_type_id": work_type_id,
            "labour_rate_id": rate_id,
            "planned_quantity": 2.0,
        },
        headers=headers1,
    )
    pl_id = create_res.json()["id"]

    # User 2 list User 1's project labour -> 404
    assert (await client.get(f"/api/v1/projects/{project_id}/labour", headers=headers2)).status_code == 404

    # User 2 get User 1's project labour -> 404
    assert (await client.get(f"/api/v1/projects/{project_id}/labour/{pl_id}", headers=headers2)).status_code == 404

    # User 2 update User 1's project labour -> 404
    assert (await client.put(f"/api/v1/projects/{project_id}/labour/{pl_id}", json={"planned_quantity": 10.0}, headers=headers2)).status_code == 404

    # User 2 delete User 1's project labour -> 404
    assert (await client.delete(f"/api/v1/projects/{project_id}/labour/{pl_id}", headers=headers2)).status_code == 404
