from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import (
    ProjectExpenseNotFoundException,
    ProjectNotFoundException,
)
from app.models.user import User
from app.schemas.project_expense import (
    ProjectExpenseCreate,
    ProjectExpenseListResponse,
    ProjectExpenseResponse,
    ProjectExpenseUpdate,
)
from app.services.project_expense_service import project_expense_service

router = APIRouter(prefix="/projects/{project_id}/expenses", tags=["project-expenses"])


@router.post(
    "",
    response_model=ProjectExpenseResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Record project expense",
)
async def create_project_expense(
    project_id: UUID,
    payload: ProjectExpenseCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return await project_expense_service.create_project_expense(
            db, user_id=current_user.id, project_id=project_id, data=payload
        )
    except ProjectNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get(
    "",
    response_model=ProjectExpenseListResponse,
    summary="List project expenses",
)
async def list_project_expenses(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        items = await project_expense_service.list_project_expenses(
            db, user_id=current_user.id, project_id=project_id
        )
        return ProjectExpenseListResponse(items=items, total=len(items))
    except ProjectNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get(
    "/{expense_id}",
    response_model=ProjectExpenseResponse,
    summary="Get project expense details",
)
async def get_project_expense(
    project_id: UUID,
    expense_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return await project_expense_service.get_project_expense(
            db, user_id=current_user.id, project_id=project_id, expense_id=expense_id
        )
    except (ProjectNotFoundException, ProjectExpenseNotFoundException) as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put(
    "/{expense_id}",
    response_model=ProjectExpenseResponse,
    summary="Update project expense",
)
async def update_project_expense(
    project_id: UUID,
    expense_id: UUID,
    payload: ProjectExpenseUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return await project_expense_service.update_project_expense(
            db,
            user_id=current_user.id,
            project_id=project_id,
            expense_id=expense_id,
            data=payload,
        )
    except (ProjectNotFoundException, ProjectExpenseNotFoundException) as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete(
    "/{expense_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete project expense",
)
async def delete_project_expense(
    project_id: UUID,
    expense_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        await project_expense_service.delete_project_expense(
            db, user_id=current_user.id, project_id=project_id, expense_id=expense_id
        )
    except (ProjectNotFoundException, ProjectExpenseNotFoundException) as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
