import decimal
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import PaintProductNotFoundException
from app.models.user import User
from app.schemas.paint_pack import PaintPackResponse
from app.schemas.paint_product import (
    PaintProductListResponse,
    PaintProductResponse,
)
from app.services.paint_product_service import paint_product_service

router = APIRouter(prefix="/paints", tags=["Paint Products"])


@router.get(
    "",
    response_model=PaintProductListResponse,
    status_code=status.HTTP_200_OK,
    summary="List and filter paint products",
)
async def list_paint_products(
    brand_id: Optional[UUID] = Query(None, description="Filter by brand ID"),
    paint_type: Optional[str] = Query(None, description="Filter by paint type"),
    finish: Optional[str] = Query(None, description="Filter by finish"),
    search: Optional[str] = Query(None, description="Search term for name or brand"),
    min_price: Optional[decimal.Decimal] = Query(None, ge=0),
    max_price: Optional[decimal.Decimal] = Query(None, ge=0),
    include_inactive: bool = Query(False),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve paginated paint products matching filter criteria."""
    return await paint_product_service.list_products(
        db,
        brand_id=brand_id,
        paint_type=paint_type,
        finish=finish,
        search=search,
        min_price=min_price,
        max_price=max_price,
        include_inactive=include_inactive,
        page=page,
        limit=limit,
    )


@router.get(
    "/{paint_id}",
    response_model=PaintProductResponse,
    status_code=status.HTTP_200_OK,
    summary="Get paint product by ID",
)
async def get_paint_product(
    paint_id: UUID,
    include_inactive: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve paint product details along with brand info and pack options."""
    try:
        return await paint_product_service.get_product(
            db, paint_id, include_inactive=include_inactive
        )
    except PaintProductNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.get(
    "/{paint_id}/packs",
    response_model=List[PaintPackResponse],
    status_code=status.HTTP_200_OK,
    summary="Get pack choices for a paint product",
)
async def get_paint_product_packs(
    paint_id: UUID,
    include_inactive: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve pack size and price options for a paint product."""
    try:
        return await paint_product_service.get_product_packs(
            db, paint_id, include_inactive=include_inactive
        )
    except PaintProductNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
