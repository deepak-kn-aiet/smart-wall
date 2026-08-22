from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import BuildingNotFoundException, CustomerNotFoundException
from app.models.user import User
from app.schemas.building import (
    BuildingAreaSummaryResponse,
    BuildingCreate,
    BuildingListResponse,
    BuildingResponse,
    BuildingUpdate,
)
from app.services.building_service import building_service
from app.services.room_service import room_service

router = APIRouter(prefix="/buildings", tags=["Buildings"])


@router.post(
    "",
    response_model=BuildingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new building",
)
async def create_building(
    request: BuildingCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a building under a customer owned by current user."""
    try:
        return await building_service.create_building(db, current_user.id, request)
    except CustomerNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.get(
    "",
    response_model=BuildingListResponse,
    status_code=status.HTTP_200_OK,
    summary="List buildings",
)
async def list_buildings(
    customer_id: Optional[UUID] = Query(None, description="Optional customer filter"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List buildings owned by the authenticated user."""
    try:
        return await building_service.list_buildings(
            db, user_id=current_user.id, customer_id=customer_id, page=page, limit=limit
        )
    except CustomerNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.get(
    "/{building_id}",
    response_model=BuildingResponse,
    status_code=status.HTTP_200_OK,
    summary="Get building by ID",
)
async def get_building(
    building_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve details of a building owned by the authenticated user."""
    try:
        return await building_service.get_building(db, building_id, current_user.id)
    except BuildingNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.put(
    "/{building_id}",
    response_model=BuildingResponse,
    status_code=status.HTTP_200_OK,
    summary="Update building",
)
async def update_building(
    building_id: UUID,
    request: BuildingUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update details of a building owned by the authenticated user."""
    try:
        return await building_service.update_building(
            db, building_id, current_user.id, request
        )
    except BuildingNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.delete(
    "/{building_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete building",
)
async def delete_building(
    building_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a building owned by the authenticated user."""
    try:
        await building_service.delete_building(db, building_id, current_user.id)
    except BuildingNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.get(
    "/{building_id}/area-summary",
    response_model=BuildingAreaSummaryResponse,
    status_code=status.HTTP_200_OK,
    summary="Get building surface area summary",
)
async def get_building_area_summary(
    building_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve aggregated surface area totals for all constituent rooms in a building."""
    try:
        return await room_service.get_building_area_summary(
            db, building_id, current_user.id
        )
    except BuildingNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
