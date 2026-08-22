import math
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import CustomerNotFoundException
from app.models.customer import Customer
from app.repositories.customer_repository import (
    CustomerRepository,
    customer_repository,
)
from app.schemas.customer import (
    CustomerCreate,
    CustomerListResponse,
    CustomerResponse,
    CustomerUpdate,
)


class CustomerService:
    """Service encapsulating customer management business logic with strict user ownership scoping."""

    def __init__(self, customer_repo: CustomerRepository = customer_repository):
        self.customer_repo = customer_repo

    async def create_customer(
        self, db: AsyncSession, user_id: UUID, data: CustomerCreate
    ) -> Customer:
        """Create a new customer associated with the authenticated user."""
        customer = Customer(
            user_id=user_id,
            name=data.name,
            phone=data.phone,
            email=str(data.email) if data.email else None,
            address=data.address,
            notes=data.notes,
        )
        return await self.customer_repo.create(db, customer)

    async def get_customer(
        self, db: AsyncSession, customer_id: UUID, user_id: UUID
    ) -> Customer:
        """Retrieve customer by ID, enforcing user ownership."""
        customer = await self.customer_repo.get_by_id(db, customer_id, user_id)
        if not customer:
            raise CustomerNotFoundException("Customer not found")
        return customer

    async def list_customers(
        self,
        db: AsyncSession,
        user_id: UUID,
        page: int = 1,
        limit: int = 20,
        search: Optional[str] = None,
    ) -> CustomerListResponse:
        """Retrieve paginated customer list for user with optional search."""
        customers, total = await self.customer_repo.list_by_user(
            db, user_id=user_id, page=page, limit=limit, search=search
        )
        pages = math.ceil(total / limit) if total > 0 else 0
        items = [CustomerResponse.model_validate(c) for c in customers]

        return CustomerListResponse(
            items=items,
            total=total,
            page=page,
            limit=limit,
            pages=pages,
        )

    async def update_customer(
        self,
        db: AsyncSession,
        customer_id: UUID,
        user_id: UUID,
        data: CustomerUpdate,
    ) -> Customer:
        """Update an existing customer, enforcing user ownership."""
        customer = await self.get_customer(db, customer_id, user_id)

        update_dict = data.model_dump(exclude_unset=True)
        if "email" in update_dict and update_dict["email"] is not None:
            update_dict["email"] = str(update_dict["email"])

        for field, value in update_dict.items():
            setattr(customer, field, value)

        return await self.customer_repo.update(db, customer)

    async def delete_customer(
        self, db: AsyncSession, customer_id: UUID, user_id: UUID
    ) -> None:
        """Delete customer, enforcing user ownership."""
        customer = await self.get_customer(db, customer_id, user_id)
        await self.customer_repo.delete(db, customer)


customer_service = CustomerService()
