import decimal
from uuid import uuid4
import pytest

from app.models.paint_brand import PaintBrand
from app.models.paint_pack import PaintPack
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
async def test_paint_calculation_api_flow(client, db_session):
    headers = await _register_and_login(client, "Paint Calc User", "calc_user@example.com")

    # Create customer & building
    c_id, b_id = await _create_customer_and_building(client, headers, "Calc Customer", "Calc Building")

    # Add room: 20x10x10, no doors/windows -> Net Wall Area = 2*(20+10)*10 = 600 sq.ft, Ceiling = 200 sq.ft
    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "Master Room", "length": 20.0, "width": 10.0, "height": 10.0, "ceiling_included": True},
        headers=headers,
    )

    # Seed brand & product: coverage = 100 sqft/L, price = 650.00/L
    brand = PaintBrand(name="Calc Brand")
    db_session.add(brand)
    await db_session.commit()

    product = PaintProduct(
        brand_id=brand.id,
        name="Calc Emulsion",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal("650.00"),
    )
    db_session.add(product)
    await db_session.commit()
    product_id_str = str(product.id)

    pack = PaintPack(paint_product_id=product.id, pack_size_litres=10.0, price=decimal.Decimal("6000.00"))
    db_session.add(pack)
    await db_session.commit()

    # Create draft estimate
    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c_id, "building_id": b_id, "title": "Paint Calc Test Estimate"},
        headers=headers,
    )
    est_id = est_res.json()["id"]

    # Calculate without ceiling (wall area = 600 sq.ft, coats = 2, coverage = 100, wastage = 10%)
    # Base qty = 600 * 2 / 100 = 12 L, Wastage = 1.2 L, Required = 13.2 L, Cost = 13.2 * 650 = 8580.00
    calc_res = await client.post(
        f"/api/v1/estimates/{est_id}/paint-calculation",
        json={
            "paint_product_id": product_id_str,
            "coats": 2,
            "wastage_percentage": 10.0,
            "include_ceilings": False,
        },
        headers=headers,
    )
    assert calc_res.status_code == 200
    data = calc_res.json()
    assert data["paintable_area_sqft"] == 600.0
    assert data["base_quantity_litres"] == 12.0
    assert data["wastage_quantity_litres"] == 1.2
    assert data["required_quantity_litres"] == 13.2
    assert data["paint_cost"] == "8580.00"
    assert len(data["available_packs"]) == 1

    # Calculate with ceiling (area = 600 + 200 = 800 sq.ft)
    # Base qty = 800 * 2 / 100 = 16 L, Wastage = 1.6 L, Required = 17.6 L, Cost = 17.6 * 650 = 11440.00
    calc_ceil = await client.post(
        f"/api/v1/estimates/{est_id}/paint-calculation",
        json={
            "paint_product_id": product_id_str,
            "coats": 2,
            "wastage_percentage": 10.0,
            "include_ceilings": True,
        },
        headers=headers,
    )
    assert calc_ceil.status_code == 200
    assert calc_ceil.json()["paintable_area_sqft"] == 800.0
    assert calc_ceil.json()["paint_cost"] == "11440.00"


@pytest.mark.asyncio
async def test_security_catalog_trust(client, db_session):
    """Section 32 Security Test: client cannot override catalog coverage or price."""
    headers = await _register_and_login(client, "Trust User", "trust_user@example.com")
    c_id, b_id = await _create_customer_and_building(client, headers, "Cust Trust", "Build Trust")

    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "Room 1", "length": 10.0, "width": 10.0, "height": 10.0},
        headers=headers,
    )

    brand = PaintBrand(name="Trust Brand")
    db_session.add(brand)
    await db_session.commit()

    product = PaintProduct(
        brand_id=brand.id,
        name="Real Product",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal("500.00"),
    )
    db_session.add(product)
    await db_session.commit()
    product_id_str = str(product.id)

    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c_id, "building_id": b_id, "title": "Trust Estimate"},
        headers=headers,
    )
    est_id = est_res.json()["id"]

    # Submit payload attempting to spoof coverage = 10000 and price = 1.00
    res = await client.post(
        f"/api/v1/estimates/{est_id}/paint-calculation",
        json={
            "paint_product_id": product_id_str,
            "coverage_sqft_per_litre": 100000.0,
            "price_per_litre": "0.01",
            "coats": 2,
            "wastage_percentage": 0.0,
        },
        headers=headers,
    )
    assert res.status_code == 200
    data = res.json()
    # Must use official DB catalog values (coverage = 100, price = 500.00)
    assert data["coverage_sqft_per_litre"] == 100.0
    assert data["price_per_litre"] == "500.00"


@pytest.mark.asyncio
async def test_paint_calculation_edge_cases_and_isolation(client, db_session):
    headers1 = await _register_and_login(client, "User A", "user_a_calc@example.com")
    headers2 = await _register_and_login(client, "User B", "user_b_calc@example.com")

    c1_id, b1_id = await _create_customer_and_building(client, headers1, "Cust A", "Build A")
    c2_id, b2_id = await _create_customer_and_building(client, headers2, "Cust B", "Build B")

    # Add room to building 1
    await client.post(
        f"/api/v1/buildings/{b1_id}/rooms",
        json={"name": "Room A", "length": 10.0, "width": 10.0, "height": 10.0},
        headers=headers1,
    )

    brand = PaintBrand(name="Edge Brand")
    db_session.add(brand)
    await db_session.commit()

    prod_active = PaintProduct(
        brand_id=brand.id,
        name="Active Paint",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal("500.00"),
    )
    prod_inactive = PaintProduct(
        brand_id=brand.id,
        name="Inactive Paint",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal("500.00"),
        is_active=False,
    )
    db_session.add_all([prod_active, prod_inactive])
    await db_session.commit()

    active_id_str = str(prod_active.id)
    inactive_id_str = str(prod_inactive.id)

    # Estimate 1 (User A)
    est1_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c1_id, "building_id": b1_id, "title": "Est A"},
        headers=headers1,
    )
    est1_id = est1_res.json()["id"]

    # Estimate 2 (User B, building 2 has NO rooms)
    est2_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c2_id, "building_id": b2_id, "title": "Est B"},
        headers=headers2,
    )
    est2_id = est2_res.json()["id"]

    # Cross-tenant attempt: User B tries to calculate User A's estimate -> 404
    assert (
        await client.post(
            f"/api/v1/estimates/{est1_id}/paint-calculation",
            json={"paint_product_id": active_id_str, "coats": 2},
            headers=headers2,
        )
    ).status_code == 404

    # Inactive product calculation -> 404
    assert (
        await client.post(
            f"/api/v1/estimates/{est1_id}/paint-calculation",
            json={"paint_product_id": inactive_id_str, "coats": 2},
            headers=headers1,
        )
    ).status_code == 404

    # Non-existent product calculation -> 404
    assert (
        await client.post(
            f"/api/v1/estimates/{est1_id}/paint-calculation",
            json={"paint_product_id": str(uuid4()), "coats": 2},
            headers=headers1,
        )
    ).status_code == 404

    # Estimate without rooms -> 400
    assert (
        await client.post(
            f"/api/v1/estimates/{est2_id}/paint-calculation",
            json={"paint_product_id": active_id_str, "coats": 2},
            headers=headers2,
        )
    ).status_code == 400

    # Finalized estimate status check
    await client.put(
        f"/api/v1/estimates/{est1_id}",
        json={"status": "FINALIZED"},
        headers=headers1,
    )
    assert (
        await client.post(
            f"/api/v1/estimates/{est1_id}/paint-calculation",
            json={"paint_product_id": active_id_str, "coats": 2},
            headers=headers1,
        )
    ).status_code == 400
