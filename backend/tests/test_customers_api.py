import pytest


async def _register_and_login(client, name: str, email: str, password: str = "Password123!"):
    reg_res = await client.post(
        "/api/v1/auth/register",
        json={"name": name, "email": email, "password": password},
    )
    assert reg_res.status_code == 201

    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_create_customer_authenticated(client):
    headers = await _register_and_login(client, "User One", "user1@example.com")

    payload = {
        "name": "Ramesh Kumar",
        "phone": "9876543210",
        "email": "ramesh@example.com",
        "address": "Bangalore, Karnataka",
        "notes": "3 BHK house painting",
    }
    response = await client.post("/api/v1/customers", json=payload, headers=headers)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Ramesh Kumar"
    assert data["phone"] == "9876543210"
    assert data["email"] == "ramesh@example.com"
    assert data["address"] == "Bangalore, Karnataka"
    assert data["notes"] == "3 BHK house painting"
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


@pytest.mark.asyncio
async def test_create_customer_unauthenticated(client):
    payload = {"name": "Unauthenticated Customer"}
    response = await client.post("/api/v1/customers", json=payload)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_customer_validation(client):
    headers = await _register_and_login(client, "Val User", "val@example.com")

    # Missing name
    res1 = await client.post("/api/v1/customers", json={"phone": "999"}, headers=headers)
    assert res1.status_code == 422

    # Empty name
    res2 = await client.post("/api/v1/customers", json={"name": "   "}, headers=headers)
    assert res2.status_code == 422

    # Invalid email format
    res3 = await client.post(
        "/api/v1/customers",
        json={"name": "Valid Name", "email": "invalid-email-format"},
        headers=headers,
    )
    assert res3.status_code == 422

    # Invalid pagination
    res4 = await client.get("/api/v1/customers?page=0", headers=headers)
    assert res4.status_code == 422

    res5 = await client.get("/api/v1/customers?limit=150", headers=headers)
    assert res5.status_code == 422


@pytest.mark.asyncio
async def test_get_customer_own_and_other(client):
    headers_a = await _register_and_login(client, "User A", "usera@example.com")
    headers_b = await _register_and_login(client, "User B", "userb@example.com")

    # User A creates Customer A
    res_create = await client.post(
        "/api/v1/customers",
        json={"name": "Customer A1"},
        headers=headers_a,
    )
    assert res_create.status_code == 201
    cust_a_id = res_create.json()["id"]

    # User A gets own customer -> 200
    res_get_a = await client.get(f"/api/v1/customers/{cust_a_id}", headers=headers_a)
    assert res_get_a.status_code == 200
    assert res_get_a.json()["name"] == "Customer A1"

    # User B attempts to get Customer A -> 404
    res_get_b = await client.get(f"/api/v1/customers/{cust_a_id}", headers=headers_b)
    assert res_get_b.status_code == 404


@pytest.mark.asyncio
async def test_update_customer_own_and_other(client):
    headers_a = await _register_and_login(client, "User A Update", "usera_up@example.com")
    headers_b = await _register_and_login(client, "User B Update", "userb_up@example.com")

    # User A creates Customer A
    res_create = await client.post(
        "/api/v1/customers",
        json={"name": "Original Name", "phone": "1111111111"},
        headers=headers_a,
    )
    cust_id = res_create.json()["id"]

    # User B attempts to update Customer A -> 404
    res_up_b = await client.put(
        f"/api/v1/customers/{cust_id}",
        json={"name": "Hacked Name"},
        headers=headers_b,
    )
    assert res_up_b.status_code == 404

    # User A updates own customer -> 200
    res_up_a = await client.put(
        f"/api/v1/customers/{cust_id}",
        json={"name": "Updated Name", "notes": "New note"},
        headers=headers_a,
    )
    assert res_up_a.status_code == 200
    assert res_up_a.json()["name"] == "Updated Name"
    assert res_up_a.json()["notes"] == "New note"
    assert res_up_a.json()["phone"] == "1111111111"


@pytest.mark.asyncio
async def test_delete_customer_own_and_other(client):
    headers_a = await _register_and_login(client, "User A Del", "usera_del@example.com")
    headers_b = await _register_and_login(client, "User B Del", "userb_del@example.com")

    # User A creates Customer A
    res_create = await client.post(
        "/api/v1/customers",
        json={"name": "ToDelete Customer"},
        headers=headers_a,
    )
    cust_id = res_create.json()["id"]

    # User B attempts to delete Customer A -> 404
    res_del_b = await client.delete(f"/api/v1/customers/{cust_id}", headers=headers_b)
    assert res_del_b.status_code == 404

    # User A deletes own customer -> 204
    res_del_a = await client.delete(f"/api/v1/customers/{cust_id}", headers=headers_a)
    assert res_del_a.status_code == 204

    # User A GET now returns 404
    res_get_a = await client.get(f"/api/v1/customers/{cust_id}", headers=headers_a)
    assert res_get_a.status_code == 404


@pytest.mark.asyncio
async def test_list_and_pagination(client):
    headers = await _register_and_login(client, "User List", "user_list@example.com")

    for i in range(5):
        await client.post(
            "/api/v1/customers",
            json={"name": f"Customer {i+1}"},
            headers=headers,
        )

    # Page 1, limit 2
    res_p1 = await client.get("/api/v1/customers?page=1&limit=2", headers=headers)
    assert res_p1.status_code == 200
    data_p1 = res_p1.json()
    assert data_p1["total"] == 5
    assert data_p1["page"] == 1
    assert data_p1["limit"] == 2
    assert data_p1["pages"] == 3
    assert len(data_p1["items"]) == 2

    # Page 3, limit 2
    res_p3 = await client.get("/api/v1/customers?page=3&limit=2", headers=headers)
    assert res_p3.status_code == 200
    data_p3 = res_p3.json()
    assert len(data_p3["items"]) == 1


@pytest.mark.asyncio
async def test_customer_search(client):
    headers = await _register_and_login(client, "User Search", "user_search@example.com")

    await client.post(
        "/api/v1/customers",
        json={"name": "Alice Smith", "email": "alice@paint.com", "phone": "12345"},
        headers=headers,
    )
    await client.post(
        "/api/v1/customers",
        json={"name": "Bob Builder", "email": "bob@build.com", "phone": "67890"},
        headers=headers,
    )

    # Search name
    res_name = await client.get("/api/v1/customers?search=Alice", headers=headers)
    assert res_name.status_code == 200
    assert len(res_name.json()["items"]) == 1
    assert res_name.json()["items"][0]["name"] == "Alice Smith"

    # Search email
    res_email = await client.get("/api/v1/customers?search=build.com", headers=headers)
    assert res_email.status_code == 200
    assert len(res_email.json()["items"]) == 1
    assert res_email.json()["items"][0]["name"] == "Bob Builder"

    # Search phone
    res_phone = await client.get("/api/v1/customers?search=12345", headers=headers)
    assert res_phone.status_code == 200
    assert len(res_phone.json()["items"]) == 1


@pytest.mark.asyncio
async def test_cross_tenant_security_audit(client):
    """Explicitly verify section 19 cross-tenant isolation scenario."""
    headers_a = await _register_and_login(client, "Tenant A", "tenant_a@example.com")
    headers_b = await _register_and_login(client, "Tenant B", "tenant_b@example.com")

    # Tenant A creates Customer A
    res = await client.post(
        "/api/v1/customers",
        json={"name": "Tenant A Secret Customer", "phone": "9999999999"},
        headers=headers_a,
    )
    cust_a_id = res.json()["id"]

    # Tenant B attempts GET
    get_res = await client.get(f"/api/v1/customers/{cust_a_id}", headers=headers_b)
    assert get_res.status_code == 404

    # Tenant B attempts PUT
    put_res = await client.put(
        f"/api/v1/customers/{cust_a_id}",
        json={"name": "Tampered Name"},
        headers=headers_b,
    )
    assert put_res.status_code == 404

    # Tenant B attempts DELETE
    del_res = await client.delete(f"/api/v1/customers/{cust_a_id}", headers=headers_b)
    assert del_res.status_code == 404

    # Confirm Tenant A's customer still exists unmodified
    verify_res = await client.get(f"/api/v1/customers/{cust_a_id}", headers=headers_a)
    assert verify_res.status_code == 200
    assert verify_res.json()["name"] == "Tenant A Secret Customer"
