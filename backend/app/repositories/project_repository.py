from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.project import Project


class ProjectRepository:
    """Repository handling database operations for Project entities with strict user ownership scoping."""

    async def create(self, db: AsyncSession, project: Project) -> Project:
        """Persist a new Project instance."""
        db.add(project)
        await db.commit()
        await db.refresh(project)
        return project

    async def get_by_id(
        self, db: AsyncSession, project_id: UUID, user_id: UUID
    ) -> Optional[Project]:
        """Fetch project strictly scoped to user_id."""
        stmt = select(Project).where(
            Project.id == project_id,
            Project.user_id == user_id,
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_quotation_id(
        self, db: AsyncSession, quotation_id: UUID, user_id: UUID
    ) -> Optional[Project]:
        """Fetch project by quotation_id scoped to user_id."""
        stmt = select(Project).where(
            Project.quotation_id == quotation_id,
            Project.user_id == user_id,
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_user(
        self,
        db: AsyncSession,
        user_id: UUID,
        customer_id: Optional[UUID] = None,
        building_id: Optional[UUID] = None,
        page: int = 1,
        limit: int = 20,
    ) -> Tuple[List[Project], int]:
        """List projects owned by user with optional customer/building filters and pagination."""
        base_query = select(Project).where(Project.user_id == user_id)
        count_query = select(func.count(Project.id)).where(Project.user_id == user_id)

        if customer_id:
            base_query = base_query.where(Project.customer_id == customer_id)
            count_query = count_query.where(Project.customer_id == customer_id)

        if building_id:
            base_query = base_query.where(Project.building_id == building_id)
            count_query = count_query.where(Project.building_id == building_id)

        total_res = await db.execute(count_query)
        total = total_res.scalar_one()

        offset = (page - 1) * limit
        stmt = (
            base_query.order_by(Project.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await db.execute(stmt)
        projects = list(result.scalars().all())

        return projects, total

    async def update(self, db: AsyncSession, project: Project) -> Project:
        """Update an existing project instance."""
        await db.commit()
        await db.refresh(project)
        return project

    async def delete(self, db: AsyncSession, project: Project) -> None:
        """Delete a project instance."""
        await db.delete(project)
        await db.commit()


project_repository = ProjectRepository()
