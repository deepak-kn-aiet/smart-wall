from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.paint_brand import PaintBrand


class PaintBrandRepository:
    """Repository handling database operations for PaintBrand entity."""

    async def get_by_id(
        self, db: AsyncSession, brand_id: UUID, include_inactive: bool = False
    ) -> Optional[PaintBrand]:
        """Fetch paint brand by primary key UUID."""
        stmt = select(PaintBrand).where(PaintBrand.id == brand_id)
        if not include_inactive:
            stmt = stmt.where(PaintBrand.is_active.is_(True))
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list(
        self,
        db: AsyncSession,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> Tuple[List[PaintBrand], int]:
        """List paint brands with pagination."""
        base_query = select(PaintBrand)
        count_query = select(func.count(PaintBrand.id))

        if not include_inactive:
            base_query = base_query.where(PaintBrand.is_active.is_(True))
            count_query = count_query.where(PaintBrand.is_active.is_(True))

        total_res = await db.execute(count_query)
        total = total_res.scalar_one()

        offset = (page - 1) * limit
        stmt = base_query.order_by(PaintBrand.name.asc()).offset(offset).limit(limit)
        result = await db.execute(stmt)
        brands = list(result.scalars().all())

        return brands, total

    async def get_by_name(self, db: AsyncSession, name: str) -> Optional[PaintBrand]:
        """Fetch paint brand by unique name."""
        stmt = select(PaintBrand).where(
            func.lower(PaintBrand.name) == name.strip().lower()
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, brand: PaintBrand) -> PaintBrand:
        """Persist a new PaintBrand (for seed script or admin repository operations)."""
        db.add(brand)
        await db.commit()
        await db.refresh(brand)
        return brand


paint_brand_repository = PaintBrandRepository()
