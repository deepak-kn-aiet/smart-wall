import asyncio
import decimal
import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal, engine
from app.models.material import Material
from app.models.paint_brand import PaintBrand
from app.models.paint_pack import PaintPack
from app.models.paint_product import PaintProduct

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


SAMPLE_BRANDS = [
    {"name": "Asian Paints", "description": "Leading Indian paint manufacturer"},
    {"name": "Berger Paints", "description": "High-durability decorative paint solutions"},
    {"name": "Dulux", "description": "Global premium architectural coatings"},
]

SAMPLE_PRODUCTS = [
    {
        "brand_name": "Asian Paints",
        "name": "Royale Luxury Emulsion",
        "paint_type": "INTERIOR_EMULSION",
        "finish": "MATTE",
        "description": "Ultra-durable luxury interior emulsion paint",
        "coverage_sqft_per_litre": 100.0,
        "recommended_coats": 2,
        "price_per_litre": decimal.Decimal("750.00"),
        "packs": [
            {"pack_size_litres": 1.0, "price": decimal.Decimal("750.00")},
            {"pack_size_litres": 4.0, "price": decimal.Decimal("2700.00")},
            {"pack_size_litres": 10.0, "price": decimal.Decimal("6200.00")},
            {"pack_size_litres": 20.0, "price": decimal.Decimal("11800.00")},
        ],
    },
    {
        "brand_name": "Asian Paints",
        "name": "Apex Ultima",
        "paint_type": "EXTERIOR_EMULSION",
        "finish": "SATIN",
        "description": "Advanced weather-proof exterior emulsion",
        "coverage_sqft_per_litre": 90.0,
        "recommended_coats": 2,
        "price_per_litre": decimal.Decimal("650.00"),
        "packs": [
            {"pack_size_litres": 1.0, "price": decimal.Decimal("650.00")},
            {"pack_size_litres": 4.0, "price": decimal.Decimal("2400.00")},
            {"pack_size_litres": 10.0, "price": decimal.Decimal("5600.00")},
            {"pack_size_litres": 20.0, "price": decimal.Decimal("10500.00")},
        ],
    },
    {
        "brand_name": "Berger Paints",
        "name": "Silk Glamor",
        "paint_type": "INTERIOR_EMULSION",
        "finish": "SILK",
        "description": "Rich finish interior paint with metallic sheen",
        "coverage_sqft_per_litre": 110.0,
        "recommended_coats": 2,
        "price_per_litre": decimal.Decimal("720.00"),
        "packs": [
            {"pack_size_litres": 1.0, "price": decimal.Decimal("720.00")},
            {"pack_size_litres": 4.0, "price": decimal.Decimal("2600.00")},
            {"pack_size_litres": 10.0, "price": decimal.Decimal("6000.00")},
            {"pack_size_litres": 20.0, "price": decimal.Decimal("11400.00")},
        ],
    },
]

SAMPLE_MATERIALS = [
    {
        "name": "Acrylic Wall Putty",
        "category": "PUTTY",
        "unit": "kg",
        "consumption_rate": 0.04,
        "consumption_unit": "kg_per_sqft",
        "price": decimal.Decimal("35.00"),
        "description": "Water-resistant wall levelling putty",
    },
    {
        "name": "Interior Wall Primer",
        "category": "PRIMER",
        "unit": "litre",
        "consumption_rate": 100.0,
        "consumption_unit": "sqft_per_litre",
        "price": decimal.Decimal("180.00"),
        "description": "Undercoat primer for interior walls",
    },
    {
        "name": "Sandpaper 180 Grit",
        "category": "SURFACE_PREPARATION",
        "unit": "sheet",
        "price": decimal.Decimal("15.00"),
        "description": "Fine abrasive paper for wall sanding",
    },
    {
        "name": "Painter Roller 9 Inch",
        "category": "PAINTING_TOOL",
        "unit": "piece",
        "price": decimal.Decimal("250.00"),
        "description": "High-density foam paint roller",
    },
    {
        "name": "Masking Tape 1 Inch",
        "category": "PROTECTION",
        "unit": "roll",
        "price": decimal.Decimal("60.00"),
        "description": "Clean removal painter masking tape",
    },
]


async def seed_catalog_data(db: AsyncSession) -> None:
    """Idempotently seed catalog brands, products, packs, and materials."""
    brand_map = {}
    for b_data in SAMPLE_BRANDS:
        stmt = select(PaintBrand).where(PaintBrand.name == b_data["name"])
        res = await db.execute(stmt)
        brand = res.scalar_one_or_none()
        if not brand:
            brand = PaintBrand(name=b_data["name"], description=b_data["description"])
            db.add(brand)
            await db.flush()
            logger.info("Seeded brand: %s", brand.name)
        brand_map[brand.name] = brand

    for p_data in SAMPLE_PRODUCTS:
        brand = brand_map[p_data["brand_name"]]
        stmt = select(PaintProduct).where(
            PaintProduct.brand_id == brand.id,
            PaintProduct.name == p_data["name"],
        )
        res = await db.execute(stmt)
        product = res.scalar_one_or_none()
        if not product:
            product = PaintProduct(
                brand_id=brand.id,
                name=p_data["name"],
                paint_type=p_data["paint_type"],
                finish=p_data["finish"],
                description=p_data["description"],
                coverage_sqft_per_litre=p_data["coverage_sqft_per_litre"],
                recommended_coats=p_data["recommended_coats"],
                price_per_litre=p_data["price_per_litre"],
            )
            db.add(product)
            await db.flush()
            logger.info("Seeded product: %s", product.name)

            for pack_data in p_data["packs"]:
                pack = PaintPack(
                    paint_product_id=product.id,
                    pack_size_litres=pack_data["pack_size_litres"],
                    price=pack_data["price"],
                )
                db.add(pack)
            logger.info("Seeded packs for product: %s", product.name)

    for m_data in SAMPLE_MATERIALS:
        stmt = select(Material).where(Material.name == m_data["name"])
        res = await db.execute(stmt)
        mat = res.scalar_one_or_none()
        if not mat:
            mat = Material(
                name=m_data["name"],
                category=m_data["category"],
                unit=m_data["unit"],
                consumption_rate=m_data.get("consumption_rate"),
                consumption_unit=m_data.get("consumption_unit"),
                price=m_data["price"],
                description=m_data.get("description"),
            )
            db.add(mat)
            logger.info("Seeded material: %s", mat.name)

    await db.commit()
    logger.info("Catalog seed complete!")


async def main():
    async with AsyncSessionLocal() as db:
        await seed_catalog_data(db)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
