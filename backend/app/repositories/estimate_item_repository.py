from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.estimate_item import EstimateItem


class EstimateItemRepository:
    """Repository handling database operations for EstimateItem entity."""

    async def get_by_id(
        self, db: AsyncSession, item_id: UUID
    ) -> Optional[EstimateItem]:
        """Fetch estimate item by primary key UUID."""
        stmt = select(EstimateItem).where(EstimateItem.id == item_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_estimate(
        self, db: AsyncSession, estimate_id: UUID
    ) -> List[EstimateItem]:
        """List all estimate items belonging to a given estimate."""
        stmt = (
            select(EstimateItem)
            .where(EstimateItem.estimate_id == estimate_id)
            .order_by(EstimateItem.created_at.asc())
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())


estimate_item_repository = EstimateItemRepository()
