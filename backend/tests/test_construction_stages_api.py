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


async def _create_project_helper(client, headers, db_session, suffix: str = "1"):
    c_res = await client.post(
        "/api/v1/customers",
        json={
            "name": f"Stage Customer {suffix}",
            "email": f"stage_cust_{suffix}@test.com",
            "phone": "9999999999",
            "address": "123 Stage St",
        },
        headers=headers,
    )
    customer_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={
            "customer_id": customer_id,
            "name": f"Stage Building {suffix}",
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

    brand = PaintBrand(name=f"Stage Brand {suffix}")
    db_session.add(brand)
    await db_session.flush()

    product = PaintProduct(
        brand_id=brand.id,
        name=f"Stage Paint {suffix}",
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
            "title": f"Stage Estimate {suffix}",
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
            "name": f"Stage Project Execution {suffix}",
            "customer_id": customer_id,
            "building_id": building_id,
            "quotation_id": quotation_id,
        },
        headers=headers,
    )
    return proj_res.json()["id"]


@pytest.mark.asyncio
async def test_stage_initialization_on_project_creation(client, db_session):
    headers = await _register_and_login(client, "Stage User 1", "stage1@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="init")

    stages_res = await client.get(
        f"/api/v1/projects/{project_id}/stages",
        headers=headers,
    )
    assert stages_res.status_code == 200
    data = stages_res.json()
    assert data["total"] == 7
    items = data["items"]
    assert len(items) == 7

    # Verify standard sequences and names
    expected_stages = [
        "PLANNING",
        "SITE_PREPARATION",
        "SURFACE_PRIMING",
        "FIRST_COAT",
        "SECOND_COAT",
        "INSPECTION",
        "COMPLETED",
    ]
    for idx, item in enumerate(items):
        assert item["sequence"] == idx + 1
        assert item["stage"] == expected_stages[idx]
        assert item["status"] == "PENDING"
        assert item["started_at"] is None
        assert item["completed_at"] is None


@pytest.mark.asyncio
async def test_get_stage_details(client, db_session):
    headers = await _register_and_login(client, "Stage User 2", "stage2@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="get")

    stages_res = await client.get(f"/api/v1/projects/{project_id}/stages", headers=headers)
    first_stage_id = stages_res.json()["items"][0]["id"]

    get_res = await client.get(f"/api/v1/stages/{first_stage_id}", headers=headers)
    assert get_res.status_code == 200
    data = get_res.json()
    assert data["id"] == first_stage_id
    assert data["stage"] == "PLANNING"
    assert data["sequence"] == 1
    assert data["status"] == "PENDING"


@pytest.mark.asyncio
async def test_stage_valid_start_and_complete_transitions(client, db_session):
    headers = await _register_and_login(client, "Stage User 3", "stage3@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="trans")

    stages_res = await client.get(f"/api/v1/projects/{project_id}/stages", headers=headers)
    stage1_id = stages_res.json()["items"][0]["id"]

    # 1. Start Stage 1 (PLANNING)
    start_res = await client.post(f"/api/v1/stages/{stage1_id}/start", headers=headers)
    assert start_res.status_code == 200
    data_start = start_res.json()
    assert data_start["status"] == "IN_PROGRESS"
    assert data_start["started_at"] is not None

    # 2. Complete Stage 1 (PLANNING)
    comp_res = await client.post(f"/api/v1/stages/{stage1_id}/complete", headers=headers)
    assert comp_res.status_code == 200
    data_comp = comp_res.json()
    assert data_comp["status"] == "COMPLETED"
    assert data_comp["completed_at"] is not None


@pytest.mark.asyncio
async def test_stage_invalid_transitions(client, db_session):
    headers = await _register_and_login(client, "Stage User 4", "stage4@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="invalid")

    stages_res = await client.get(f"/api/v1/projects/{project_id}/stages", headers=headers)
    stage1_id = stages_res.json()["items"][0]["id"]

    # Complete on PENDING -> 400
    comp_invalid = await client.post(f"/api/v1/stages/{stage1_id}/complete", headers=headers)
    assert comp_invalid.status_code == 400

    # Valid start
    await client.post(f"/api/v1/stages/{stage1_id}/start", headers=headers)
    # Valid complete
    await client.post(f"/api/v1/stages/{stage1_id}/complete", headers=headers)

    # Re-start on COMPLETED -> 400
    start_invalid = await client.post(f"/api/v1/stages/{stage1_id}/start", headers=headers)
    assert start_invalid.status_code == 400


@pytest.mark.asyncio
async def test_sequential_stage_rule_enforcement(client, db_session):
    headers = await _register_and_login(client, "Stage User 5", "stage5@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="seq")

    stages_res = await client.get(f"/api/v1/projects/{project_id}/stages", headers=headers)
    items = stages_res.json()["items"]
    stage1_id = items[0]["id"]
    stage2_id = items[1]["id"]

    # Attempt starting Stage 2 while Stage 1 is PENDING -> 400 Bad Request
    start_stage2_bad = await client.post(f"/api/v1/stages/{stage2_id}/start", headers=headers)
    assert start_stage2_bad.status_code == 400
    assert "previous stage" in start_stage2_bad.json()["detail"]

    # Start & Complete Stage 1
    await client.post(f"/api/v1/stages/{stage1_id}/start", headers=headers)
    await client.post(f"/api/v1/stages/{stage1_id}/complete", headers=headers)

    # Now starting Stage 2 succeeds!
    start_stage2_good = await client.post(f"/api/v1/stages/{stage2_id}/start", headers=headers)
    assert start_stage2_good.status_code == 200
    assert start_stage2_good.json()["status"] == "IN_PROGRESS"


@pytest.mark.asyncio
async def test_stage_ownership_and_authentication(client, db_session):
    headers1 = await _register_and_login(client, "Owner Stage User", "stage_owner@example.com")
    headers2 = await _register_and_login(client, "Other Stage User", "stage_other@example.com")

    project_id = await _create_project_helper(client, headers1, db_session, suffix="own")
    stages_res = await client.get(f"/api/v1/projects/{project_id}/stages", headers=headers1)
    stage1_id = stages_res.json()["items"][0]["id"]

    # Unauthenticated -> 401
    unauth_res = await client.get(f"/api/v1/stages/{stage1_id}")
    assert unauth_res.status_code == 401

    # User 2 GET User 1's stage -> 404
    cross_get = await client.get(f"/api/v1/stages/{stage1_id}", headers=headers2)
    assert cross_get.status_code == 404

    # User 2 start User 1's stage -> 404
    cross_start = await client.post(f"/api/v1/stages/{stage1_id}/start", headers=headers2)
    assert cross_start.status_code == 404
