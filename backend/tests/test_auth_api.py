import pytest
from app.core.security import hash_password
from app.models.user import User


@pytest.mark.asyncio
async def test_register_success(client):
    payload = {
        "name": "Jane Painter",
        "email": "jane@example.com",
        "password": "SecurePassword123",
        "phone": "9876543210",
        "company_name": "Jane Color Tech",
    }
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Jane Painter"
    assert data["email"] == "jane@example.com"
    assert data["phone"] == "9876543210"
    assert data["company_name"] == "Jane Color Tech"
    assert "id" in data
    assert "password" not in data
    assert "hashed_password" not in data


@pytest.mark.asyncio
async def test_register_duplicate_email(client):
    payload = {
        "name": "Jane Painter",
        "email": "duplicate@example.com",
        "password": "SecurePassword123",
    }
    res1 = await client.post("/api/v1/auth/register", json=payload)
    assert res1.status_code == 201

    res2 = await client.post("/api/v1/auth/register", json=payload)
    assert res2.status_code == 409
    assert res2.json()["detail"] == "Email is already registered"


@pytest.mark.asyncio
async def test_register_validation_errors(client):
    # Invalid email
    res1 = await client.post(
        "/api/v1/auth/register",
        json={"name": "Test", "email": "invalid-email", "password": "SecurePassword123"},
    )
    assert res1.status_code == 422

    # Weak password (<8 chars)
    res2 = await client.post(
        "/api/v1/auth/register",
        json={"name": "Test", "email": "valid@example.com", "password": "short"},
    )
    assert res2.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client):
    reg_payload = {
        "name": "Login User",
        "email": "login@example.com",
        "password": "StrongPassword123",
    }
    await client.post("/api/v1/auth/register", json=reg_payload)

    login_payload = {
        "email": "login@example.com",
        "password": "StrongPassword123",
    }
    response = await client.post("/api/v1/auth/login", json=login_payload)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    reg_payload = {
        "name": "Login User",
        "email": "login2@example.com",
        "password": "StrongPassword123",
    }
    await client.post("/api/v1/auth/register", json=reg_payload)

    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "login2@example.com", "password": "WrongPassword999"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


@pytest.mark.asyncio
async def test_login_unknown_user(client):
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "nonexistent@example.com", "password": "SomePassword123"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


@pytest.mark.asyncio
async def test_login_inactive_user(client, db_session):
    user = User(
        name="Inactive User",
        email="inactive@example.com",
        hashed_password=hash_password("Password123"),
        is_active=False,
    )
    db_session.add(user)
    await db_session.commit()

    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "inactive@example.com", "password": "Password123"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


@pytest.mark.asyncio
async def test_get_me_success(client):
    reg_payload = {
        "name": "Me User",
        "email": "me@example.com",
        "password": "StrongPassword123",
    }
    await client.post("/api/v1/auth/register", json=reg_payload)

    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": "me@example.com", "password": "StrongPassword123"},
    )
    token = login_res.json()["access_token"]

    response = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Me User"
    assert data["email"] == "me@example.com"
    assert "password" not in data
    assert "hashed_password" not in data


@pytest.mark.asyncio
async def test_get_me_unauthorized(client):
    # Missing token
    res1 = await client.get("/api/v1/auth/me")
    assert res1.status_code == 401

    # Invalid token
    res2 = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid.jwt.token"},
    )
    assert res2.status_code == 401


@pytest.mark.asyncio
async def test_get_me_non_existent_user(client):
    from uuid import uuid4
    from app.core.security import create_access_token

    fake_user_id = str(uuid4())
    token = create_access_token(subject=fake_user_id)

    response = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401

