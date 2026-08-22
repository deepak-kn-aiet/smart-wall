import math
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import LabourRateNotFoundException
from app.models.labour_rate import LabourRate
from app.repositories.labour_rate_repository import (
    LabourRateRepository,
    labour_rate_repository,
)
from app.schemas.labour_rate import LabourRateListResponse, LabourRateResponse


class LabourRateService:
    """Service encapsulating labour rate catalog read business logic."""

    def __init__(
        self, rate_repo: LabourRateRepository = labour_rate_repository
    ):
        self.rate_repo = rate_repo

    async def get_rate(
        self, db: AsyncSession, rate_id: UUID, include_inactive: bool = False
    ) -> LabourRateResponse:
        """Retrieve labour rate details by ID along with role and work_type."""
        rate = await self.rate_repo.get_by_id(
            db, rate_id, include_inactive=include_inactive
        )
        if not rate:
            raise LabourRateNotFoundException("Labour rate not found")
        return LabourRateResponse.model_validate(rate)

    async def list_rates(
        self,
        db: AsyncSession,
        labour_role_id: Optional[UUID] = None,
        work_type_id: Optional[UUID] = None,
        unit: Optional[str] = None,
        search: Optional[str] = None,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> LabourRateListResponse:
        """Retrieve paginated labour rates matching filter criteria."""
        rates, total = await self.rate_repo.list(
            db,
            labour_role_id=labour_role_id,
            work_type_id=work_type_id,
            unit=unit,
            search=search,
            include_inactive=include_inactive,
            page=page,
            limit=limit,
        )
        pages = math.ceil(total / limit) if total > 0 else 0
        items = [LabourRateResponse.model_validate(r) for r in rates]

        return LabourRateListResponse(
            items=items,
            total=total,
            page=page,
            limit=limit,
            pages=pages,
        )


labour_rate_service = LabourRateService()
