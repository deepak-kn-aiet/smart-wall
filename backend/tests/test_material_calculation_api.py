import decimal
from uuid import uuid4
import pytest

from app.models.material import Material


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
async def test_material_calculation_api_flow(client, db_session):
    headers = await _register_and_login(client, "Material Calc User", "mat_user@example.com")

    # Create customer & building
    c_id, b_id = await _create_customer_and_building(client, headers, "Mat Customer", "Mat Building")

    # Add room: 20x10x10, no doors/windows -> Net Wall Area = 600 sq.ft, Ceiling = 200 sq.ft
    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "Living Room", "length": 20.0, "width": 10.0, "height": 10.0, "ceiling_included": True},
        headers=headers,
    )

    # Seed material: Wall Putty (rate = 0.08 KG_PER_SQFT, price = 45.00/kg)
    material = Material(
        name="Wall Putty",
        category="SURFACE_PREP",
        unit="KG",
        consumption_rate=0.08,
        consumption_unit="KG_PER_SQFT",
        price=decimal.Decimal("45.00"),
    )
    db_session.add(material)
    await db_session.commit()
    mat_id_str = str(material.id)

    # Create draft estimate
    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c_id, "building_id": b_id, "title": "Material Calc Test Estimate"},
        headers=headers,
    )
    est_id = est_res.json()["id"]

    # Calculate WALLS scope (wall area = 600 sq.ft -> qty = 600 * 0.08 = 48 kg, cost = 48 * 45 = 2160.00)
    calc_res = await client.post(
        f"/api/v1/estimates/{est_id}/material-calculation",
        json={
            "material_id": mat_id_str,
            "area_scope": "WALLS",
        },
        headers=headers,
    )
    assert calc_res.status_code == 200
    data = calc_res.json()
    assert data["area_sqft"] == 600.0
    assert data["area_scope"] == "WALLS"
    assert data["required_quantity"] == 48.0
    assert data["unit"] == "KG"
    assert data["price"] == "45.00"
    assert data["material_cost"] == "2160.00"

    # Calculate TOTAL_PAINTABLE_AREA scope (area = 600 + 200 = 800 sq.ft -> qty = 800 * 0.08 = 64 kg, cost = 64 * 45 = 2880.00)
    calc_total = await client.post(
        f"/api/v1/estimates/{est_id}/material-calculation",
        json={
            "material_id": mat_id_str,
            "area_scope": "TOTAL_PAINTABLE_AREA",
        },
        headers=headers,
    )
    assert calc_total.status_code == 200
    assert calc_total.json()["area_sqft"] == 800.0
    assert calc_total.json()["required_quantity"] == 64.0
    assert calc_total.json()["material_cost"] == "2880.00"


@pytest.mark.asyncio
async def test_security_material_catalog_trust(client, db_session):
    """Section 30 Security Test: client cannot override catalog consumption_rate or price."""
    headers = await _register_and_login(client, "Mat Trust User", "mat_trust_user@example.com")
    c_id, b_id = await _create_customer_and_building(client, headers, "Cust Mat Trust", "Build Mat Trust")

    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "Room 1", "length": 10.0, "width": 10.0, "height": 10.0},
        headers=headers,
    )

    material = Material(
        name="Primer",
        category="PRIMER",
        unit="LITRE",
        consumption_rate=0.05,
        consumption_unit="LITRE_PER_SQFT",
        price=decimal.Decimal("200.00"),
    )
    db_session.add(material)
    await db_session.commit()
    mat_id_str = str(material.id)

    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c_id, "building_id": b_id, "title": "Material Trust Estimate"},
        headers=headers,
    )
    est_id = est_res.json()["id"]

    # Attempt to spoof rate=999999 and price=0.01
    res = await client.post(
        f"/api/v1/estimates/{est_id}/material-calculation",
        json={
            "material_id": mat_id_str,
            "consumption_rate": 999999.0,
            "price": "0.01",
        },
        headers=headers,
    )
    assert res.status_code == 200
    data = res.json()
    # Must use official DB catalog values (rate = 0.05, price = 200.00)
    assert data["consumption_rate"] == 0.05
    assert data["price"] == "200.00"


@pytest.mark.asyncio
async def test_material_calculation_edge_cases_and_isolation(client, db_session):
    headers1 = await _register_and_login(client, "Mat User A", "mat_user_a@example.com")
    headers2 = await _register_and_login(client, "Mat User B", "mat_user_b@example.com")

    c1_id, b1_id = await _create_customer_and_building(client, headers1, "Mat Cust A", "Mat Build A")
    c2_id, b2_id = await _create_customer_and_building(client, headers2, "Mat Cust B", "Mat Build B")

    await client.post(
        f"/api/v1/buildings/{b1_id}/rooms",
        json={"name": "Room A", "length": 10.0, "width": 10.0, "height": 10.0},
        headers=headers1,
    )

    mat_active = Material(
        name="Active Material",
        category="PREP",
        unit="KG",
        consumption_rate=0.05,
        consumption_unit="KG_PER_SQFT",
        price=decimal.Decimal("100.00"),
    )
    mat_inactive = Material(
        name="Inactive Material",
        category="PREP",
        unit="KG",
        consumption_rate=0.05,
        consumption_unit="KG_PER_SQFT",
        price=decimal.Decimal("100.00"),
        is_active=False,
    )
    db_session.add_all([mat_active, mat_inactive])
    await db_session.commit()

    active_id_str = str(mat_active.id)
    inactive_id_str = str(mat_inactive.id)

    # Estimate 1 (User A)
    est1_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c1_id, "building_id": b1_id, "title": "Est Mat A"},
        headers=headers1,
    )
    est1_id = est1_res.json()["id"]

    # Estimate 2 (User B, building has NO rooms)
    est2_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c2_id, "building_id": b2_id, "title": "Est Mat B"},
        headers=headers2,
    )
    est2_id = est2_res.json()["id"]

    # Cross-tenant attempt: User B tries to calculate User A's estimate -> 404
    assert (
        await client.post(
            f"/api/v1/estimates/{est1_id}/material-calculation",
            json={"material_id": active_id_str},
            headers=headers2,
        )
    ).status_code == 404

    # Inactive material calculation -> 404
    assert (
        await client.post(
            f"/api/v1/estimates/{est1_id}/material-calculation",
            json={"material_id": inactive_id_str},
            headers=headers1,
        )
    ).status_code == 404

    # Non-existent material -> 404
    assert (
        await client.post(
            f"/api/v1/estimates/{est1_id}/material-calculation",
            json={"material_id": str(uuid4())},
            headers=headers1,
        )
    ).status_code == 404

    # Estimate without rooms -> 400
    assert (
        await client.post(
            f"/api/v1/estimates/{est2_id}/material-calculation",
            json={"material_id": active_id_str},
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
            f"/api/v1/estimates/{est1_id}/material-calculation",
            json={"material_id": active_id_str},
            headers=headers1,
        )
    ).status_code == 400
