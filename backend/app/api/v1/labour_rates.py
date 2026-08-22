from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import LabourRateNotFoundException
from app.models.user import User
from app.schemas.labour_rate import LabourRateListResponse, LabourRateResponse
from app.services.labour_rate_service import labour_rate_service

router = APIRouter(prefix="/labour-rates", tags=["Labour Rates"])


@router.get(
    "",
    response_model=LabourRateListResponse,
    status_code=status.HTTP_200_OK,
    summary="List and filter labour rates",
)
async def list_labour_rates(
    labour_role_id: Optional[UUID] = Query(None, description="Filter by labour role ID"),
    work_type_id: Optional[UUID] = Query(None, description="Filter by work type ID"),
    unit: Optional[str] = Query(None, description="Filter by rate unit (e.g. PER_SQFT, PER_DAY)"),
    search: Optional[str] = Query(None, description="Search term for role, work type, or description"),
    include_inactive: bool = Query(False),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve paginated active labour rates catalog items matching filter criteria."""
    return await labour_rate_service.list_rates(
        db,
        labour_role_id=labour_role_id,
        work_type_id=work_type_id,
        unit=unit,
        search=search,
        include_inactive=include_inactive,
        page=page,
        limit=limit,
    )


@router.get(
    "/{rate_id}",
    response_model=LabourRateResponse,
    status_code=status.HTTP_200_OK,
    summary="Get labour rate by ID",
)
async def get_labour_rate(
    rate_id: UUID,
    include_inactive: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve details of a specific labour rate catalog entry."""
    try:
        return await labour_rate_service.get_rate(
            db, rate_id, include_inactive=include_inactive
        )
    except LabourRateNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
