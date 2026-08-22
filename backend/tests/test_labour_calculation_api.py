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


async def _create_customer_and_building(client, headers, c_name: str, b_name: str):
    c_res = await client.post(
        "/api/v1/customers",
        json={"name": c_name, "email": f"{c_name.lower().replace(' ', '')}@test.com"},
        headers=headers,
    )
    customer_id = c_res.json()["id"]

    b_res = await client.post(
        "/api/v1/buildings",
        json={"customer_id": customer_id, "name": b_name, "building_type": "RESIDENTIAL", "number_of_floors": 1},
        headers=headers,
    )
    building_id = b_res.json()["id"]
    return customer_id, building_id


@pytest.mark.asyncio
async def test_labour_calculation_api_flow(client, db_session):
    headers = await _register_and_login(client, "Labour Calc User", "labour_user@example.com")

    c_id, b_id = await _create_customer_and_building(client, headers, "Labour Customer", "Labour Building")

    # Add 2 rooms: Room 1 (20x10x10 -> 600 sq.ft wall + 200 sq.ft ceiling = 800 total), Room 2 (10x10x10 -> 400 sq.ft wall + 100 sq.ft ceiling = 500 total)
    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "Room 1", "length": 20.0, "width": 10.0, "height": 10.0, "ceiling_included": True},
        headers=headers,
    )
    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "Room 2", "length": 10.0, "width": 10.0, "height": 10.0, "ceiling_included": True},
        headers=headers,
    )

    # Seed role & work type
    role = LabourRole(name="Painter")
    work_type = LabourWorkType(name="Interior Painting")
    db_session.add_all([role, work_type])
    await db_session.commit()

    # Seed rates for different units
    rate_sqft = LabourRate(labour_role_id=role.id, work_type_id=work_type.id, rate=decimal.Decimal("8.00"), unit="PER_SQFT")
    rate_coat = LabourRate(labour_role_id=role.id, work_type_id=work_type.id, rate=decimal.Decimal("5.00"), unit="PER_SQFT_PER_COAT")
    rate_room = LabourRate(labour_role_id=role.id, work_type_id=work_type.id, rate=decimal.Decimal("500.00"), unit="PER_ROOM")
    rate_day = LabourRate(labour_role_id=role.id, work_type_id=work_type.id, rate=decimal.Decimal("900.00"), unit="PER_DAY")
    rate_fixed = LabourRate(labour_role_id=role.id, work_type_id=work_type.id, rate=decimal.Decimal("2500.00"), unit="FIXED")
    db_session.add_all([rate_sqft, rate_coat, rate_room, rate_day, rate_fixed])
    await db_session.commit()

    sqft_id_str = str(rate_sqft.id)
    coat_id_str = str(rate_coat.id)
    room_id_str = str(rate_room.id)
    day_id_str = str(rate_day.id)
    fixed_id_str = str(rate_fixed.id)

    # Create draft estimate
    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c_id, "building_id": b_id, "title": "Labour Calc Test Estimate"},
        headers=headers,
    )
    est_id = est_res.json()["id"]

    # 1. PER_SQFT (TOTAL_PAINTABLE_AREA = 800 + 500 = 1300 sq.ft -> qty = 1300, cost = 1300 * 8 = 10400.00)
    res_sqft = await client.post(
        f"/api/v1/estimates/{est_id}/labour-calculation",
        json={"labour_rate_id": sqft_id_str, "area_scope": "TOTAL_PAINTABLE_AREA"},
        headers=headers,
    )
    assert res_sqft.status_code == 200
    assert res_sqft.json()["labour_quantity"] == 1300.0
    assert res_sqft.json()["labour_cost"] == "10400.00"

    # 2. PER_SQFT_PER_COAT (1300 sq.ft * 2 coats = 2600 qty -> cost = 2600 * 5 = 13000.00)
    res_coat = await client.post(
        f"/api/v1/estimates/{est_id}/labour-calculation",
        json={"labour_rate_id": coat_id_str, "coats": 2},
        headers=headers,
    )
    assert res_coat.status_code == 200
    assert res_coat.json()["labour_quantity"] == 2600.0
    assert res_coat.json()["labour_cost"] == "13000.00"

    # 3. PER_ROOM (2 rooms -> cost = 2 * 500 = 1000.00)
    res_room = await client.post(
        f"/api/v1/estimates/{est_id}/labour-calculation",
        json={"labour_rate_id": room_id_str},
        headers=headers,
    )
    assert res_room.status_code == 200
    assert res_room.json()["room_count"] == 2
    assert res_room.json()["labour_cost"] == "1000.00"

    # 4. PER_DAY (4 days -> cost = 4 * 900 = 3600.00)
    res_day = await client.post(
        f"/api/v1/estimates/{est_id}/labour-calculation",
        json={"labour_rate_id": day_id_str, "labour_days": 4.0},
        headers=headers,
    )
    assert res_day.status_code == 200
    assert res_day.json()["labour_days"] == 4.0
    assert res_day.json()["labour_cost"] == "3600.00"

    # 5. FIXED (cost = 2500.00)
    res_fixed = await client.post(
        f"/api/v1/estimates/{est_id}/labour-calculation",
        json={"labour_rate_id": fixed_id_str},
        headers=headers,
    )
    assert res_fixed.status_code == 200
    assert res_fixed.json()["labour_quantity"] == 1.0
    assert res_fixed.json()["labour_cost"] == "2500.00"


@pytest.mark.asyncio
async def test_security_labour_catalog_trust(client, db_session):
    """Section 18 Security Test: client cannot override catalog rate or unit."""
    headers = await _register_and_login(client, "Labour Trust User", "labour_trust@example.com")
    c_id, b_id = await _create_customer_and_building(client, headers, "Cust Labour Trust", "Build Labour Trust")

    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "Room 1", "length": 10.0, "width": 10.0, "height": 10.0},
        headers=headers,
    )

    role = LabourRole(name="Supervisor")
    work_type = LabourWorkType(name="Supervision")
    db_session.add_all([role, work_type])
    await db_session.commit()

    rate = LabourRate(
        labour_role_id=role.id,
        work_type_id=work_type.id,
        rate=decimal.Decimal("1500.00"),
        unit="PER_DAY",
    )
    db_session.add(rate)
    await db_session.commit()
    rate_id_str = str(rate.id)

    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c_id, "building_id": b_id, "title": "Labour Trust Estimate"},
        headers=headers,
    )
    est_id = est_res.json()["id"]

    # Attempt payload spoofing rate = 0.01 and unit = "FIXED"
    res = await client.post(
        f"/api/v1/estimates/{est_id}/labour-calculation",
        json={
            "labour_rate_id": rate_id_str,
            "rate": "0.01",
            "unit": "FIXED",
            "labour_days": 2.0,
        },
        headers=headers,
    )
    assert res.status_code == 200
    data = res.json()
    # Must use official DB catalog values (rate = 1500.00, unit = PER_DAY -> cost = 2 * 1500 = 3000.00)
    assert data["rate"] == "1500.00"
    assert data["unit"] == "PER_DAY"
    assert data["labour_cost"] == "3000.00"


@pytest.mark.asyncio
async def test_labour_calculation_edge_cases_and_isolation(client, db_session):
    headers1 = await _register_and_login(client, "Lab User A", "lab_user_a@example.com")
    headers2 = await _register_and_login(client, "Lab User B", "lab_user_b@example.com")

    c1_id, b1_id = await _create_customer_and_building(client, headers1, "Lab Cust A", "Lab Build A")
    c2_id, b2_id = await _create_customer_and_building(client, headers2, "Lab Cust B", "Lab Build B")

    await client.post(
        f"/api/v1/buildings/{b1_id}/rooms",
        json={"name": "Room A", "length": 10.0, "width": 10.0, "height": 10.0},
        headers=headers1,
    )

    role = LabourRole(name="Worker")
    work_type = LabourWorkType(name="General")
    db_session.add_all([role, work_type])
    await db_session.commit()

    rate_active = LabourRate(
        labour_role_id=role.id,
        work_type_id=work_type.id,
        rate=decimal.Decimal("10.00"),
        unit="PER_SQFT",
    )
    rate_inactive = LabourRate(
        labour_role_id=role.id,
        work_type_id=work_type.id,
        rate=decimal.Decimal("10.00"),
        unit="PER_SQFT",
        is_active=False,
    )
    db_session.add_all([rate_active, rate_inactive])
    await db_session.commit()

    active_id_str = str(rate_active.id)
    inactive_id_str = str(rate_inactive.id)

    # Estimate 1 (User A)
    est1_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c1_id, "building_id": b1_id, "title": "Est Lab A"},
        headers=headers1,
    )
    est1_id = est1_res.json()["id"]

    # Estimate 2 (User B, building has NO rooms)
    est2_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c2_id, "building_id": b2_id, "title": "Est Lab B"},
        headers=headers2,
    )
    est2_id = est2_res.json()["id"]

    # Cross-tenant attempt: User B tries to calculate User A's estimate -> 404
    assert (
        await client.post(
            f"/api/v1/estimates/{est1_id}/labour-calculation",
            json={"labour_rate_id": active_id_str},
            headers=headers2,
        )
    ).status_code == 404

    # Inactive rate calculation -> 404
    assert (
        await client.post(
            f"/api/v1/estimates/{est1_id}/labour-calculation",
            json={"labour_rate_id": inactive_id_str},
            headers=headers1,
        )
    ).status_code == 404

    # Non-existent rate -> 404
    assert (
        await client.post(
            f"/api/v1/estimates/{est1_id}/labour-calculation",
            json={"labour_rate_id": str(uuid4())},
            headers=headers1,
        )
    ).status_code == 404

    # Estimate without rooms for PER_SQFT -> 400
    assert (
        await client.post(
            f"/api/v1/estimates/{est2_id}/labour-calculation",
            json={"labour_rate_id": active_id_str},
            headers=headers2,
        )
    ).status_code == 400

    # Finalized estimate check
    await client.put(
        f"/api/v1/estimates/{est1_id}",
        json={"status": "FINALIZED"},
        headers=headers1,
    )
    assert (
        await client.post(
            f"/api/v1/estimates/{est1_id}/labour-calculation",
            json={"labour_rate_id": active_id_str},
            headers=headers1,
        )
    ).status_code == 400
