from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import PaintBrandNotFoundException
from app.models.user import User
from app.schemas.paint_brand import PaintBrandListResponse, PaintBrandResponse
from app.services.paint_brand_service import paint_brand_service

router = APIRouter(prefix="/paint-brands", tags=["Paint Brands"])


@router.get(
    "",
    response_model=PaintBrandListResponse,
    status_code=status.HTTP_200_OK,
    summary="List paint brands",
)
async def list_paint_brands(
    include_inactive: bool = Query(False, description="Include inactive brands"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve paginated list of paint brands catalog items."""
    return await paint_brand_service.list_brands(
        db, include_inactive=include_inactive, page=page, limit=limit
    )


@router.get(
    "/{brand_id}",
    response_model=PaintBrandResponse,
    status_code=status.HTTP_200_OK,
    summary="Get paint brand by ID",
)
async def get_paint_brand(
    brand_id: UUID,
    include_inactive: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve details of a specific paint brand."""
    try:
        brand = await paint_brand_service.get_brand(
            db, brand_id, include_inactive=include_inactive
        )
        return brand
    except PaintBrandNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
