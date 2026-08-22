import decimal
from uuid import uuid4
import pytest

from app.models.labour_rate import LabourRate
from app.models.labour_role import LabourRole
from app.models.labour_work_type import LabourWorkType
from app.models.material import Material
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
async def test_full_estimate_calculation_api_flow(client, db_session):
    headers = await _register_and_login(client, "Full Calc User", "full_calc_user@example.com")

    c_id, b_id = await _create_customer_and_building(client, headers, "Full Customer", "Full Building")

    # Add room: 20x10x10 -> Net Wall Area = 600 sq.ft
    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "Main Room", "length": 20.0, "width": 10.0, "height": 10.0},
        headers=headers,
    )

    # Seed Paint
    brand = PaintBrand(name="Full Brand")
    db_session.add(brand)
    await db_session.commit()

    product = PaintProduct(
        brand_id=brand.id,
        name="Full Emulsion",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal("650.00"),
    )
    db_session.add(product)

    # Seed Material
    material = Material(
        name="Full Putty",
        category="PREP",
        unit="KG",
        consumption_rate=0.08,
        consumption_unit="KG_PER_SQFT",
        price=decimal.Decimal("45.00"),
    )
    db_session.add(material)

    # Seed Labour
    role = LabourRole(name="Master Painter")
    work_type = LabourWorkType(name="Wall Painting")
    db_session.add_all([role, work_type])
    await db_session.commit()

    rate = LabourRate(
        labour_role_id=role.id,
        work_type_id=work_type.id,
        rate=decimal.Decimal("8.00"),
        unit="PER_SQFT",
    )
    db_session.add(rate)
    await db_session.commit()

    prod_id_str = str(product.id)
    mat_id_str = str(material.id)
    rate_id_str = str(rate.id)

    # Create draft estimate
    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c_id, "building_id": b_id, "title": "Full Calculation Test Estimate"},
        headers=headers,
    )
    est_id = est_res.json()["id"]

    # Calculate full estimate (wall area = 600 sq.ft)
    # Paint: 600*2/100 = 12 L + 10% wastage (1.2 L) = 13.2 L * 650 = 8,580.00
    # Material: 600 * 0.08 = 48 kg * 45 = 2,160.00
    # Labour: 600 * 8 = 4,800.00
    # Subtotal = 8580 + 2160 + 4800 = 15,540.00
    # Discount (5%) = 777.00 -> Taxable = 14,763.00
    # Tax (18%) = 2,657.34 -> Final = 17,420.34
    calc_payload = {
        "paint": [{"paint_product_id": prod_id_str, "coats": 2, "wastage_percentage": 10.0}],
        "materials": [{"material_id": mat_id_str, "area_scope": "WALLS"}],
        "labour": [{"labour_rate_id": rate_id_str, "area_scope": "WALLS"}],
        "discount_percentage": 5.0,
        "tax_percentage": 18.0,
    }

    res = await client.post(
        f"/api/v1/estimates/{est_id}/calculate",
        json=calc_payload,
        headers=headers,
    )
    assert res.status_code == 200
    data = res.json()

    assert data["paint_subtotal"] == "8580.00"
    assert data["material_subtotal"] == "2160.00"
    assert data["labour_subtotal"] == "4800.00"
    assert data["subtotal"] == "15540.00"
    assert data["discount_amount"] == "777.00"
    assert data["taxable_amount"] == "14763.00"
    assert data["tax_amount"] == "2657.34"
    assert data["final_total"] == "17420.34"
    assert len(data["items"]) == 3

    # GET /calculation endpoint
    get_res = await client.get(f"/api/v1/estimates/{est_id}/calculation", headers=headers)
    assert get_res.status_code == 200
    assert get_res.json()["final_total"] == "17420.34"


@pytest.mark.asyncio
async def test_historical_price_preservation(client, db_session):
    """Section 34 Test: Catalog price changes must NOT alter saved historical calculation snapshot."""
    headers = await _register_and_login(client, "Hist Price User", "hist_user@example.com")
    c_id, b_id = await _create_customer_and_building(client, headers, "Cust Hist", "Build Hist")

    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "Room 1", "length": 10.0, "width": 10.0, "height": 10.0},
        headers=headers,
    )

    brand = PaintBrand(name="Hist Brand")
    db_session.add(brand)
    await db_session.commit()

    product = PaintProduct(
        brand_id=brand.id,
        name="Hist Paint",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal("650.00"),
    )
    db_session.add(product)
    await db_session.commit()
    prod_id_str = str(product.id)

    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c_id, "building_id": b_id, "title": "Historical Estimate"},
        headers=headers,
    )
    est_id = est_res.json()["id"]

    # Calculate & persist snapshot at ₹650 price
    await client.post(
        f"/api/v1/estimates/{est_id}/calculate",
        json={
            "paint": [{"paint_product_id": prod_id_str, "coats": 2, "wastage_percentage": 0.0}],
            "discount_percentage": 0.0,
            "tax_percentage": 0.0,
        },
        headers=headers,
    )

    # Change catalog price in DB to ₹700
    product.price_per_litre = decimal.Decimal("700.00")
    await db_session.commit()

    # Retrieve saved calculation: must STILL reflect original snapshot price (₹650)
    get_res = await client.get(f"/api/v1/estimates/{est_id}/calculation", headers=headers)
    assert get_res.status_code == 200
    data = get_res.json()
    # Area = 400 sq.ft -> 400 * 2 / 100 = 8 L * 650 = 5,200.00
    assert data["final_total"] == "5200.00"
    assert data["items"][0]["unit_price"] == "650.00"


@pytest.mark.asyncio
async def test_finalization_and_immutability(client, db_session):
    headers = await _register_and_login(client, "Finalize User", "fin_user@example.com")
    c_id, b_id = await _create_customer_and_building(client, headers, "Cust Fin", "Build Fin")

    await client.post(
        f"/api/v1/buildings/{b_id}/rooms",
        json={"name": "Room 1", "length": 10.0, "width": 10.0, "height": 10.0},
        headers=headers,
    )

    brand = PaintBrand(name="Fin Brand")
    db_session.add(brand)
    await db_session.commit()

    product = PaintProduct(
        brand_id=brand.id,
        name="Fin Paint",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal("500.00"),
    )
    db_session.add(product)
    await db_session.commit()
    prod_id_str = str(product.id)

    # 1. Attempt finalization without prior calculation -> 400
    est_uncalc_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c_id, "building_id": b_id, "title": "Uncalculated Est"},
        headers=headers,
    )
    uncalc_id = est_uncalc_res.json()["id"]

    fin_uncalc_res = await client.post(f"/api/v1/estimates/{uncalc_id}/finalize", headers=headers)
    assert fin_uncalc_res.status_code == 400

    # 2. Calculate and then finalize
    await client.post(
        f"/api/v1/estimates/{uncalc_id}/calculate",
        json={"paint": [{"paint_product_id": prod_id_str, "coats": 2}]},
        headers=headers,
    )

    fin_res = await client.post(f"/api/v1/estimates/{uncalc_id}/finalize", headers=headers)
    assert fin_res.status_code == 200
    assert fin_res.json()["status"] == "FINALIZED"

    # 3. Finalized estimate immutability checks
    # Recalculation rejected -> 400
    recalc_res = await client.post(
        f"/api/v1/estimates/{uncalc_id}/calculate",
        json={"paint": [{"paint_product_id": prod_id_str, "coats": 2}]},
        headers=headers,
    )
    assert recalc_res.status_code == 400

    # Update metadata rejected -> 400
    update_res = await client.put(
        f"/api/v1/estimates/{uncalc_id}",
        json={"title": "Changed Title"},
        headers=headers,
    )
    assert update_res.status_code == 400

    # Delete rejected -> 400
    del_res = await client.delete(f"/api/v1/estimates/{uncalc_id}", headers=headers)
    assert del_res.status_code == 400


@pytest.mark.asyncio
async def test_full_estimate_cross_tenant_isolation(client, db_session):
    headers1 = await _register_and_login(client, "Owner A", "owner_a@example.com")
    headers2 = await _register_and_login(client, "Owner B", "owner_b@example.com")

    c1_id, b1_id = await _create_customer_and_building(client, headers1, "Cust A", "Build A")

    est_res = await client.post(
        "/api/v1/estimates",
        json={"customer_id": c1_id, "building_id": b1_id, "title": "Est Owner A"},
        headers=headers1,
    )
    est_id = est_res.json()["id"]

    # User B attempts calculate -> 404
    assert (
        await client.post(
            f"/api/v1/estimates/{est_id}/calculate",
            json={"discount_percentage": 0.0},
            headers=headers2,
        )
    ).status_code == 404

    # User B attempts get calculation -> 404
    assert (
        await client.get(
            f"/api/v1/estimates/{est_id}/calculation",
            headers=headers2,
        )
    ).status_code == 404

    # User B attempts finalize -> 404
    assert (
        await client.post(
            f"/api/v1/estimates/{est_id}/finalize",
            headers=headers2,
        )
    ).status_code == 404
