from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import MaterialNotFoundException
from app.models.user import User
from app.schemas.material import MaterialListResponse, MaterialResponse
from app.services.material_service import material_service

router = APIRouter(prefix="/materials", tags=["Materials"])


@router.get(
    "",
    response_model=MaterialListResponse,
    status_code=status.HTTP_200_OK,
    summary="List and search materials",
)
async def list_materials(
    category: Optional[str] = Query(None, description="Filter by material category"),
    search: Optional[str] = Query(None, description="Search term for name or category"),
    include_inactive: bool = Query(False),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve paginated material catalog items."""
    return await material_service.list_materials(
        db,
        category=category,
        search=search,
        include_inactive=include_inactive,
        page=page,
        limit=limit,
    )


@router.get(
    "/{material_id}",
    response_model=MaterialResponse,
    status_code=status.HTTP_200_OK,
    summary="Get material by ID",
)
async def get_material(
    material_id: UUID,
    include_inactive: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve details of a specific material catalog item."""
    try:
        return await material_service.get_material(
            db, material_id, include_inactive=include_inactive
        )
    except MaterialNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
