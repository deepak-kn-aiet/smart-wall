from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.project import Project
from app.models.project_material import ProjectMaterial


class ProjectMaterialRepository:
    """Repository handling database operations for ProjectMaterial entities strictly scoped to project owner user_id."""

    async def create(
        self, db: AsyncSession, pm: ProjectMaterial
    ) -> ProjectMaterial:
        """Persist a new ProjectMaterial tracking record."""
        db.add(pm)
        await db.commit()
        await db.refresh(pm)
        return pm

    async def get_by_id(
        self, db: AsyncSession, pm_id: UUID, user_id: UUID
    ) -> Optional[ProjectMaterial]:
        """Fetch ProjectMaterial by ID strictly scoped to project owner user_id."""
        stmt = (
            select(ProjectMaterial)
            .join(Project, ProjectMaterial.project_id == Project.id)
            .options(selectinload(ProjectMaterial.material))
            .where(
                ProjectMaterial.id == pm_id,
                Project.user_id == user_id,
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_project_and_material(
        self, db: AsyncSession, project_id: UUID, material_id: UUID, user_id: UUID
    ) -> Optional[ProjectMaterial]:
        """Fetch ProjectMaterial by project_id and material_id strictly scoped to project owner user_id."""
        stmt = (
            select(ProjectMaterial)
            .join(Project, ProjectMaterial.project_id == Project.id)
            .options(selectinload(ProjectMaterial.material))
            .where(
                ProjectMaterial.project_id == project_id,
                ProjectMaterial.material_id == material_id,
                Project.user_id == user_id,
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_project(
        self, db: AsyncSession, project_id: UUID, user_id: UUID
    ) -> List[ProjectMaterial]:
        """List all ProjectMaterial tracking records for a project owned by user_id."""
        stmt = (
            select(ProjectMaterial)
            .join(Project, ProjectMaterial.project_id == Project.id)
            .options(selectinload(ProjectMaterial.material))
            .where(
                ProjectMaterial.project_id == project_id,
                Project.user_id == user_id,
            )
            .order_by(ProjectMaterial.created_at.asc())
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def update(
        self, db: AsyncSession, pm: ProjectMaterial
    ) -> ProjectMaterial:
        """Update an existing ProjectMaterial record."""
        await db.commit()
        await db.refresh(pm)
        return pm

    async def delete(
        self, db: AsyncSession, pm: ProjectMaterial
    ) -> None:
        """Delete a ProjectMaterial record."""
        await db.delete(pm)
        await db.commit()


project_material_repository = ProjectMaterialRepository()
