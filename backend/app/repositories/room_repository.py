from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.building import Building
from app.models.customer import Customer
from app.models.room import Room


class RoomRepository:
    """Repository handling database operations for Room entity with user ownership scoping."""

    async def create(self, db: AsyncSession, room: Room) -> Room:
        """Persist a new Room instance."""
        db.add(room)
        await db.commit()
        await db.refresh(room)
        return room

    async def get_by_id(
        self, db: AsyncSession, room_id: UUID, user_id: UUID
    ) -> Optional[Room]:
        """Fetch room strictly scoped to user_id via Building and Customer relationships."""
        stmt = (
            select(Room)
            .join(Building, Room.building_id == Building.id)
            .join(Customer, Building.customer_id == Customer.id)
            .where(
                Room.id == room_id,
                Customer.user_id == user_id,
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_building(
        self, db: AsyncSession, building_id: UUID, user_id: UUID
    ) -> List[Room]:
        """List all rooms belonging to a building owned by user."""
        stmt = (
            select(Room)
            .join(Building, Room.building_id == Building.id)
            .join(Customer, Building.customer_id == Customer.id)
            .where(
                Room.building_id == building_id,
                Customer.user_id == user_id,
            )
            .order_by(Room.created_at.asc())
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def update(self, db: AsyncSession, room: Room) -> Room:
        """Update an existing room instance."""
        await db.commit()
        await db.refresh(room)
        return room

    async def delete(self, db: AsyncSession, room: Room) -> None:
        """Delete a room instance."""
        await db.delete(room)
        await db.commit()


room_repository = RoomRepository()
