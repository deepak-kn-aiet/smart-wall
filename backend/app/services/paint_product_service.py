import decimal
import math
from typing import List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import PaintProductNotFoundException
from app.models.paint_product import PaintProduct
from app.repositories.paint_pack_repository import (
    PaintPackRepository,
    paint_pack_repository,
)
from app.repositories.paint_product_repository import (
    PaintProductRepository,
    paint_product_repository,
)
from app.schemas.paint_pack import PaintPackResponse
from app.schemas.paint_product import (
    PaintProductListResponse,
    PaintProductResponse,
)


class PaintProductService:
    """Service encapsulating paint product catalog read business logic."""

    def __init__(
        self,
        product_repo: PaintProductRepository = paint_product_repository,
        pack_repo: PaintPackRepository = paint_pack_repository,
    ):
        self.product_repo = product_repo
        self.pack_repo = pack_repo

    async def get_product(
        self, db: AsyncSession, product_id: UUID, include_inactive: bool = False
    ) -> PaintProductResponse:
        """Retrieve paint product details along with brand and available packs."""
        product = await self.product_repo.get_by_id(
            db, product_id, include_inactive=include_inactive
        )
        if not product:
            raise PaintProductNotFoundException("Paint product not found")
        return PaintProductResponse.model_validate(product)

    async def list_products(
        self,
        db: AsyncSession,
        brand_id: Optional[UUID] = None,
        paint_type: Optional[str] = None,
        finish: Optional[str] = None,
        search: Optional[str] = None,
        min_price: Optional[decimal.Decimal] = None,
        max_price: Optional[decimal.Decimal] = None,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> PaintProductListResponse:
        """Retrieve paginated paint product catalog items matching filter criteria."""
        products, total = await self.product_repo.list(
            db,
            brand_id=brand_id,
            paint_type=paint_type,
            finish=finish,
            search=search,
            min_price=min_price,
            max_price=max_price,
            include_inactive=include_inactive,
            page=page,
            limit=limit,
        )
        pages = math.ceil(total / limit) if total > 0 else 0
        items = [PaintProductResponse.model_validate(p) for p in products]

        return PaintProductListResponse(
            items=items,
            total=total,
            page=page,
            limit=limit,
            pages=pages,
        )

    async def get_product_packs(
        self, db: AsyncSession, product_id: UUID, include_inactive: bool = False
    ) -> List[PaintPackResponse]:
        """Retrieve pack size choices for a given paint product."""
        product = await self.get_product(
            db, product_id, include_inactive=include_inactive
        )
        packs = await self.pack_repo.list_by_product(
            db, product_id, include_inactive=include_inactive
        )
        return [PaintPackResponse.model_validate(p) for p in packs]


paint_product_service = PaintProductService()
