import math
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import PaintBrandNotFoundException
from app.models.paint_brand import PaintBrand
from app.repositories.paint_brand_repository import (
    PaintBrandRepository,
    paint_brand_repository,
)
from app.schemas.paint_brand import PaintBrandListResponse, PaintBrandResponse


class PaintBrandService:
    """Service encapsulating paint brand catalog read business logic."""

    def __init__(
        self, brand_repo: PaintBrandRepository = paint_brand_repository
    ):
        self.brand_repo = brand_repo

    async def get_brand(
        self, db: AsyncSession, brand_id: UUID, include_inactive: bool = False
    ) -> PaintBrand:
        """Retrieve brand by ID."""
        brand = await self.brand_repo.get_by_id(
            db, brand_id, include_inactive=include_inactive
        )
        if not brand:
            raise PaintBrandNotFoundException("Paint brand not found")
        return brand

    async def list_brands(
        self,
        db: AsyncSession,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> PaintBrandListResponse:
        """Retrieve paginated list of paint brands."""
        brands, total = await self.brand_repo.list(
            db, include_inactive=include_inactive, page=page, limit=limit
        )
        pages = math.ceil(total / limit) if total > 0 else 0
        items = [PaintBrandResponse.model_validate(b) for b in brands]

        return PaintBrandListResponse(
            items=items,
            total=total,
            page=page,
            limit=limit,
            pages=pages,
        )


paint_brand_service = PaintBrandService()
