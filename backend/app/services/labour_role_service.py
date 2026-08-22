import math
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import LabourRoleNotFoundException
from app.models.labour_role import LabourRole
from app.repositories.labour_role_repository import (
    LabourRoleRepository,
    labour_role_repository,
)
from app.schemas.labour_role import LabourRoleListResponse, LabourRoleResponse


class LabourRoleService:
    """Service encapsulating labour role catalog read business logic."""

    def __init__(
        self, role_repo: LabourRoleRepository = labour_role_repository
    ):
        self.role_repo = role_repo

    async def get_role(
        self, db: AsyncSession, role_id: UUID, include_inactive: bool = False
    ) -> LabourRole:
        """Retrieve labour role by ID."""
        role = await self.role_repo.get_by_id(
            db, role_id, include_inactive=include_inactive
        )
        if not role:
            raise LabourRoleNotFoundException("Labour role not found")
        return role

    async def list_roles(
        self,
        db: AsyncSession,
        search: Optional[str] = None,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> LabourRoleListResponse:
        """Retrieve paginated list of labour roles."""
        roles, total = await self.role_repo.list(
            db,
            search=search,
            include_inactive=include_inactive,
            page=page,
            limit=limit,
        )
        pages = math.ceil(total / limit) if total > 0 else 0
        items = [LabourRoleResponse.model_validate(r) for r in roles]

        return LabourRoleListResponse(
            items=items,
            total=total,
            page=page,
            limit=limit,
            pages=pages,
        )


labour_role_service = LabourRoleService()
