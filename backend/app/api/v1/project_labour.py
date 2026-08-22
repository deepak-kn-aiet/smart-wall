from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import (
    DuplicateProjectLabourException,
    InvalidLabourRateRelationshipException,
    LabourRateNotFoundException,
    LabourRoleNotFoundException,
    LabourWorkTypeNotFoundException,
    ProjectLabourNotFoundException,
    ProjectNotFoundException,
)
from app.models.user import User
from app.schemas.project_labour import (
    ProjectLabourCreate,
    ProjectLabourListResponse,
    ProjectLabourResponse,
    ProjectLabourUpdate,
)
from app.services.project_labour_service import project_labour_service

router = APIRouter(tags=["Project Labour"])


@router.get(
    "/projects/{project_id}/labour",
    response_model=ProjectLabourListResponse,
    status_code=status.HTTP_200_OK,
    summary="List labour requirements for a project",
)
async def list_project_labour(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all labour requirement assignment records for a project owned by authenticated user."""
    try:
        return await project_labour_service.list_project_labour(
            db, project_id, current_user.id
        )
    except ProjectNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.post(
    "/projects/{project_id}/labour",
    response_model=ProjectLabourResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Record project labour requirement",
)
async def create_project_labour(
    project_id: UUID,
    payload: ProjectLabourCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new project labour requirement assignment record."""
    try:
        return await project_labour_service.create_project_labour(
            db, project_id, current_user.id, payload
        )
    except (
        ProjectNotFoundException,
        LabourRoleNotFoundException,
        LabourWorkTypeNotFoundException,
        LabourRateNotFoundException,
    ) as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except DuplicateProjectLabourException as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )
    except InvalidLabourRateRelationshipException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.get(
    "/projects/{project_id}/labour/{project_labour_id}",
    response_model=ProjectLabourResponse,
    status_code=status.HTTP_200_OK,
    summary="Get single project labour record by ID",
)
async def get_project_labour(
    project_id: UUID,
    project_labour_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve details of a single project labour assignment record."""
    try:
        return await project_labour_service.get_project_labour(
            db, project_id, project_labour_id, current_user.id
        )
    except ProjectLabourNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.put(
    "/projects/{project_id}/labour/{project_labour_id}",
    response_model=ProjectLabourResponse,
    status_code=status.HTTP_200_OK,
    summary="Update project labour planned quantity",
)
async def update_project_labour(
    project_id: UUID,
    project_labour_id: UUID,
    payload: ProjectLabourUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update planned quantity for a project labour record."""
    try:
        return await project_labour_service.update_project_labour(
            db, project_id, project_labour_id, current_user.id, payload
        )
    except ProjectLabourNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.delete(
    "/projects/{project_id}/labour/{project_labour_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete project labour record",
)
async def delete_project_labour(
    project_id: UUID,
    project_labour_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a project labour assignment record."""
    try:
        await project_labour_service.delete_project_labour(
            db, project_id, project_labour_id, current_user.id
        )
    except ProjectLabourNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
