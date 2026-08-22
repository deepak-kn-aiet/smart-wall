from typing import List
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    ProjectExpenseNotFoundException,
    ProjectNotFoundException,
)
from app.models.project_expense import ProjectExpense
from app.repositories.project_expense_repository import (
    ProjectExpenseRepository,
    project_expense_repository,
)
from app.repositories.project_repository import ProjectRepository, project_repository
from app.schemas.project_expense import ProjectExpenseCreate, ProjectExpenseUpdate


class ProjectExpenseService:
    """Service orchestrating site/project operational expense tracking."""

    def __init__(
        self,
        project_repo: ProjectRepository = project_repository,
        expense_repo: ProjectExpenseRepository = project_expense_repository,
    ):
        self.project_repo = project_repo
        self.expense_repo = expense_repo

    async def _get_user_project(self, db: AsyncSession, user_id: UUID, project_id: UUID):
        project = await self.project_repo.get_by_id(db, project_id, user_id)
        if not project:
            raise ProjectNotFoundException("Project not found")
        return project

    async def create_project_expense(
        self, db: AsyncSession, user_id: UUID, project_id: UUID, data: ProjectExpenseCreate
    ) -> ProjectExpense:
        await self._get_user_project(db, user_id, project_id)

        expense = ProjectExpense(
            project_id=project_id,
            category=data.category,
            description=data.description,
            amount=data.amount,
            expense_date=data.expense_date,
        )
        return await self.expense_repo.create(db, expense)

    async def get_project_expense(
        self, db: AsyncSession, user_id: UUID, project_id: UUID, expense_id: UUID
    ) -> ProjectExpense:
        await self._get_user_project(db, user_id, project_id)

        expense = await self.expense_repo.get_by_project_and_id(db, project_id, expense_id, user_id)
        if not expense:
            raise ProjectExpenseNotFoundException("Project expense not found")

        return expense

    async def list_project_expenses(
        self, db: AsyncSession, user_id: UUID, project_id: UUID
    ) -> List[ProjectExpense]:
        await self._get_user_project(db, user_id, project_id)
        return await self.expense_repo.list_by_project(db, project_id, user_id)

    async def update_project_expense(
        self,
        db: AsyncSession,
        user_id: UUID,
        project_id: UUID,
        expense_id: UUID,
        data: ProjectExpenseUpdate,
    ) -> ProjectExpense:
        await self._get_user_project(db, user_id, project_id)

        expense = await self.expense_repo.get_by_project_and_id(db, project_id, expense_id, user_id)
        if not expense:
            raise ProjectExpenseNotFoundException("Project expense not found")

        update_dict = data.model_dump(exclude_unset=True)
        return await self.expense_repo.update(db, expense, update_dict)

    async def delete_project_expense(
        self, db: AsyncSession, user_id: UUID, project_id: UUID, expense_id: UUID
    ) -> None:
        await self._get_user_project(db, user_id, project_id)

        expense = await self.expense_repo.get_by_project_and_id(db, project_id, expense_id, user_id)
        if not expense:
            raise ProjectExpenseNotFoundException("Project expense not found")

        await self.expense_repo.delete(db, expense)


project_expense_service = ProjectExpenseService()
