import pytest
import uuid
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


async def _create_project_helper(client, headers, db_session, suffix: str = "wrk1"):
    c_res = await client.post(
        "/api/v1/customers",
        json={
            "name": f"Worker Cust {suffix}",
            "email": f"worker_cust_{suffix}@test.com",
            "phone": "9999999999",
            "address": "123 Worker St",
        },
        headers=headers,
    )
    customer_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={
            "customer_id": customer_id,
            "name": f"Worker Building {suffix}",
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

    brand = PaintBrand(name=f"Worker Brand {suffix}")
    db_session.add(brand)
    await db_session.flush()

    product = PaintProduct(
        brand_id=brand.id,
        name=f"Worker Paint {suffix}",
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
            "title": f"Worker Estimate {suffix}",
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
            "name": f"Worker Project {suffix}",
            "customer_id": customer_id,
            "building_id": building_id,
            "quotation_id": quotation_id,
        },
        headers=headers,
    )
    return proj_res.json()["id"]


from app.models.labour_role import LabourRole


async def _get_labour_role_helper(db_session, suffix: str = "r1"):
    role = LabourRole(name=f"Painter Role {suffix}")
    db_session.add(role)
    await db_session.commit()
    await db_session.refresh(role)
    return str(role.id)




@pytest.mark.asyncio
async def test_project_worker_crud_flow(client, db_session):
    headers = await _register_and_login(client, "Worker User 1", "worker1@test.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="crud")
    role_id = await _get_labour_role_helper(db_session, suffix="crud")

    # 1. Create worker
    create_res = await client.post(
        f"/api/v1/projects/{project_id}/workers",
        json={
            "name": "John Painter",
            "phone": "+1 555-0199",
            "labour_role_id": role_id,
        },
        headers=headers,
    )
    assert create_res.status_code == 201
    w_data = create_res.json()
    assert w_data["name"] == "John Painter"
    assert w_data["phone"] == "+1 555-0199"
    assert w_data["labour_role_id"] == role_id
    assert w_data["role_name"] is not None
    assert w_data["project_id"] == project_id
    worker_id = w_data["id"]

    # 2. Get worker
    get_res = await client.get(
        f"/api/v1/projects/{project_id}/workers/{worker_id}",
        headers=headers,
    )
    assert get_res.status_code == 200
    assert get_res.json()["id"] == worker_id

    # 3. List workers
    list_res = await client.get(
        f"/api/v1/projects/{project_id}/workers",
        headers=headers,
    )
    assert list_res.status_code == 200
    list_data = list_res.json()
    assert list_data["total"] == 1
    assert list_data["items"][0]["id"] == worker_id

    # 4. Update worker
    update_res = await client.put(
        f"/api/v1/projects/{project_id}/workers/{worker_id}",
        json={"name": "John Master Painter", "phone": "+1 555-9999"},
        headers=headers,
    )
    assert update_res.status_code == 200
    updated_data = update_res.json()
    assert updated_data["name"] == "John Master Painter"
    assert updated_data["phone"] == "+1 555-9999"

    # 5. Delete worker
    del_res = await client.delete(
        f"/api/v1/projects/{project_id}/workers/{worker_id}",
        headers=headers,
    )
    assert del_res.status_code == 204

    # 6. Verify deleted
    get_del = await client.get(
        f"/api/v1/projects/{project_id}/workers/{worker_id}",
        headers=headers,
    )
    assert get_del.status_code == 404


@pytest.mark.asyncio
async def test_project_worker_auth_and_ownership(client, db_session):
    user1_headers = await _register_and_login(client, "Worker User A", "workera@test.com")
    user2_headers = await _register_and_login(client, "Worker User B", "workerb@test.com")

    project_id = await _create_project_helper(client, user1_headers, db_session, suffix="own")
    role_id = await _get_labour_role_helper(db_session, suffix="own")

    create_res = await client.post(
        f"/api/v1/projects/{project_id}/workers",
        json={
            "name": "Alice Site Lead",
            "phone": "555-0123",
            "labour_role_id": role_id,
        },
        headers=user1_headers,
    )
    assert create_res.status_code == 201
    worker_id = create_res.json()["id"]

    # 1. Unauthenticated request -> 401
    unauth_res = await client.get(f"/api/v1/projects/{project_id}/workers")
    assert unauth_res.status_code == 401

    # 2. Cross-user access to list -> 404
    cross_list = await client.get(
        f"/api/v1/projects/{project_id}/workers",
        headers=user2_headers,
    )
    assert cross_list.status_code == 404

    # 3. Cross-user access to get worker -> 404
    cross_get = await client.get(
        f"/api/v1/projects/{project_id}/workers/{worker_id}",
        headers=user2_headers,
    )
    assert cross_get.status_code == 404

    # 4. Cross-user access to update worker -> 404
    cross_put = await client.put(
        f"/api/v1/projects/{project_id}/workers/{worker_id}",
        json={"name": "Hacked Name"},
        headers=user2_headers,
    )
    assert cross_put.status_code == 404

    # 5. Cross-user access to delete worker -> 404
    cross_del = await client.delete(
        f"/api/v1/projects/{project_id}/workers/{worker_id}",
        headers=user2_headers,
    )
    assert cross_del.status_code == 404


@pytest.mark.asyncio
async def test_project_worker_validation(client, db_session):
    headers = await _register_and_login(client, "Worker User Val", "workerval@test.com")
    project_id = await _create_project_helper(client, headers, db_session, suffix="val")
    role_id = await _get_labour_role_helper(db_session, suffix="val")


    # 1. Missing name -> 422
    res1 = await client.post(
        f"/api/v1/projects/{project_id}/workers",
        json={"phone": "123456", "labour_role_id": role_id},
        headers=headers,
    )
    assert res1.status_code == 422

    # 2. Blank name -> 422
    res2 = await client.post(
        f"/api/v1/projects/{project_id}/workers",
        json={"name": "", "phone": "123456", "labour_role_id": role_id},
        headers=headers,
    )
    assert res2.status_code == 422

    # 3. Missing phone -> 422
    res3 = await client.post(
        f"/api/v1/projects/{project_id}/workers",
        json={"name": "Bob", "labour_role_id": role_id},
        headers=headers,
    )
    assert res3.status_code == 422

    # 4. Non-existent labour_role_id -> 404
    fake_role_id = str(uuid.uuid4())
    res4 = await client.post(
        f"/api/v1/projects/{project_id}/workers",
        json={"name": "Bob", "phone": "123456", "labour_role_id": fake_role_id},
        headers=headers,
    )
    assert res4.status_code == 404

    # 5. Non-existent project_id -> 404
    fake_proj_id = str(uuid.uuid4())
    res5 = await client.post(
        f"/api/v1/projects/{fake_proj_id}/workers",
        json={"name": "Bob", "phone": "123456", "labour_role_id": role_id},
        headers=headers,
    )
    assert res5.status_code == 404
