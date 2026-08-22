from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import (
    BuildingNotFoundException,
    InvalidDimensionsException,
    RoomNotFoundException,
)
from app.models.user import User
from app.schemas.room import (
    RoomCreate,
    RoomListResponse,
    RoomResponse,
    RoomUpdate,
)
from app.services.room_service import room_service

router = APIRouter(tags=["Rooms"])


@router.post(
    "/buildings/{building_id}/rooms",
    response_model=RoomResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new room in a building",
)
async def create_room(
    building_id: UUID,
    request: RoomCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a room within a building owned by the authenticated user."""
    try:
        return await room_service.create_room(db, building_id, current_user.id, request)
    except BuildingNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except InvalidDimensionsException as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )


@router.get(
    "/buildings/{building_id}/rooms",
    response_model=RoomListResponse,
    status_code=status.HTTP_200_OK,
    summary="List all rooms in a building",
)
async def list_rooms(
    building_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all rooms belonging to a building owned by the authenticated user."""
    try:
        return await room_service.list_rooms(db, building_id, current_user.id)
    except BuildingNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.get(
    "/rooms/{room_id}",
    response_model=RoomResponse,
    status_code=status.HTTP_200_OK,
    summary="Get room by ID",
)
async def get_room(
    room_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve details and calculated surface area metrics for a room."""
    try:
        return await room_service.get_room(db, room_id, current_user.id)
    except RoomNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.put(
    "/rooms/{room_id}",
    response_model=RoomResponse,
    status_code=status.HTTP_200_OK,
    summary="Update room details",
)
async def update_room(
    room_id: UUID,
    request: RoomUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update room dimensions/deductions and recalculate surface areas."""
    try:
        return await room_service.update_room(db, room_id, current_user.id, request)
    except RoomNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except InvalidDimensionsException as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )


@router.delete(
    "/rooms/{room_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete room",
)
async def delete_room(
    room_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a room owned by the authenticated user."""
    try:
        await room_service.delete_room(db, room_id, current_user.id)
    except RoomNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
