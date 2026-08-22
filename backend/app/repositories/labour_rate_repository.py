from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.labour_rate import LabourRate
from app.models.labour_role import LabourRole
from app.models.labour_work_type import LabourWorkType


class LabourRateRepository:
    """Repository handling database operations for LabourRate entity with eager loaded relationships."""

    async def get_by_id(
        self, db: AsyncSession, rate_id: UUID, include_inactive: bool = False
    ) -> Optional[LabourRate]:
        """Fetch labour rate by primary key UUID along with role and work_type."""
        stmt = (
            select(LabourRate)
            .options(
                selectinload(LabourRate.labour_role),
                selectinload(LabourRate.work_type),
            )
            .where(LabourRate.id == rate_id)
        )

        if not include_inactive:
            stmt = stmt.where(LabourRate.is_active.is_(True))

        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list(
        self,
        db: AsyncSession,
        labour_role_id: Optional[UUID] = None,
        work_type_id: Optional[UUID] = None,
        unit: Optional[str] = None,
        search: Optional[str] = None,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> Tuple[List[LabourRate], int]:
        """List labour rates with eager loaded role/work_type and database filtering."""
        base_query = (
            select(LabourRate)
            .join(LabourRole, LabourRate.labour_role_id == LabourRole.id)
            .join(LabourWorkType, LabourRate.work_type_id == LabourWorkType.id)
            .options(
                selectinload(LabourRate.labour_role),
                selectinload(LabourRate.work_type),
            )
        )
        count_query = (
            select(func.count(LabourRate.id))
            .join(LabourRole, LabourRate.labour_role_id == LabourRole.id)
            .join(LabourWorkType, LabourRate.work_type_id == LabourWorkType.id)
        )

        if not include_inactive:
            base_query = base_query.where(
                LabourRate.is_active.is_(True),
                LabourRole.is_active.is_(True),
                LabourWorkType.is_active.is_(True),
            )
            count_query = count_query.where(
                LabourRate.is_active.is_(True),
                LabourRole.is_active.is_(True),
                LabourWorkType.is_active.is_(True),
            )

        if labour_role_id:
            base_query = base_query.where(LabourRate.labour_role_id == labour_role_id)
            count_query = count_query.where(LabourRate.labour_role_id == labour_role_id)

        if work_type_id:
            base_query = base_query.where(LabourRate.work_type_id == work_type_id)
            count_query = count_query.where(LabourRate.work_type_id == work_type_id)

        if unit:
            base_query = base_query.where(
                func.upper(LabourRate.unit) == unit.strip().upper()
            )
            count_query = count_query.where(
                func.upper(LabourRate.unit) == unit.strip().upper()
            )

        if search:
            search_pattern = f"%{search.strip()}%"
            search_filter = or_(
                LabourRole.name.ilike(search_pattern),
                LabourWorkType.name.ilike(search_pattern),
                LabourRate.description.ilike(search_pattern),
            )
            base_query = base_query.where(search_filter)
            count_query = count_query.where(search_filter)

        total_res = await db.execute(count_query)
        total = total_res.scalar_one()

        offset = (page - 1) * limit
        stmt = (
            base_query.order_by(LabourRate.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await db.execute(stmt)
        rates = list(result.scalars().all())

        return rates, total

    async def create(self, db: AsyncSession, rate: LabourRate) -> LabourRate:
        """Persist a new LabourRate instance."""
        db.add(rate)
        await db.commit()
        await db.refresh(rate)
        return rate


labour_rate_repository = LabourRateRepository()
