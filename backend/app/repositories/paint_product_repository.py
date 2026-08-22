import decimal
from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.paint_brand import PaintBrand
from app.models.paint_product import PaintProduct


class PaintProductRepository:
    """Repository handling database operations for PaintProduct entity with eager relationship loading."""

    async def get_by_id(
        self, db: AsyncSession, product_id: UUID, include_inactive: bool = False
    ) -> Optional[PaintProduct]:
        """Fetch paint product by primary key UUID along with brand and packs."""
        stmt = (
            select(PaintProduct)
            .options(
                selectinload(PaintProduct.brand),
                selectinload(PaintProduct.packs),
            )
            .where(PaintProduct.id == product_id)
        )

        if not include_inactive:
            stmt = stmt.where(PaintProduct.is_active.is_(True))

        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list(
        self,
        db: AsyncSession,
        brand_id: Optional[UUID] = None,
        paint_type: Optional[str] = None,
        finish: Optional[str] = None,
        search: Optional[str] = None,
        min_price: Optional[decimal.Decimal] = None,
        max_price: Optional[decimal.Decimal] = None,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> Tuple[List[PaintProduct], int]:
        """List paint products with eager loaded brand/packs and multi-criteria filtering."""
        base_query = (
            select(PaintProduct)
            .join(PaintBrand, PaintProduct.brand_id == PaintBrand.id)
            .options(
                selectinload(PaintProduct.brand),
                selectinload(PaintProduct.packs),
            )
        )
        count_query = select(func.count(PaintProduct.id)).join(
            PaintBrand, PaintProduct.brand_id == PaintBrand.id
        )

        if not include_inactive:
            base_query = base_query.where(
                PaintProduct.is_active.is_(True),
                PaintBrand.is_active.is_(True),
            )
            count_query = count_query.where(
                PaintProduct.is_active.is_(True),
                PaintBrand.is_active.is_(True),
            )

        if brand_id:
            base_query = base_query.where(PaintProduct.brand_id == brand_id)
            count_query = count_query.where(PaintProduct.brand_id == brand_id)

        if paint_type:
            base_query = base_query.where(
                func.upper(PaintProduct.paint_type) == paint_type.strip().upper()
            )
            count_query = count_query.where(
                func.upper(PaintProduct.paint_type) == paint_type.strip().upper()
            )

        if finish:
            base_query = base_query.where(
                func.upper(PaintProduct.finish) == finish.strip().upper()
            )
            count_query = count_query.where(
                func.upper(PaintProduct.finish) == finish.strip().upper()
            )

        if min_price is not None:
            base_query = base_query.where(PaintProduct.price_per_litre >= min_price)
            count_query = count_query.where(PaintProduct.price_per_litre >= min_price)

        if max_price is not None:
            base_query = base_query.where(PaintProduct.price_per_litre <= max_price)
            count_query = count_query.where(PaintProduct.price_per_litre <= max_price)

        if search:
            search_pattern = f"%{search.strip()}%"
            search_filter = or_(
                PaintProduct.name.ilike(search_pattern),
                PaintBrand.name.ilike(search_pattern),
                PaintProduct.paint_type.ilike(search_pattern),
            )
            base_query = base_query.where(search_filter)
            count_query = count_query.where(search_filter)

        total_res = await db.execute(count_query)
        total = total_res.scalar_one()

        offset = (page - 1) * limit
        stmt = base_query.order_by(PaintProduct.name.asc()).offset(offset).limit(limit)
        result = await db.execute(stmt)
        products = list(result.scalars().all())

        return products, total

    async def create(self, db: AsyncSession, product: PaintProduct) -> PaintProduct:
        """Persist a new PaintProduct instance."""
        db.add(product)
        await db.commit()
        await db.refresh(product)
        return product


paint_product_repository = PaintProductRepository()
