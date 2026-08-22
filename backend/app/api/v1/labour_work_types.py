from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import LabourWorkTypeNotFoundException
from app.models.user import User
from app.schemas.labour_work_type import (
    LabourWorkTypeListResponse,
    LabourWorkTypeResponse,
)
from app.services.labour_work_type_service import labour_work_type_service

router = APIRouter(prefix="/labour-work-types", tags=["Labour Work Types"])


@router.get(
    "",
    response_model=LabourWorkTypeListResponse,
    status_code=status.HTTP_200_OK,
    summary="List labour work types",
)
async def list_labour_work_types(
    search: Optional[str] = Query(None, description="Search term for work type name"),
    include_inactive: bool = Query(False),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve paginated list of active labour work types catalog items."""
    return await labour_work_type_service.list_work_types(
        db,
        search=search,
        include_inactive=include_inactive,
        page=page,
        limit=limit,
    )


@router.get(
    "/{work_type_id}",
    response_model=LabourWorkTypeResponse,
    status_code=status.HTTP_200_OK,
    summary="Get labour work type by ID",
)
async def get_labour_work_type(
    work_type_id: UUID,
    include_inactive: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve details of a specific labour work type."""
    try:
        return await labour_work_type_service.get_work_type(
            db, work_type_id, include_inactive=include_inactive
        )
    except LabourWorkTypeNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
