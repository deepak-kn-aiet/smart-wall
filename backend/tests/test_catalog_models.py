import decimal
import pytest
from app.models.material import Material
from app.models.paint_brand import PaintBrand
from app.models.paint_pack import PaintPack
from app.models.paint_product import PaintProduct


@pytest.mark.asyncio
async def test_paint_brand_model(db_session):
    brand = PaintBrand(name="Test Brand", description="Test brand description")
    db_session.add(brand)
    await db_session.commit()
    await db_session.refresh(brand)

    assert brand.id is not None
    assert brand.name == "Test Brand"
    assert brand.is_active is True


@pytest.mark.asyncio
async def test_paint_product_and_pack_models(db_session):
    brand = PaintBrand(name="Product Brand")
    db_session.add(brand)
    await db_session.commit()

    product = PaintProduct(
        brand_id=brand.id,
        name="Ultra Gloss Emulsion",
        paint_type="INTERIOR_EMULSION",
        finish="GLOSS",
        coverage_sqft_per_litre=120.0,
        recommended_coats=2,
        price_per_litre=decimal.Decimal("850.00"),
    )
    db_session.add(product)
    await db_session.commit()
    await db_session.refresh(product)

    assert product.id is not None
    assert product.price_per_litre == decimal.Decimal("850.00")

    pack = PaintPack(
        paint_product_id=product.id,
        pack_size_litres=4.0,
        price=decimal.Decimal("3200.00"),
    )
    db_session.add(pack)
    await db_session.commit()
    await db_session.refresh(pack)

    assert pack.id is not None
    assert pack.price == decimal.Decimal("3200.00")


@pytest.mark.asyncio
async def test_material_model(db_session):
    material = Material(
        name="Premium Wall Putty",
        category="PUTTY",
        unit="kg",
        consumption_rate=0.05,
        consumption_unit="kg_per_sqft",
        price=decimal.Decimal("40.00"),
    )
    db_session.add(material)
    await db_session.commit()
    await db_session.refresh(material)

    assert material.id is not None
    assert material.price == decimal.Decimal("40.00")
