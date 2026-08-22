from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.building import Building
from app.models.customer import Customer


class BuildingRepository:
    """Repository handling database operations for Building entity with user ownership scoping."""

    async def create(self, db: AsyncSession, building: Building) -> Building:
        """Persist a new Building instance."""
        db.add(building)
        await db.commit()
        await db.refresh(building)
        return building

    async def get_by_id(
        self, db: AsyncSession, building_id: UUID, user_id: UUID
    ) -> Optional[Building]:
        """Fetch building strictly scoped to user_id via Customer relationship."""
        stmt = (
            select(Building)
            .join(Customer, Building.customer_id == Customer.id)
            .where(
                Building.id == building_id,
                Customer.user_id == user_id,
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_user(
        self,
        db: AsyncSession,
        user_id: UUID,
        customer_id: Optional[UUID] = None,
        page: int = 1,
        limit: int = 20,
    ) -> Tuple[List[Building], int]:
        """List buildings owned by user (optionally filtered by customer_id) with pagination."""
        base_query = (
            select(Building)
            .join(Customer, Building.customer_id == Customer.id)
            .where(Customer.user_id == user_id)
        )
        count_query = (
            select(func.count(Building.id))
            .join(Customer, Building.customer_id == Customer.id)
            .where(Customer.user_id == user_id)
        )

        if customer_id:
            base_query = base_query.where(Building.customer_id == customer_id)
            count_query = count_query.where(Building.customer_id == customer_id)

        total_res = await db.execute(count_query)
        total = total_res.scalar_one()

        offset = (page - 1) * limit
        stmt = (
            base_query.order_by(Building.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await db.execute(stmt)
        buildings = list(result.scalars().all())

        return buildings, total

    async def update(self, db: AsyncSession, building: Building) -> Building:
        """Update an existing building instance."""
        await db.commit()
        await db.refresh(building)
        return building

    async def delete(self, db: AsyncSession, building: Building) -> None:
        """Delete a building instance."""
        await db.delete(building)
        await db.commit()


building_repository = BuildingRepository()
