from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.paint_pack import PaintPack


class PaintPackRepository:
    """Repository handling database operations for PaintPack entity."""

    async def get_by_id(
        self, db: AsyncSession, pack_id: UUID, include_inactive: bool = False
    ) -> Optional[PaintPack]:
        """Fetch paint pack by primary key UUID."""
        stmt = select(PaintPack).where(PaintPack.id == pack_id)
        if not include_inactive:
            stmt = stmt.where(PaintPack.is_active.is_(True))
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_product(
        self, db: AsyncSession, product_id: UUID, include_inactive: bool = False
    ) -> List[PaintPack]:
        """List all pack options available for a given paint product."""
        stmt = select(PaintPack).where(PaintPack.paint_product_id == product_id)
        if not include_inactive:
            stmt = stmt.where(PaintPack.is_active.is_(True))
        stmt = stmt.order_by(PaintPack.pack_size_litres.asc())
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def create(self, db: AsyncSession, pack: PaintPack) -> PaintPack:
        """Persist a new PaintPack instance."""
        db.add(pack)
        await db.commit()
        await db.refresh(pack)
        return pack


paint_pack_repository = PaintPackRepository()
