from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.building import Building
from app.models.customer import Customer
from app.models.estimate import Estimate
from app.models.quotation import Quotation


class QuotationRepository:
    """Repository for database operations on Quotation and QuotationItem entities."""

    async def create(self, db: AsyncSession, quotation: Quotation) -> Quotation:
        """Add and commit a new quotation entity."""
        db.add(quotation)
        await db.commit()
        await db.refresh(quotation)
        return quotation

    async def get_by_id(
        self, db: AsyncSession, quotation_id: UUID, user_id: Optional[UUID] = None
    ) -> Optional[Quotation]:
        """Fetch a quotation by ID, optionally verifying user ownership."""
        stmt = (
            select(Quotation)
            .join(Estimate, Quotation.estimate_id == Estimate.id)
            .join(Building, Estimate.building_id == Building.id)
            .join(Customer, Building.customer_id == Customer.id)
            .where(Quotation.id == quotation_id)
            .options(
                selectinload(Quotation.items),
                selectinload(Quotation.estimate),
                selectinload(Quotation.customer),
            )
        )
        if user_id is not None:
            stmt = stmt.where(Customer.user_id == user_id)

        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_number(
        self, db: AsyncSession, quotation_number: str, user_id: Optional[UUID] = None
    ) -> Optional[Quotation]:
        """Fetch a quotation by quotation_number, optionally verifying user ownership."""
        stmt = (
            select(Quotation)
            .join(Estimate, Quotation.estimate_id == Estimate.id)
            .join(Building, Estimate.building_id == Building.id)
            .join(Customer, Building.customer_id == Customer.id)
            .where(Quotation.quotation_number == quotation_number)
            .options(
                selectinload(Quotation.items),
                selectinload(Quotation.estimate),
                selectinload(Quotation.customer),
            )
        )
        if user_id is not None:
            stmt = stmt.where(Customer.user_id == user_id)

        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_estimate_id(
        self, db: AsyncSession, estimate_id: UUID
    ) -> Optional[Quotation]:
        """Fetch existing quotation associated with an estimate ID."""
        stmt = (
            select(Quotation)
            .where(Quotation.estimate_id == estimate_id)
            .options(selectinload(Quotation.items))
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_user_id(
        self, db: AsyncSession, user_id: UUID, page: int = 1, limit: int = 20
    ) -> Tuple[List[Quotation], int]:
        """List quotations owned by user with pagination."""
        base_query = (
            select(Quotation)
            .join(Estimate, Quotation.estimate_id == Estimate.id)
            .join(Building, Estimate.building_id == Building.id)
            .join(Customer, Building.customer_id == Customer.id)
            .where(Customer.user_id == user_id)
        )

        count_stmt = select(func.count()).select_from(base_query.subquery())
        total = (await db.execute(count_stmt)).scalar_one()

        offset = (page - 1) * limit
        stmt = (
            base_query.options(
                selectinload(Quotation.items),
                selectinload(Quotation.estimate),
                selectinload(Quotation.customer),
            )
            .order_by(Quotation.created_at.desc())
            .offset(offset)
            .limit(limit)
        )

        result = await db.execute(stmt)
        quotations = list(result.scalars().all())
        return quotations, total


quotation_repository = QuotationRepository()
