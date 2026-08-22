import math
from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer import Customer


class CustomerRepository:
    """Repository handling database operations for Customer entity with ownership scoping."""

    async def create(self, db: AsyncSession, customer: Customer) -> Customer:
        """Persist a new Customer instance."""
        db.add(customer)
        await db.commit()
        await db.refresh(customer)
        return customer

    async def get_by_id(
        self, db: AsyncSession, customer_id: UUID, user_id: UUID
    ) -> Optional[Customer]:
        """Fetch customer strictly scoped by customer_id and user_id."""
        stmt = select(Customer).where(
            Customer.id == customer_id,
            Customer.user_id == user_id,
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_user(
        self,
        db: AsyncSession,
        user_id: UUID,
        page: int = 1,
        limit: int = 20,
        search: Optional[str] = None,
    ) -> Tuple[List[Customer], int]:
        """List customers owned by user with pagination and optional search filter."""
        base_query = select(Customer).where(Customer.user_id == user_id)
        count_query = select(func.count(Customer.id)).where(Customer.user_id == user_id)

        if search:
            search_pattern = f"%{search.strip()}%"
            search_filter = or_(
                Customer.name.ilike(search_pattern),
                Customer.phone.ilike(search_pattern),
                Customer.email.ilike(search_pattern),
            )
            base_query = base_query.where(search_filter)
            count_query = count_query.where(search_filter)

        total_res = await db.execute(count_query)
        total = total_res.scalar_one()

        offset = (page - 1) * limit
        stmt = (
            base_query.order_by(Customer.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await db.execute(stmt)
        customers = list(result.scalars().all())

        return customers, total

    async def update(self, db: AsyncSession, customer: Customer) -> Customer:
        """Update an existing customer instance."""
        await db.commit()
        await db.refresh(customer)
        return customer

    async def delete(self, db: AsyncSession, customer: Customer) -> None:
        """Delete a customer instance."""
        await db.delete(customer)
        await db.commit()


customer_repository = CustomerRepository()
