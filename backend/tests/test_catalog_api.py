import decimal
import pytest
from app.models.material import Material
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


@pytest.mark.asyncio
async def test_catalog_unauthenticated_access(client):
    assert (await client.get("/api/v1/paint-brands")).status_code == 401
    assert (await client.get("/api/v1/paints")).status_code == 401
    assert (await client.get("/api/v1/materials")).status_code == 401


@pytest.mark.asyncio
async def test_paint_brands_api(client, db_session):
    headers = await _register_and_login(client, "Catalog User", "cat1@example.com")

    # Add brands
    b1 = PaintBrand(name="Brand Active", description="Active brand")
    b2 = PaintBrand(name="Brand Inactive", is_active=False)
    db_session.add_all([b1, b2])
    await db_session.commit()

    # List active (default)
    res = await client.get("/api/v1/paint-brands", headers=headers)
    assert res.status_code == 200
    data = res.json()
    names = [b["name"] for b in data["items"]]
    assert "Brand Active" in names
    assert "Brand Inactive" not in names

    # Get by ID
    res_get = await client.get(f"/api/v1/paint-brands/{b1.id}", headers=headers)
    assert res_get.status_code == 200
    assert res_get.json()["name"] == "Brand Active"

    # Get invalid ID -> 404
    from uuid import uuid4
    assert (await client.get(f"/api/v1/paint-brands/{uuid4()}", headers=headers)).status_code == 404


@pytest.mark.asyncio
async def test_paint_products_and_packs_api(client, db_session):
    headers = await _register_and_login(client, "Catalog User 2", "cat2@example.com")

    brand = PaintBrand(name="Brand X")
    db_session.add(brand)
    await db_session.commit()

    p1 = PaintProduct(
        brand_id=brand.id,
        name="Interior Matte Luxury",
        paint_type="INTERIOR_EMULSION",
        finish="MATTE",
        coverage_sqft_per_litre=100.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal("500.00"),
    )
    db_session.add(p1)
    await db_session.commit()

    pack1 = PaintPack(
        paint_product_id=p1.id,
        pack_size_litres=1.0,
        price=decimal.Decimal("500.00"),
    )
    db_session.add(pack1)
    await db_session.commit()

    # List paints
    res_list = await client.get("/api/v1/paints", headers=headers)
    assert res_list.status_code == 200
    assert len(res_list.json()["items"]) >= 1

    # Filter by paint_type and finish
    res_filter = await client.get(
        "/api/v1/paints?paint_type=INTERIOR_EMULSION&finish=MATTE", headers=headers
    )
    assert res_filter.status_code == 200
    items = res_filter.json()["items"]
    assert any(p["name"] == "Interior Matte Luxury" for p in items)

    # Filter by price range
    res_price = await client.get(
        "/api/v1/paints?min_price=400.00&max_price=600.00", headers=headers
    )
    assert res_price.status_code == 200
    assert len(res_price.json()["items"]) >= 1

    # Get single paint with packs
    res_get = await client.get(f"/api/v1/paints/{p1.id}", headers=headers)
    assert res_get.status_code == 200
    data = res_get.json()
    assert data["name"] == "Interior Matte Luxury"
    assert len(data["packs"]) == 1
    assert data["packs"][0]["pack_size_litres"] == 1.0

    # Get packs endpoint
    res_packs = await client.get(f"/api/v1/paints/{p1.id}/packs", headers=headers)
    assert res_packs.status_code == 200
    assert len(res_packs.json()) == 1


@pytest.mark.asyncio
async def test_materials_api(client, db_session):
    headers = await _register_and_login(client, "Catalog User 3", "cat3@example.com")

    m1 = Material(
        name="Putty Extra",
        category="PUTTY",
        unit="kg",
        price=decimal.Decimal("30.00"),
    )
    db_session.add(m1)
    await db_session.commit()

    # List materials
    res_list = await client.get("/api/v1/materials", headers=headers)
    assert res_list.status_code == 200
    assert len(res_list.json()["items"]) >= 1

    # Filter by category
    res_cat = await client.get("/api/v1/materials?category=PUTTY", headers=headers)
    assert res_cat.status_code == 200
    assert any(m["name"] == "Putty Extra" for m in res_cat.json()["items"])

    # Search
    res_search = await client.get("/api/v1/materials?search=Extra", headers=headers)
    assert res_search.status_code == 200
    assert len(res_search.json()["items"]) >= 1


@pytest.mark.asyncio
async def test_security_unrestricted_writes_prohibited(client):
    """Section 28 explicit security audit: confirm normal users CANNOT perform unrestricted catalog writes."""
    headers = await _register_and_login(client, "Normal User", "normal_user@example.com")

    # Attempt POST to paint-brands -> 404 or 405 Method Not Allowed
    res_post_brand = await client.post(
        "/api/v1/paint-brands", json={"name": "Hacked Brand"}, headers=headers
    )
    assert res_post_brand.status_code in (404, 405)

    # Attempt POST to paints -> 404 or 405
    res_post_paint = await client.post(
        "/api/v1/paints", json={"name": "Hacked Paint"}, headers=headers
    )
    assert res_post_paint.status_code in (404, 405)

    # Attempt POST to materials -> 404 or 405
    res_post_mat = await client.post(
        "/api/v1/materials", json={"name": "Hacked Material"}, headers=headers
    )
    assert res_post_mat.status_code in (404, 405)
