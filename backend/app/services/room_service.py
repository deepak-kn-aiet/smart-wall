from typing import List
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.calculators.area_calculator import (
    calculate_building_area_summary,
    calculate_room_areas,
)
from app.core.exceptions import BuildingNotFoundException, RoomNotFoundException
from app.models.room import Room
from app.repositories.building_repository import (
    BuildingRepository,
    building_repository,
)
from app.repositories.room_repository import RoomRepository, room_repository
from app.schemas.building import BuildingAreaSummaryResponse
from app.schemas.room import (
    RoomCreate,
    RoomListResponse,
    RoomResponse,
    RoomUpdate,
)


class RoomService:
    """Service encapsulating room management and area calculation business logic with user ownership scoping."""

    def __init__(
        self,
        room_repo: RoomRepository = room_repository,
        building_repo: BuildingRepository = building_repository,
    ):
        self.room_repo = room_repo
        self.building_repo = building_repo

    def _build_room_response(self, room: Room) -> RoomResponse:
        """Construct RoomResponse containing both stored room attributes and dynamically calculated area metrics."""
        areas = calculate_room_areas(
            length=room.length,
            width=room.width,
            height=room.height,
            door_area=room.door_area,
            window_area=room.window_area,
            ceiling_required=room.ceiling_required,
        )

        return RoomResponse(
            id=room.id,
            building_id=room.building_id,
            name=room.name,
            length=room.length,
            width=room.width,
            height=room.height,
            door_count=room.door_count,
            window_count=room.window_count,
            door_area=room.door_area,
            window_area=room.window_area,
            ceiling_required=room.ceiling_required,
            wall_area=areas["wall_area"],
            ceiling_area=areas["ceiling_area"],
            paintable_wall_area=areas["paintable_wall_area"],
            total_paintable_area=areas["total_paintable_area"],
            created_at=room.created_at,
            updated_at=room.updated_at,
        )

    async def create_room(
        self, db: AsyncSession, building_id: UUID, user_id: UUID, data: RoomCreate
    ) -> RoomResponse:
        """Create a new room in a building owned by the authenticated user."""
        building = await self.building_repo.get_by_id(db, building_id, user_id)
        if not building:
            raise BuildingNotFoundException("Building not found")

        # Validate opening areas and dimensions via area calculator
        calculate_room_areas(
            length=data.length,
            width=data.width,
            height=data.height,
            door_area=data.door_area,
            window_area=data.window_area,
            ceiling_required=data.ceiling_required,
        )

        room = Room(
            building_id=building_id,
            name=data.name,
            length=data.length,
            width=data.width,
            height=data.height,
            door_count=data.door_count,
            window_count=data.window_count,
            door_area=data.door_area,
            window_area=data.window_area,
            ceiling_required=data.ceiling_required,
        )

        created_room = await self.room_repo.create(db, room)
        return self._build_room_response(created_room)

    async def get_room(
        self, db: AsyncSession, room_id: UUID, user_id: UUID
    ) -> RoomResponse:
        """Retrieve room details along with calculated area metrics."""
        room = await self.room_repo.get_by_id(db, room_id, user_id)
        if not room:
            raise RoomNotFoundException("Room not found")
        return self._build_room_response(room)

    async def list_rooms(
        self, db: AsyncSession, building_id: UUID, user_id: UUID
    ) -> RoomListResponse:
        """List all rooms belonging to a building owned by the authenticated user."""
        building = await self.building_repo.get_by_id(db, building_id, user_id)
        if not building:
            raise BuildingNotFoundException("Building not found")

        rooms = await self.room_repo.list_by_building(db, building_id, user_id)
        items = [self._build_room_response(r) for r in rooms]
        return RoomListResponse(items=items, total=len(items))

    async def update_room(
        self,
        db: AsyncSession,
        room_id: UUID,
        user_id: UUID,
        data: RoomUpdate,
    ) -> RoomResponse:
        """Update an existing room and recalculate surface areas."""
        room = await self.room_repo.get_by_id(db, room_id, user_id)
        if not room:
            raise RoomNotFoundException("Room not found")

        update_dict = data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(room, field, value)

        # Validate updated dimensions using area calculator
        calculate_room_areas(
            length=room.length,
            width=room.width,
            height=room.height,
            door_area=room.door_area,
            window_area=room.window_area,
            ceiling_required=room.ceiling_required,
        )

        updated_room = await self.room_repo.update(db, room)
        return self._build_room_response(updated_room)

    async def delete_room(
        self, db: AsyncSession, room_id: UUID, user_id: UUID
    ) -> None:
        """Delete a room, enforcing user ownership."""
        room = await self.room_repo.get_by_id(db, room_id, user_id)
        if not room:
            raise RoomNotFoundException("Room not found")
        await self.room_repo.delete(db, room)

    async def get_building_area_summary(
        self, db: AsyncSession, building_id: UUID, user_id: UUID
    ) -> BuildingAreaSummaryResponse:
        """Calculate aggregated building surface area totals across all constituent rooms."""
        building = await self.building_repo.get_by_id(db, building_id, user_id)
        if not building:
            raise BuildingNotFoundException("Building not found")

        rooms = await self.room_repo.list_by_building(db, building_id, user_id)
        rooms_dict_list = [
            {
                "length": r.length,
                "width": r.width,
                "height": r.height,
                "door_area": r.door_area,
                "window_area": r.window_area,
                "ceiling_required": r.ceiling_required,
            }
            for r in rooms
        ]

        summary = calculate_building_area_summary(rooms_dict_list)
        return BuildingAreaSummaryResponse(
            building_id=building_id,
            total_wall_area=summary["total_wall_area"],
            total_ceiling_area=summary["total_ceiling_area"],
            total_paintable_wall_area=summary["total_paintable_wall_area"],
            total_paintable_area=summary["total_paintable_area"],
            room_count=summary["room_count"],
        )


room_service = RoomService()
