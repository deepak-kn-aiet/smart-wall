import math
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import MaterialNotFoundException
from app.models.material import Material
from app.repositories.material_repository import (
    MaterialRepository,
    material_repository,
)
from app.schemas.material import MaterialListResponse, MaterialResponse


class MaterialService:
    """Service encapsulating material catalog read business logic."""

    def __init__(
        self, material_repo: MaterialRepository = material_repository
    ):
        self.material_repo = material_repo

    async def get_material(
        self, db: AsyncSession, material_id: UUID, include_inactive: bool = False
    ) -> Material:
        """Retrieve material by ID."""
        material = await self.material_repo.get_by_id(
            db, material_id, include_inactive=include_inactive
        )
        if not material:
            raise MaterialNotFoundException("Material not found")
        return material

    async def list_materials(
        self,
        db: AsyncSession,
        category: Optional[str] = None,
        search: Optional[str] = None,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> MaterialListResponse:
        """Retrieve paginated material catalog items matching criteria."""
        materials, total = await self.material_repo.list(
            db,
            category=category,
            search=search,
            include_inactive=include_inactive,
            page=page,
            limit=limit,
        )
        pages = math.ceil(total / limit) if total > 0 else 0
        items = [MaterialResponse.model_validate(m) for m in materials]

        return MaterialListResponse(
            items=items,
            total=total,
            page=page,
            limit=limit,
            pages=pages,
        )


material_service = MaterialService()
