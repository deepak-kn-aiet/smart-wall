import decimal
from uuid import uuid4
import pytest

from app.models.labour_rate import LabourRate
from app.models.labour_role import LabourRole
from app.models.labour_work_type import LabourWorkType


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
async def test_labour_unauthenticated_access(client):
    assert (await client.get("/api/v1/labour-roles")).status_code == 401
    assert (await client.get("/api/v1/labour-work-types")).status_code == 401
    assert (await client.get("/api/v1/labour-rates")).status_code == 401


@pytest.mark.asyncio
async def test_labour_roles_and_work_types_api(client, db_session):
    headers = await _register_and_login(client, "Labour User 1", "luser1@example.com")

    role = LabourRole(name="Master Painter")
    wt = LabourWorkType(name="Custom Finishing")
    db_session.add_all([role, wt])
    await db_session.commit()

    # List roles
    res_roles = await client.get("/api/v1/labour-roles", headers=headers)
    assert res_roles.status_code == 200
    assert len(res_roles.json()["items"]) >= 1

    # Get role by ID
    res_get_role = await client.get(f"/api/v1/labour-roles/{role.id}", headers=headers)
    assert res_get_role.status_code == 200
    assert res_get_role.json()["name"] == "Master Painter"

    # Get invalid role ID -> 404
    assert (await client.get(f"/api/v1/labour-roles/{uuid4()}", headers=headers)).status_code == 404

    # List work types
    res_wts = await client.get("/api/v1/labour-work-types", headers=headers)
    assert res_wts.status_code == 200
    assert len(res_wts.json()["items"]) >= 1

    # Get work type by ID
    res_get_wt = await client.get(f"/api/v1/labour-work-types/{wt.id}", headers=headers)
    assert res_get_wt.status_code == 200
    assert res_get_wt.json()["name"] == "Custom Finishing"

    # Get invalid work type ID -> 404
    assert (await client.get(f"/api/v1/labour-work-types/{uuid4()}", headers=headers)).status_code == 404


@pytest.mark.asyncio
async def test_labour_rates_api(client, db_session):
    headers = await _register_and_login(client, "Labour User 2", "luser2@example.com")

    role = LabourRole(name="Super Painter")
    wt = LabourWorkType(name="Super Painting")
    db_session.add_all([role, wt])
    await db_session.commit()

    rate = LabourRate(
        labour_role_id=role.id,
        work_type_id=wt.id,
        rate=decimal.Decimal("12.50"),
        unit="PER_SQFT",
        description="Super rate",
    )
    db_session.add(rate)
    await db_session.commit()

    # List rates
    res_list = await client.get("/api/v1/labour-rates", headers=headers)
    assert res_list.status_code == 200
    assert len(res_list.json()["items"]) >= 1

    # Filter by role_id and unit
    res_filter = await client.get(
        f"/api/v1/labour-rates?labour_role_id={role.id}&unit=PER_SQFT", headers=headers
    )
    assert res_filter.status_code == 200
    items = res_filter.json()["items"]
    assert any(r["rate"] == "12.50" for r in items)

    # Search
    res_search = await client.get("/api/v1/labour-rates?search=Super", headers=headers)
    assert res_search.status_code == 200
    assert len(res_search.json()["items"]) >= 1

    # Get single rate
    res_get = await client.get(f"/api/v1/labour-rates/{rate.id}", headers=headers)
    assert res_get.status_code == 200
    data = res_get.json()
    assert data["rate"] == "12.50"
    assert data["labour_role"]["name"] == "Super Painter"
    assert data["work_type"]["name"] == "Super Painting"


@pytest.mark.asyncio
async def test_security_unrestricted_labour_writes_prohibited(client):
    """Section 23/27 explicit security audit: confirm normal users CANNOT perform unrestricted labour writes."""
    headers = await _register_and_login(client, "Normal Labour User", "norm_labour@example.com")

    assert (
        await client.post("/api/v1/labour-roles", json={"name": "Hacked Role"}, headers=headers)
    ).status_code in (404, 405)
    assert (
        await client.post("/api/v1/labour-work-types", json={"name": "Hacked WT"}, headers=headers)
    ).status_code in (404, 405)
    assert (
        await client.post("/api/v1/labour-rates", json={"rate": "100.00"}, headers=headers)
    ).status_code in (404, 405)
