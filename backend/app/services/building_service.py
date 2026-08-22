import math
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BuildingNotFoundException, CustomerNotFoundException
from app.models.building import Building
from app.repositories.building_repository import (
    BuildingRepository,
    building_repository,
)
from app.repositories.customer_repository import (
    CustomerRepository,
    customer_repository,
)
from app.schemas.building import (
    BuildingCreate,
    BuildingListResponse,
    BuildingResponse,
    BuildingUpdate,
)


class BuildingService:
    """Service encapsulating building management business logic with customer and user ownership scoping."""

    def __init__(
        self,
        building_repo: BuildingRepository = building_repository,
        customer_repo: CustomerRepository = customer_repository,
    ):
        self.building_repo = building_repo
        self.customer_repo = customer_repo

    async def create_building(
        self, db: AsyncSession, user_id: UUID, data: BuildingCreate
    ) -> Building:
        """Create a new building under a customer verified to belong to the authenticated user."""
        customer = await self.customer_repo.get_by_id(db, data.customer_id, user_id)
        if not customer:
            raise CustomerNotFoundException("Customer not found")

        building = Building(
            customer_id=data.customer_id,
            name=data.name,
            building_type=data.building_type,
            number_of_floors=data.number_of_floors,
            notes=data.notes,
        )
        return await self.building_repo.create(db, building)

    async def get_building(
        self, db: AsyncSession, building_id: UUID, user_id: UUID
    ) -> Building:
        """Retrieve building by ID, enforcing user ownership."""
        building = await self.building_repo.get_by_id(db, building_id, user_id)
        if not building:
            raise BuildingNotFoundException("Building not found")
        return building

    async def list_buildings(
        self,
        db: AsyncSession,
        user_id: UUID,
        customer_id: Optional[UUID] = None,
        page: int = 1,
        limit: int = 20,
    ) -> BuildingListResponse:
        """List buildings owned by user, optionally filtered by customer_id."""
        if customer_id:
            customer = await self.customer_repo.get_by_id(db, customer_id, user_id)
            if not customer:
                raise CustomerNotFoundException("Customer not found")

        buildings, total = await self.building_repo.list_by_user(
            db, user_id=user_id, customer_id=customer_id, page=page, limit=limit
        )
        pages = math.ceil(total / limit) if total > 0 else 0
        items = [BuildingResponse.model_validate(b) for b in buildings]

        return BuildingListResponse(
            items=items,
            total=total,
            page=page,
            limit=limit,
            pages=pages,
        )

    async def update_building(
        self,
        db: AsyncSession,
        building_id: UUID,
        user_id: UUID,
        data: BuildingUpdate,
    ) -> Building:
        """Update an existing building, enforcing user ownership."""
        building = await self.get_building(db, building_id, user_id)

        update_dict = data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(building, field, value)

        return await self.building_repo.update(db, building)

    async def delete_building(
        self, db: AsyncSession, building_id: UUID, user_id: UUID
    ) -> None:
        """Delete a building, enforcing user ownership."""
        building = await self.get_building(db, building_id, user_id)
        await self.building_repo.delete(db, building)


building_service = BuildingService()
