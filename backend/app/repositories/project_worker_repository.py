from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.project import Project
from app.models.project_worker import ProjectWorker


class ProjectWorkerRepository:
    """Repository handling database operations for ProjectWorker entities strictly scoped to project owner user_id."""

    async def create(self, db: AsyncSession, worker: ProjectWorker) -> ProjectWorker:
        db.add(worker)
        await db.commit()
        await db.refresh(worker)
        return worker

    async def get_by_id(
        self, db: AsyncSession, worker_id: UUID, user_id: UUID
    ) -> Optional[ProjectWorker]:
        stmt = (
            select(ProjectWorker)
            .join(Project, ProjectWorker.project_id == Project.id)
            .options(selectinload(ProjectWorker.labour_role))
            .where(
                ProjectWorker.id == worker_id,
                Project.user_id == user_id,
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_project_and_id(
        self, db: AsyncSession, project_id: UUID, worker_id: UUID, user_id: UUID
    ) -> Optional[ProjectWorker]:
        stmt = (
            select(ProjectWorker)
            .join(Project, ProjectWorker.project_id == Project.id)
            .options(selectinload(ProjectWorker.labour_role))
            .where(
                ProjectWorker.id == worker_id,
                ProjectWorker.project_id == project_id,
                Project.user_id == user_id,
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_project(
        self, db: AsyncSession, project_id: UUID, user_id: UUID
    ) -> List[ProjectWorker]:
        stmt = (
            select(ProjectWorker)
            .join(Project, ProjectWorker.project_id == Project.id)
            .options(selectinload(ProjectWorker.labour_role))
            .where(
                ProjectWorker.project_id == project_id,
                Project.user_id == user_id,
            )
            .order_by(ProjectWorker.created_at.desc())
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def update(
        self, db: AsyncSession, worker: ProjectWorker, update_data: dict
    ) -> ProjectWorker:
        for key, value in update_data.items():
            if value is not None:
                setattr(worker, key, value)
        await db.commit()
        await db.refresh(worker)
        return worker

    async def delete(self, db: AsyncSession, worker: ProjectWorker) -> None:
        await db.delete(worker)
        await db.commit()


project_worker_repository = ProjectWorkerRepository()
