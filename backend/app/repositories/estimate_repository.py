from datetime import datetime, timezone
from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.customer import Customer
from app.models.estimate import Estimate


class EstimateRepository:
    """Repository handling database operations for Estimate entity with tenant isolation."""

    async def generate_estimate_number(self, db: AsyncSession) -> str:
        """Generate a unique, backend-controlled human-readable estimate number."""
        year = datetime.now(timezone.utc).year
        try:
            res = await db.execute(text("SELECT nextval('estimate_number_seq')"))
            seq_num = res.scalar_one()
        except Exception:
            # Fallback if sequence is unavailable (e.g. SQLite test runner)
            await db.rollback()
            res = await db.execute(select(func.count(Estimate.id)))
            count = res.scalar_one()
            seq_num = count + 1

        return f"EST-{year}-{seq_num:06d}"

    async def create(self, db: AsyncSession, estimate: Estimate) -> Estimate:
        """Persist a new Estimate instance."""
        db.add(estimate)
        await db.commit()
        stmt = (
            select(Estimate)
            .options(
                selectinload(Estimate.items),
                selectinload(Estimate.customer),
                selectinload(Estimate.building),
            )
            .where(Estimate.id == estimate.id)
        )
        res = await db.execute(stmt)
        return res.scalar_one()

    async def get_by_id(
        self, db: AsyncSession, estimate_id: UUID, user_id: UUID
    ) -> Optional[Estimate]:
        """Fetch estimate by primary key, verifying it belongs to the authenticated user's customer."""
        stmt = (
            select(Estimate)
            .join(Customer, Estimate.customer_id == Customer.id)
            .options(
                selectinload(Estimate.items),
                selectinload(Estimate.customer),
                selectinload(Estimate.building),
            )
            .where(
                Estimate.id == estimate_id,
                Customer.user_id == user_id,
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list(
        self,
        db: AsyncSession,
        user_id: UUID,
        customer_id: Optional[UUID] = None,
        building_id: Optional[UUID] = None,
        status: Optional[str] = None,
        page: int = 1,
        limit: int = 20,
    ) -> Tuple[List[Estimate], int]:
        """List estimates owned by user with optional filtering and pagination."""
        base_query = (
            select(Estimate)
            .join(Customer, Estimate.customer_id == Customer.id)
            .options(
                selectinload(Estimate.items),
                selectinload(Estimate.customer),
                selectinload(Estimate.building),
            )
            .where(Customer.user_id == user_id)
        )
        count_query = (
            select(func.count(Estimate.id))
            .join(Customer, Estimate.customer_id == Customer.id)
            .where(Customer.user_id == user_id)
        )

        if customer_id:
            base_query = base_query.where(Estimate.customer_id == customer_id)
            count_query = count_query.where(Estimate.customer_id == customer_id)

        if building_id:
            base_query = base_query.where(Estimate.building_id == building_id)
            count_query = count_query.where(Estimate.building_id == building_id)

        if status:
            base_query = base_query.where(
                func.upper(Estimate.status) == status.strip().upper()
            )
            count_query = count_query.where(
                func.upper(Estimate.status) == status.strip().upper()
            )

        total_res = await db.execute(count_query)
        total = total_res.scalar_one()

        offset = (page - 1) * limit
        stmt = base_query.order_by(Estimate.created_at.desc()).offset(offset).limit(limit)
        result = await db.execute(stmt)
        estimates = list(result.scalars().all())

        return estimates, total

    async def update(self, db: AsyncSession, estimate: Estimate) -> Estimate:
        """Update existing Estimate metadata and reload with items."""
        await db.commit()
        stmt = (
            select(Estimate)
            .options(
                selectinload(Estimate.items),
                selectinload(Estimate.customer),
                selectinload(Estimate.building),
            )
            .where(Estimate.id == estimate.id)
        )
        res = await db.execute(stmt)
        return res.scalar_one()

    async def delete(self, db: AsyncSession, estimate: Estimate) -> None:
        """Delete estimate instance (cascade deletes associated estimate_items)."""
        await db.delete(estimate)
        await db.commit()


estimate_repository = EstimateRepository()
