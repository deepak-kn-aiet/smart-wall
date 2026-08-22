from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.labour_role import LabourRole


class LabourRoleRepository:
    """Repository handling database operations for LabourRole entity."""

    async def get_by_id(
        self, db: AsyncSession, role_id: UUID, include_inactive: bool = False
    ) -> Optional[LabourRole]:
        """Fetch labour role by primary key UUID."""
        stmt = select(LabourRole).where(LabourRole.id == role_id)
        if not include_inactive:
            stmt = stmt.where(LabourRole.is_active.is_(True))
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list(
        self,
        db: AsyncSession,
        search: Optional[str] = None,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> Tuple[List[LabourRole], int]:
        """List labour roles with search and pagination."""
        base_query = select(LabourRole)
        count_query = select(func.count(LabourRole.id))

        if not include_inactive:
            base_query = base_query.where(LabourRole.is_active.is_(True))
            count_query = count_query.where(LabourRole.is_active.is_(True))

        if search:
            search_pattern = f"%{search.strip()}%"
            base_query = base_query.where(LabourRole.name.ilike(search_pattern))
            count_query = count_query.where(LabourRole.name.ilike(search_pattern))

        total_res = await db.execute(count_query)
        total = total_res.scalar_one()

        offset = (page - 1) * limit
        stmt = base_query.order_by(LabourRole.name.asc()).offset(offset).limit(limit)
        result = await db.execute(stmt)
        roles = list(result.scalars().all())

        return roles, total

    async def get_by_name(self, db: AsyncSession, name: str) -> Optional[LabourRole]:
        """Fetch labour role by unique name."""
        stmt = select(LabourRole).where(
            func.lower(LabourRole.name) == name.strip().lower()
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, role: LabourRole) -> LabourRole:
        """Persist a new LabourRole instance."""
        db.add(role)
        await db.commit()
        await db.refresh(role)
        return role


labour_role_repository = LabourRoleRepository()
