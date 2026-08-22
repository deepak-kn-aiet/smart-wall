from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import (
    ConstructionStageNotFoundException,
    InvalidStageTransitionException,
    ProjectNotFoundException,
    SequentialStageViolationException,
)
from app.models.user import User
from app.schemas.construction_stage import (
    ConstructionStageListResponse,
    ConstructionStageResponse,
)
from app.schemas.project_progress import ProjectProgressSummaryResponse
from app.services.construction_stage_service import construction_stage_service

router = APIRouter(tags=["Construction Stages"])


@router.get(
    "/projects/{project_id}/stages",
    response_model=ConstructionStageListResponse,
    status_code=status.HTTP_200_OK,
    summary="List construction stages for a project",
)
async def list_project_stages(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all construction stages belonging to a project owned by authenticated user."""
    try:
        return await construction_stage_service.get_project_stages(
            db, project_id, current_user.id
        )
    except ProjectNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.get(
    "/projects/{project_id}/progress",
    response_model=ProjectProgressSummaryResponse,
    status_code=status.HTTP_200_OK,
    summary="Get project progress summary",
)
async def get_project_progress_summary(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve read-only construction progress summary derived from project construction stages."""
    try:
        return await construction_stage_service.get_progress_summary(
            db, project_id, current_user.id
        )
    except ProjectNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.get(
    "/stages/{stage_id}",
    response_model=ConstructionStageResponse,
    status_code=status.HTTP_200_OK,
    summary="Get construction stage by ID",
)
async def get_construction_stage(
    stage_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve details of a single construction stage."""
    try:
        return await construction_stage_service.get_stage(
            db, stage_id, current_user.id
        )
    except ConstructionStageNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.post(
    "/stages/{stage_id}/start",
    response_model=ConstructionStageResponse,
    status_code=status.HTTP_200_OK,
    summary="Start a construction stage",
)
async def start_construction_stage(
    stage_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Transition a construction stage from PENDING to IN_PROGRESS."""
    try:
        return await construction_stage_service.start_stage(
            db, stage_id, current_user.id
        )
    except ConstructionStageNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except (
        InvalidStageTransitionException,
        SequentialStageViolationException,
    ) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.post(
    "/stages/{stage_id}/complete",
    response_model=ConstructionStageResponse,
    status_code=status.HTTP_200_OK,
    summary="Complete a construction stage",
)
async def complete_construction_stage(
    stage_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Transition a construction stage from IN_PROGRESS to COMPLETED."""
    try:
        return await construction_stage_service.complete_stage(
            db, stage_id, current_user.id
        )
    except ConstructionStageNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except InvalidStageTransitionException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
