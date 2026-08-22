from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.project import Project
from app.models.project_labour import ProjectLabour


class ProjectLabourRepository:
    """Repository handling database operations for ProjectLabour entities strictly scoped to project owner user_id."""

    async def create(
        self, db: AsyncSession, pl: ProjectLabour
    ) -> ProjectLabour:
        """Persist a new ProjectLabour assignment record."""
        db.add(pl)
        await db.commit()
        await db.refresh(pl)
        return pl

    async def get_by_id(
        self, db: AsyncSession, pl_id: UUID, user_id: UUID
    ) -> Optional[ProjectLabour]:
        """Fetch ProjectLabour by ID strictly scoped to project owner user_id."""
        stmt = (
            select(ProjectLabour)
            .join(Project, ProjectLabour.project_id == Project.id)
            .options(
                selectinload(ProjectLabour.labour_role),
                selectinload(ProjectLabour.work_type),
                selectinload(ProjectLabour.labour_rate),
            )
            .where(
                ProjectLabour.id == pl_id,
                Project.user_id == user_id,
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_project_and_assignment(
        self,
        db: AsyncSession,
        project_id: UUID,
        role_id: UUID,
        work_type_id: UUID,
        rate_id: UUID,
        user_id: UUID,
    ) -> Optional[ProjectLabour]:
        """Fetch ProjectLabour by assignment combination strictly scoped to project owner user_id."""
        stmt = (
            select(ProjectLabour)
            .join(Project, ProjectLabour.project_id == Project.id)
            .options(
                selectinload(ProjectLabour.labour_role),
                selectinload(ProjectLabour.work_type),
                selectinload(ProjectLabour.labour_rate),
            )
            .where(
                ProjectLabour.project_id == project_id,
                ProjectLabour.labour_role_id == role_id,
                ProjectLabour.work_type_id == work_type_id,
                ProjectLabour.labour_rate_id == rate_id,
                Project.user_id == user_id,
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_project(
        self, db: AsyncSession, project_id: UUID, user_id: UUID
    ) -> List[ProjectLabour]:
        """List all ProjectLabour assignment records for a project owned by user_id."""
        stmt = (
            select(ProjectLabour)
            .join(Project, ProjectLabour.project_id == Project.id)
            .options(
                selectinload(ProjectLabour.labour_role),
                selectinload(ProjectLabour.work_type),
                selectinload(ProjectLabour.labour_rate),
            )
            .where(
                ProjectLabour.project_id == project_id,
                Project.user_id == user_id,
            )
            .order_by(ProjectLabour.created_at.asc())
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def update(
        self, db: AsyncSession, pl: ProjectLabour
    ) -> ProjectLabour:
        """Update an existing ProjectLabour record."""
        await db.commit()
        await db.refresh(pl)
        return pl

    async def delete(
        self, db: AsyncSession, pl: ProjectLabour
    ) -> None:
        """Delete a ProjectLabour record."""
        await db.delete(pl)
        await db.commit()


project_labour_repository = ProjectLabourRepository()
