import asyncio
from uuid import uuid4
import pytest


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
        json={"name": c_name, "email": f"{c_name.lower().replace(' ', '')}@test.com"},
        headers=headers,
    )
    customer_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={"customer_id": customer_id, "name": b_name, "building_type": "RESIDENTIAL", "number_of_floors": 2},
        headers=headers,
    )
    building_id = b_res.json()["id"]
    return customer_id, building_id


@pytest.mark.asyncio
async def test_estimate_creation_and_ownership_validation(client):
    headers1 = await _register_and_login(client, "User One", "user1_est@example.com")
    headers2 = await _register_and_login(client, "User Two", "user2_est@example.com")

    c1_id, b1_id = await _create_customer_and_building(client, headers1, "Customer One", "Villa One")
    c2_id, b2_id = await _create_customer_and_building(client, headers2, "Customer Two", "Villa Two")

    # Valid creation for User 1
    create_res = await client.post(
        "/api/v1/estimates",
        json={
            "customer_id": c1_id,
            "building_id": b1_id,
            "title": "Villa Painting Estimate 2026",
            "notes": "Full interior and exterior paint work",
        },
        headers=headers1,
    )
    assert create_res.status_code == 201
    data = create_res.json()
    assert data["id"] is not None
    assert data["estimate_number"].startswith("EST-")
    assert data["status"] == "DRAFT"
    assert data["subtotal"] == "0.00"
    assert data["total"] == "0.00"

    est1_id = data["id"]

    # Cross-tenant attempt: User 1 tries using Customer 2 & Building 2 -> 404
    cross_res1 = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c2_id, "building_id": b2_id, "title": "Cross Tenant Estimate"},
        headers=headers1,
    )
    assert cross_res1.status_code == 404

    # Mismatched building attempt: User 1 tries using Customer 1 with Building 2 (owned by Customer 2) -> 404
    mismatch_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c1_id, "building_id": b2_id, "title": "Mismatched Estimate"},
        headers=headers1,
    )
    assert mismatch_res.status_code == 404

    # User 2 attempts to GET User 1's estimate -> 404
    get_res = await client.get(f"/api/v1/estimates/{est1_id}", headers=headers2)
    assert get_res.status_code == 404


@pytest.mark.asyncio
async def test_estimate_list_and_filters(client):
    headers = await _register_and_login(client, "User List", "user_list_est@example.com")
    c_id, b_id = await _create_customer_and_building(client, headers, "Cust List", "Build List")

    for i in range(3):
        await client.post(
            "/api/v1/estimates",
            json={"customer_id": c_id, "building_id": b_id, "title": f"Estimate {i+1}"},
            headers=headers,
        )

    # List estimates
    res = await client.get("/api/v1/estimates", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 3
    assert len(data["items"]) == 3

    # Filter by customer_id
    res_c = await client.get(f"/api/v1/estimates?customer_id={c_id}", headers=headers)
    assert res_c.status_code == 200
    assert res_c.json()["total"] == 3

    # Filter by status
    res_s = await client.get("/api/v1/estimates?status=DRAFT", headers=headers)
    assert res_s.status_code == 200
    assert res_s.json()["total"] == 3


@pytest.mark.asyncio
async def test_estimate_update_and_delete_lifecycle(client):
    headers = await _register_and_login(client, "User Lifecycle", "user_lc_est@example.com")
    c_id, b_id = await _create_customer_and_building(client, headers, "Cust LC", "Build LC")

    res_create = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c_id, "building_id": b_id, "title": "Initial Title"},
        headers=headers,
    )
    est_id = res_create.json()["id"]

    # Update draft title & notes
    res_update = await client.put(
        f"/api/v1/estimates/{est_id}",
        json={"title": "Updated Title", "notes": "New notes"},
        headers=headers,
    )
    assert res_update.status_code == 200
    assert res_update.json()["title"] == "Updated Title"
    assert res_update.json()["notes"] == "New notes"

    # Finalize estimate
    res_fin = await client.put(
        f"/api/v1/estimates/{est_id}",
        json={"status": "FINALIZED"},
        headers=headers,
    )
    assert res_fin.status_code == 200
    assert res_fin.json()["status"] == "FINALIZED"

    # Attempt to update finalized estimate -> 400
    res_edit_fin = await client.put(
        f"/api/v1/estimates/{est_id}",
        json={"title": "Should Fail"},
        headers=headers,
    )
    assert res_edit_fin.status_code == 400

    # Attempt to delete finalized estimate -> 400
    res_del_fin = await client.delete(f"/api/v1/estimates/{est_id}", headers=headers)
    assert res_del_fin.status_code == 400

    # Create another draft estimate and delete it -> 204
    res_create2 = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c_id, "building_id": b_id, "title": "Draft to Delete"},
        headers=headers,
    )
    est2_id = res_create2.json()["id"]

    res_del_draft = await client.delete(f"/api/v1/estimates/{est2_id}", headers=headers)
    assert res_del_draft.status_code == 204


@pytest.mark.asyncio
async def test_estimate_number_uniqueness(client):
    headers = await _register_and_login(client, "User Num", "user_num_est@example.com")
    c_id, b_id = await _create_customer_and_building(client, headers, "Cust Num", "Build Num")

    res1 = await client.post("/api/v1/estimates", json={"customer_id": c_id, "building_id": b_id, "title": "Est 1"}, headers=headers)
    res2 = await client.post("/api/v1/estimates", json={"customer_id": c_id, "building_id": b_id, "title": "Est 2"}, headers=headers)

    num1 = res1.json()["estimate_number"]
    num2 = res2.json()["estimate_number"]

    assert num1 != num2
    assert num1.startswith("EST-")
    assert num2.startswith("EST-")
