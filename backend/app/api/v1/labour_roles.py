from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import LabourRoleNotFoundException
from app.models.user import User
from app.schemas.labour_role import LabourRoleListResponse, LabourRoleResponse
from app.services.labour_role_service import labour_role_service

router = APIRouter(prefix="/labour-roles", tags=["Labour Roles"])


@router.get(
    "",
    response_model=LabourRoleListResponse,
    status_code=status.HTTP_200_OK,
    summary="List labour roles",
)
async def list_labour_roles(
    search: Optional[str] = Query(None, description="Search term for role name"),
    include_inactive: bool = Query(False),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve paginated list of active labour roles catalog items."""
    return await labour_role_service.list_roles(
        db,
        search=search,
        include_inactive=include_inactive,
        page=page,
        limit=limit,
    )


@router.get(
    "/{role_id}",
    response_model=LabourRoleResponse,
    status_code=status.HTTP_200_OK,
    summary="Get labour role by ID",
)
async def get_labour_role(
    role_id: UUID,
    include_inactive: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve details of a specific labour role."""
    try:
        return await labour_role_service.get_role(
            db, role_id, include_inactive=include_inactive
        )
    except LabourRoleNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
