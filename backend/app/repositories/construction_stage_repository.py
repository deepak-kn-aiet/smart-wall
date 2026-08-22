from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.construction_stage import ConstructionStage
from app.models.project import Project


class ConstructionStageRepository:
    """Repository handling database operations for ConstructionStage entities with project/user scoping."""

    async def create_all(
        self, db: AsyncSession, stages: List[ConstructionStage]
    ) -> List[ConstructionStage]:
        """Persist a list of construction stages."""
        db.add_all(stages)
        await db.commit()
        for stage in stages:
            await db.refresh(stage)
        return stages

    async def get_by_id(
        self, db: AsyncSession, stage_id: UUID, user_id: UUID
    ) -> Optional[ConstructionStage]:
        """Fetch construction stage by ID strictly scoped to project owner user_id."""
        stmt = (
            select(ConstructionStage)
            .join(Project, ConstructionStage.project_id == Project.id)
            .where(
                ConstructionStage.id == stage_id,
                Project.user_id == user_id,
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_project(
        self, db: AsyncSession, project_id: UUID, user_id: UUID
    ) -> List[ConstructionStage]:
        """List all construction stages for a project owned by user_id ordered by sequence."""
        stmt = (
            select(ConstructionStage)
            .join(Project, ConstructionStage.project_id == Project.id)
            .where(
                ConstructionStage.project_id == project_id,
                Project.user_id == user_id,
            )
            .order_by(ConstructionStage.sequence.asc())
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def update(
        self, db: AsyncSession, stage: ConstructionStage
    ) -> ConstructionStage:
        """Update an existing construction stage instance."""
        await db.commit()
        await db.refresh(stage)
        return stage


construction_stage_repository = ConstructionStageRepository()
