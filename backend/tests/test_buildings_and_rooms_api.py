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


@pytest.mark.asyncio
async def test_building_and_room_lifecycle(client):
    headers = await _register_and_login(client, "Building User", "b_user@example.com")

    # 1. Create Customer
    cust_res = await client.post(
        "/api/v1/customers",
        json={"name": "Customer One"},
        headers=headers,
    )
    assert cust_res.status_code == 201
    cust_id = cust_res.json()["id"]

    # 2. Create Building
    b_res = await client.post(
        "/api/v1/buildings",
        json={
            "customer_id": cust_id,
            "name": "Ramesh Villa",
            "building_type": "RESIDENTIAL",
            "number_of_floors": 2,
        },
        headers=headers,
    )
    assert b_res.status_code == 201
    building_id = b_res.json()["id"]
    assert b_res.json()["name"] == "Ramesh Villa"

    # 3. Create Room in Building
    room_res = await client.post(
        f"/api/v1/buildings/{building_id}/rooms",
        json={
            "name": "Living Room",
            "length": 20.0,
            "width": 15.0,
            "height": 10.0,
            "door_count": 1,
            "window_count": 2,
            "door_area": 21.0,
            "window_area": 30.0,
            "ceiling_required": True,
        },
        headers=headers,
    )
    assert room_res.status_code == 201
    room_data = room_res.json()
    assert room_data["name"] == "Living Room"
    assert room_data["wall_area"] == 700.0
    assert room_data["ceiling_area"] == 300.0
    assert room_data["paintable_wall_area"] == 649.0
    assert room_data["total_paintable_area"] == 949.0
    room_id = room_data["id"]

    # 4. Get Room
    get_room_res = await client.get(f"/api/v1/rooms/{room_id}", headers=headers)
    assert get_room_res.status_code == 200
    assert get_room_res.json()["paintable_wall_area"] == 649.0

    # 5. Get Building Area Summary
    summary_res = await client.get(
        f"/api/v1/buildings/{building_id}/area-summary", headers=headers
    )
    assert summary_res.status_code == 200
    s_data = summary_res.json()
    assert s_data["building_id"] == building_id
    assert s_data["room_count"] == 1
    assert s_data["total_wall_area"] == 700.0
    assert s_data["total_ceiling_area"] == 300.0
    assert s_data["total_paintable_wall_area"] == 649.0
    assert s_data["total_paintable_area"] == 949.0

    # 6. Update Room
    up_room_res = await client.put(
        f"/api/v1/rooms/{room_id}",
        json={"door_area": 10.0},
        headers=headers,
    )
    assert up_room_res.status_code == 200
    assert up_room_res.json()["door_area"] == 10.0
    assert up_room_res.json()["paintable_wall_area"] == 660.0  # 700 - 10 - 30


@pytest.mark.asyncio
async def test_room_invalid_opening_deduction(client):
    headers = await _register_and_login(client, "Deduction User", "ded_user@example.com")
    cust_res = await client.post(
        "/api/v1/customers", json={"name": "Cust"}, headers=headers
    )
    b_res = await client.post(
        "/api/v1/buildings",
        json={"customer_id": cust_res.json()["id"], "name": "Bld"},
        headers=headers,
    )
    b_id = b_res.json()["id"]

    # door_area + window_area (800) > wall_area (700)
    res = await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={
            "name": "Impossible Room",
            "length": 20.0,
            "width": 15.0,
            "height": 10.0,
            "door_area": 400.0,
            "window_area": 400.0,
        },
        headers=headers,
    )
    assert res.status_code == 422
    assert "exceeds total wall area" in res.json()["detail"]


@pytest.mark.asyncio
async def test_building_and_room_cross_tenant_isolation(client):
    """Section 31 explicit security audit testing cross-user isolation for Buildings and Rooms."""
    headers_a = await _register_and_login(client, "Tenant A Bld", "tbld_a@example.com")
    headers_b = await _register_and_login(client, "Tenant B Bld", "tbld_b@example.com")

    # Tenant A setup
    cust_a = (
        await client.post(
            "/api/v1/customers", json={"name": "Customer A"}, headers=headers_a
        )
    ).json()
    bld_a = (
        await client.post(
            "/api/v1/buildings",
            json={"customer_id": cust_a["id"], "name": "Building A"},
            headers=headers_a,
        )
    ).json()
    room_a = (
        await client.post(
            f"/api/v1/buildings/{bld_a['id']}/rooms",
            json={"name": "Room A", "length": 10, "width": 10, "height": 10},
            headers=headers_a,
        )
    ).json()

    # Tenant B setup
    cust_b = (
        await client.post(
            "/api/v1/customers", json={"name": "Customer B"}, headers=headers_b
        )
    ).json()

    # Tenant B attempts to create building under Tenant A's customer -> 404
    fake_bld = await client.post(
        "/api/v1/buildings",
        json={"customer_id": cust_a["id"], "name": "Fake Bld"},
        headers=headers_b,
    )
    assert fake_bld.status_code == 404

    # Tenant B attempts to GET/PUT/DELETE Tenant A's building -> 404
    assert (
        await client.get(f"/api/v1/buildings/{bld_a['id']}", headers=headers_b)
    ).status_code == 404
    assert (
        await client.put(
            f"/api/v1/buildings/{bld_a['id']}",
            json={"name": "Hacked"},
            headers=headers_b,
        )
    ).status_code == 404
    assert (
        await client.delete(f"/api/v1/buildings/{bld_a['id']}", headers=headers_b)
    ).status_code == 404

    # Tenant B attempts to create room in Tenant A's building -> 404
    assert (
        await client.post(
            f"/api/v1/buildings/{bld_a['id']}/rooms",
            json={"name": "Fake Room", "length": 10, "width": 10, "height": 10},
            headers=headers_b,
        )
    ).status_code == 404

    # Tenant B attempts GET/PUT/DELETE on Tenant A's room -> 404
    assert (
        await client.get(f"/api/v1/rooms/{room_a['id']}", headers=headers_b)
    ).status_code == 404
    assert (
        await client.put(
            f"/api/v1/rooms/{room_a['id']}",
            json={"name": "Hacked Room"},
            headers=headers_b,
        )
    ).status_code == 404
    assert (
        await client.delete(f"/api/v1/rooms/{room_a['id']}", headers=headers_b)
    ).status_code == 404

    # Tenant B attempts GET area summary for Tenant A's building -> 404
    assert (
        await client.get(
            f"/api/v1/buildings/{bld_a['id']}/area-summary", headers=headers_b
        )
    ).status_code == 404
