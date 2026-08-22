from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.labour_work_type import LabourWorkType


class LabourWorkTypeRepository:
    """Repository handling database operations for LabourWorkType entity."""

    async def get_by_id(
        self, db: AsyncSession, work_type_id: UUID, include_inactive: bool = False
    ) -> Optional[LabourWorkType]:
        """Fetch labour work type by primary key UUID."""
        stmt = select(LabourWorkType).where(LabourWorkType.id == work_type_id)
        if not include_inactive:
            stmt = stmt.where(LabourWorkType.is_active.is_(True))
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list(
        self,
        db: AsyncSession,
        search: Optional[str] = None,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> Tuple[List[LabourWorkType], int]:
        """List labour work types with search and pagination."""
        base_query = select(LabourWorkType)
        count_query = select(func.count(LabourWorkType.id))

        if not include_inactive:
            base_query = base_query.where(LabourWorkType.is_active.is_(True))
            count_query = count_query.where(LabourWorkType.is_active.is_(True))

        if search:
            search_pattern = f"%{search.strip()}%"
            base_query = base_query.where(LabourWorkType.name.ilike(search_pattern))
            count_query = count_query.where(LabourWorkType.name.ilike(search_pattern))

        total_res = await db.execute(count_query)
        total = total_res.scalar_one()

        offset = (page - 1) * limit
        stmt = (
            base_query.order_by(LabourWorkType.name.asc()).offset(offset).limit(limit)
        )
        result = await db.execute(stmt)
        work_types = list(result.scalars().all())

        return work_types, total

    async def get_by_name(
        self, db: AsyncSession, name: str
    ) -> Optional[LabourWorkType]:
        """Fetch labour work type by unique name."""
        stmt = select(LabourWorkType).where(
            func.lower(LabourWorkType.name) == name.strip().lower()
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(
        self, db: AsyncSession, work_type: LabourWorkType
    ) -> LabourWorkType:
        """Persist a new LabourWorkType instance."""
        db.add(work_type)
        await db.commit()
        await db.refresh(work_type)
        return work_type


labour_work_type_repository = LabourWorkTypeRepository()
