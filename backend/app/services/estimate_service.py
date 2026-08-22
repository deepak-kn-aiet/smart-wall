import math
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    BuildingNotFoundException,
    CustomerNotFoundException,
    EstimateNotFoundException,
    EstimateValidationException,
)
from app.models.estimate import Estimate, EstimateStatus
from app.repositories.building_repository import (
    BuildingRepository,
    building_repository,
)
from app.repositories.customer_repository import (
    CustomerRepository,
    customer_repository,
)
from app.repositories.estimate_repository import (
    EstimateRepository,
    estimate_repository,
)
from app.schemas.estimate import (
    EstimateCreate,
    EstimateListResponse,
    EstimateResponse,
    EstimateUpdate,
)


class EstimateService:
    """Service encapsulating estimate domain business logic and context verification."""

    def __init__(
        self,
        estimate_repo: EstimateRepository = estimate_repository,
        customer_repo: CustomerRepository = customer_repository,
        building_repo: BuildingRepository = building_repository,
    ):
        self.estimate_repo = estimate_repo
        self.customer_repo = customer_repo
        self.building_repo = building_repo

    async def create_estimate(
        self, db: AsyncSession, user_id: UUID, payload: EstimateCreate
    ) -> EstimateResponse:
        """Create a new draft estimate after verifying customer and building ownership hierarchy."""
        customer = await self.customer_repo.get_by_id(db, payload.customer_id, user_id)
        if not customer:
            raise CustomerNotFoundException("Customer not found or access denied")

        building = await self.building_repo.get_by_id(db, payload.building_id, user_id)
        if not building or building.customer_id != payload.customer_id:
            raise BuildingNotFoundException(
                "Building not found or does not belong to specified customer"
            )

        estimate_number = await self.estimate_repo.generate_estimate_number(db)

        estimate = Estimate(
            customer_id=payload.customer_id,
            building_id=payload.building_id,
            estimate_number=estimate_number,
            title=payload.title.strip(),
            notes=payload.notes.strip() if payload.notes else None,
            status=EstimateStatus.DRAFT,
        )

        created = await self.estimate_repo.create(db, estimate)
        return EstimateResponse.model_validate(created)

    async def get_estimate(
        self, db: AsyncSession, user_id: UUID, estimate_id: UUID
    ) -> EstimateResponse:
        """Retrieve estimate details, validating ownership."""
        estimate = await self.estimate_repo.get_by_id(db, estimate_id, user_id)
        if not estimate:
            raise EstimateNotFoundException("Estimate not found or access denied")
        return EstimateResponse.model_validate(estimate)

    async def list_estimates(
        self,
        db: AsyncSession,
        user_id: UUID,
        customer_id: Optional[UUID] = None,
        building_id: Optional[UUID] = None,
        status: Optional[str] = None,
        page: int = 1,
        limit: int = 20,
    ) -> EstimateListResponse:
        """List estimates owned by user matching optional filters."""
        estimates, total = await self.estimate_repo.list(
            db,
            user_id=user_id,
            customer_id=customer_id,
            building_id=building_id,
            status=status,
            page=page,
            limit=limit,
        )
        pages = math.ceil(total / limit) if total > 0 else 0
        items = [EstimateResponse.model_validate(e) for e in estimates]

        return EstimateListResponse(
            items=items,
            total=total,
            page=page,
            limit=limit,
            pages=pages,
        )

    async def update_estimate(
        self,
        db: AsyncSession,
        user_id: UUID,
        estimate_id: UUID,
        payload: EstimateUpdate,
    ) -> EstimateResponse:
        """Update draft estimate metadata."""
        estimate = await self.estimate_repo.get_by_id(db, estimate_id, user_id)
        if not estimate:
            raise EstimateNotFoundException("Estimate not found or access denied")

        if estimate.status != EstimateStatus.DRAFT:
            raise EstimateValidationException(
                "Only draft estimates can be updated"
            )

        if payload.title is not None:
            estimate.title = payload.title.strip()
        if payload.notes is not None:
            estimate.notes = payload.notes.strip() if payload.notes else None
        if payload.status is not None:
            estimate.status = payload.status

        updated = await self.estimate_repo.update(db, estimate)
        return EstimateResponse.model_validate(updated)

    async def delete_estimate(
        self, db: AsyncSession, user_id: UUID, estimate_id: UUID
    ) -> None:
        """Delete draft estimate."""
        estimate = await self.estimate_repo.get_by_id(db, estimate_id, user_id)
        if not estimate:
            raise EstimateNotFoundException("Estimate not found or access denied")

        if estimate.status != EstimateStatus.DRAFT:
            raise EstimateValidationException(
                "Only draft estimates can be deleted"
            )

        await self.estimate_repo.delete(db, estimate)


estimate_service = EstimateService()
