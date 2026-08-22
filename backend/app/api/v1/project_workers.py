from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import (
    LabourRoleNotFoundException,
    ProjectNotFoundException,
    ProjectWorkerNotFoundException,
)
from app.models.user import User
from app.schemas.project_worker import (
    ProjectWorkerCreate,
    ProjectWorkerListResponse,
    ProjectWorkerResponse,
    ProjectWorkerUpdate,
)
from app.services.project_worker_service import project_worker_service

router = APIRouter(prefix="/projects/{project_id}/workers", tags=["project-workers"])


@router.post(
    "",
    response_model=ProjectWorkerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Assign worker to project",
)
async def create_project_worker(
    project_id: UUID,
    payload: ProjectWorkerCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return await project_worker_service.create_project_worker(
            db, user_id=current_user.id, project_id=project_id, data=payload
        )
    except (ProjectNotFoundException, LabourRoleNotFoundException) as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get(
    "",
    response_model=ProjectWorkerListResponse,
    summary="List project workers",
)
async def list_project_workers(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        items = await project_worker_service.list_project_workers(
            db, user_id=current_user.id, project_id=project_id
        )
        return ProjectWorkerListResponse(items=items, total=len(items))
    except ProjectNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get(
    "/{worker_id}",
    response_model=ProjectWorkerResponse,
    summary="Get project worker details",
)
async def get_project_worker(
    project_id: UUID,
    worker_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return await project_worker_service.get_project_worker(
            db, user_id=current_user.id, project_id=project_id, worker_id=worker_id
        )
    except (ProjectNotFoundException, ProjectWorkerNotFoundException) as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put(
    "/{worker_id}",
    response_model=ProjectWorkerResponse,
    summary="Update project worker details",
)
async def update_project_worker(
    project_id: UUID,
    worker_id: UUID,
    payload: ProjectWorkerUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return await project_worker_service.update_project_worker(
            db,
            user_id=current_user.id,
            project_id=project_id,
            worker_id=worker_id,
            data=payload,
        )
    except (ProjectNotFoundException, ProjectWorkerNotFoundException, LabourRoleNotFoundException) as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete(
    "/{worker_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete project worker assignment",
)
async def delete_project_worker(
    project_id: UUID,
    worker_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        await project_worker_service.delete_project_worker(
            db, user_id=current_user.id, project_id=project_id, worker_id=worker_id
        )
    except (ProjectNotFoundException, ProjectWorkerNotFoundException) as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
