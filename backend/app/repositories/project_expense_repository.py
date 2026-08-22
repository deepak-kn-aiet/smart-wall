from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.project import Project
from app.models.project_expense import ProjectExpense


class ProjectExpenseRepository:
    """Repository handling database operations for ProjectExpense entities strictly scoped to project owner user_id."""

    async def create(self, db: AsyncSession, expense: ProjectExpense) -> ProjectExpense:
        db.add(expense)
        await db.commit()
        await db.refresh(expense)
        return expense

    async def get_by_id(
        self, db: AsyncSession, expense_id: UUID, user_id: UUID
    ) -> Optional[ProjectExpense]:
        stmt = (
            select(ProjectExpense)
            .join(Project, ProjectExpense.project_id == Project.id)
            .where(
                ProjectExpense.id == expense_id,
                Project.user_id == user_id,
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_project_and_id(
        self, db: AsyncSession, project_id: UUID, expense_id: UUID, user_id: UUID
    ) -> Optional[ProjectExpense]:
        stmt = (
            select(ProjectExpense)
            .join(Project, ProjectExpense.project_id == Project.id)
            .where(
                ProjectExpense.id == expense_id,
                ProjectExpense.project_id == project_id,
                Project.user_id == user_id,
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_project(
        self, db: AsyncSession, project_id: UUID, user_id: UUID
    ) -> List[ProjectExpense]:
        stmt = (
            select(ProjectExpense)
            .join(Project, ProjectExpense.project_id == Project.id)
            .where(
                ProjectExpense.project_id == project_id,
                Project.user_id == user_id,
            )
            .order_by(ProjectExpense.expense_date.desc(), ProjectExpense.created_at.desc())
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def update(
        self, db: AsyncSession, expense: ProjectExpense, update_data: dict
    ) -> ProjectExpense:
        for key, value in update_data.items():
            if value is not None:
                setattr(expense, key, value)
        await db.commit()
        await db.refresh(expense)
        return expense

    async def delete(self, db: AsyncSession, expense: ProjectExpense) -> None:
        await db.delete(expense)
        await db.commit()


project_expense_repository = ProjectExpenseRepository()
