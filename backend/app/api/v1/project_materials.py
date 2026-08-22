from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import (
    DuplicateProjectMaterialException,
    InvalidMaterialQuantityException,
    MaterialNotFoundException,
    ProjectMaterialNotFoundException,
    ProjectNotFoundException,
)
from app.models.user import User
from app.schemas.project_material import (
    ProjectMaterialCreate,
    ProjectMaterialListResponse,
    ProjectMaterialResponse,
    ProjectMaterialUpdate,
)
from app.services.project_material_service import project_material_service

router = APIRouter(tags=["Project Materials"])


@router.get(
    "/projects/{project_id}/materials",
    response_model=ProjectMaterialListResponse,
    status_code=status.HTTP_200_OK,
    summary="List material site tracking records for a project",
)
async def list_project_materials(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all material site delivery and consumption tracking records for a project owned by authenticated user."""
    try:
        return await project_material_service.list_project_materials(
            db, project_id, current_user.id
        )
    except ProjectNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.post(
    "/projects/{project_id}/materials",
    response_model=ProjectMaterialResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Record site material delivery and consumption",
)
async def create_project_material(
    project_id: UUID,
    payload: ProjectMaterialCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new site material delivery/consumption tracking record for a project."""
    try:
        return await project_material_service.create_project_material(
            db, project_id, current_user.id, payload
        )
    except (ProjectNotFoundException, MaterialNotFoundException) as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except DuplicateProjectMaterialException as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )
    except InvalidMaterialQuantityException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.get(
    "/projects/{project_id}/materials/{project_material_id}",
    response_model=ProjectMaterialResponse,
    status_code=status.HTTP_200_OK,
    summary="Get single project material record by ID",
)
async def get_project_material(
    project_id: UUID,
    project_material_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve details of a single project material tracking record."""
    try:
        return await project_material_service.get_project_material(
            db, project_id, project_material_id, current_user.id
        )
    except ProjectMaterialNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.put(
    "/projects/{project_id}/materials/{project_material_id}",
    response_model=ProjectMaterialResponse,
    status_code=status.HTTP_200_OK,
    summary="Update project material site quantities",
)
async def update_project_material(
    project_id: UUID,
    project_material_id: UUID,
    payload: ProjectMaterialUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update delivered or consumed quantities for a project material record."""
    try:
        return await project_material_service.update_project_material(
            db, project_id, project_material_id, current_user.id, payload
        )
    except ProjectMaterialNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except InvalidMaterialQuantityException as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.delete(
    "/projects/{project_id}/materials/{project_material_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete project material record",
)
async def delete_project_material(
    project_id: UUID,
    project_material_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a project material tracking record."""
    try:
        await project_material_service.delete_project_material(
            db, project_id, project_material_id, current_user.id
        )
    except ProjectMaterialNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
