import pytest
from app.models.construction_stage import ConstructionStage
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


async def _create_project_helper(client, headers, db_session, suffix: str = "prog1"):
    c_res = await client.post(
        "/api/v1/customers",
        json={
            "name": f"Prog Customer {suffix}",
            "email": f"prog_cust_{suffix}@test.com",
            "phone": "9999999999",
            "address": "123 Prog St",
        },
        headers=headers,
    )
    customer_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={
            "customer_id": customer_id,
            "name": f"Prog Building {suffix}",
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

    brand = PaintBrand(name=f"Prog Brand {suffix}")
    db_session.add(brand)
    await db_session.flush()

    product = PaintProduct(
        brand_id=brand.id,
        name=f"Prog Paint {suffix}",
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
            "title": f"Prog Estimate {suffix}",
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
            "name": f"Prog Project Execution {suffix}",
            "customer_id": customer_id,
            "building_id": building_id,
            "quotation_id": quotation_id,
        },
        headers=headers,
    )
    return proj_res.json()["id"]


@pytest.mark.asyncio
async def test_progress_unauthenticated(client, db_session):
    headers = await _register_and_login(client, "Prog User 1", "prog1@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="unauth")

    res = await client.get(f"/api/v1/projects/{project_id}/progress")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_progress_cross_user_isolation(client, db_session):
    headers1 = await _register_and_login(client, "Owner Prog User", "prog_owner@example.com")
    headers2 = await _register_and_login(client, "Other Prog User", "prog_other@example.com")
    project_id = await _create_project_helper(client, headers1, db_session, suffix="cross")

    res = await client.get(f"/api/v1/projects/{project_id}/progress", headers=headers2)
    assert res.status_code == 404


@pytest.mark.asyncio
async def test_progress_initial_state(client, db_session):
    headers = await _register_and_login(client, "Prog User Init", "prog_init@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="init")

    res = await client.get(f"/api/v1/projects/{project_id}/progress", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["project_id"] == project_id
    assert data["total_stages"] == 7
    assert data["completed_stages"] == 0
    assert data["current_stage"] is not None
    assert data["current_stage"]["stage"] == "PLANNING"
    assert data["current_stage"]["sequence"] == 1
    assert data["current_stage"]["status"] == "PENDING"

    # Verify NO percentage fields present
    assert "percentage" not in data
    assert "progress_percentage" not in data


@pytest.mark.asyncio
async def test_progress_transitions_and_current_stage(client, db_session):
    headers = await _register_and_login(client, "Prog User Trans", "prog_trans@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="trans")

    stages_res = await client.get(f"/api/v1/projects/{project_id}/stages", headers=headers)
    items = stages_res.json()["items"]
    stage1_id = items[0]["id"]
    stage2_id = items[1]["id"]

    # 1. Start Stage 1 (PLANNING)
    await client.post(f"/api/v1/stages/{stage1_id}/start", headers=headers)
    prog1 = (await client.get(f"/api/v1/projects/{project_id}/progress", headers=headers)).json()
    assert prog1["total_stages"] == 7
    assert prog1["completed_stages"] == 0
    assert prog1["current_stage"]["stage"] == "PLANNING"
    assert prog1["current_stage"]["status"] == "IN_PROGRESS"

    # 2. Complete Stage 1 (PLANNING)
    await client.post(f"/api/v1/stages/{stage1_id}/complete", headers=headers)
    prog2 = (await client.get(f"/api/v1/projects/{project_id}/progress", headers=headers)).json()
    assert prog2["total_stages"] == 7
    assert prog2["completed_stages"] == 1
    assert prog2["current_stage"]["stage"] == "SITE_PREPARATION"
    assert prog2["current_stage"]["status"] == "PENDING"

    # 3. Start Stage 2 (SITE_PREPARATION)
    await client.post(f"/api/v1/stages/{stage2_id}/start", headers=headers)
    prog3 = (await client.get(f"/api/v1/projects/{project_id}/progress", headers=headers)).json()
    assert prog3["total_stages"] == 7
    assert prog3["completed_stages"] == 1
    assert prog3["current_stage"]["stage"] == "SITE_PREPARATION"
    assert prog3["current_stage"]["status"] == "IN_PROGRESS"


@pytest.mark.asyncio
async def test_progress_all_stages_completed(client, db_session):
    headers = await _register_and_login(client, "Prog User All", "prog_all@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="all")

    stages_res = await client.get(f"/api/v1/projects/{project_id}/stages", headers=headers)
    items = stages_res.json()["items"]

    # Transition through all 7 stages sequentially
    for stage_item in items:
        sid = stage_item["id"]
        await client.post(f"/api/v1/stages/{sid}/start", headers=headers)
        await client.post(f"/api/v1/stages/{sid}/complete", headers=headers)

    res = await client.get(f"/api/v1/projects/{project_id}/progress", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["total_stages"] == 7
    assert data["completed_stages"] == 7
    assert data["current_stage"] is None


@pytest.mark.asyncio
async def test_progress_zero_stages_project(client, db_session):
    headers = await _register_and_login(client, "Prog Zero User", "prog_zero@example.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="zero")

    # Manually delete stage records for this test project
    stages_res = await client.get(f"/api/v1/projects/{project_id}/stages", headers=headers)
    items = stages_res.json()["items"]
    for item in items:
        from uuid import UUID
        from sqlalchemy import delete
        await db_session.execute(delete(ConstructionStage).where(ConstructionStage.id == UUID(item["id"])))
    await db_session.commit()

    res = await client.get(f"/api/v1/projects/{project_id}/progress", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["total_stages"] == 0
    assert data["completed_stages"] == 0
    assert data["current_stage"] is None
