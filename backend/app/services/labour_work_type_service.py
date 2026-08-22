import math
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import LabourWorkTypeNotFoundException
from app.models.labour_work_type import LabourWorkType
from app.repositories.labour_work_type_repository import (
    LabourWorkTypeRepository,
    labour_work_type_repository,
)
from app.schemas.labour_work_type import (
    LabourWorkTypeListResponse,
    LabourWorkTypeResponse,
)


class LabourWorkTypeService:
    """Service encapsulating labour work type catalog read business logic."""

    def __init__(
        self, work_type_repo: LabourWorkTypeRepository = labour_work_type_repository
    ):
        self.work_type_repo = work_type_repo

    async def get_work_type(
        self, db: AsyncSession, work_type_id: UUID, include_inactive: bool = False
    ) -> LabourWorkType:
        """Retrieve labour work type by ID."""
        work_type = await self.work_type_repo.get_by_id(
            db, work_type_id, include_inactive=include_inactive
        )
        if not work_type:
            raise LabourWorkTypeNotFoundException("Labour work type not found")
        return work_type

    async def list_work_types(
        self,
        db: AsyncSession,
        search: Optional[str] = None,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> LabourWorkTypeListResponse:
        """Retrieve paginated list of labour work types."""
        work_types, total = await self.work_type_repo.list(
            db,
            search=search,
            include_inactive=include_inactive,
            page=page,
            limit=limit,
        )
        pages = math.ceil(total / limit) if total > 0 else 0
        items = [LabourWorkTypeResponse.model_validate(w) for w in work_types]

        return LabourWorkTypeListResponse(
            items=items,
            total=total,
            page=page,
            limit=limit,
            pages=pages,
        )


labour_work_type_service = LabourWorkTypeService()
