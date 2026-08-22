import decimal
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.schemas.paint_brand import PaintBrandResponse
from app.schemas.paint_pack import PaintPackResponse


class PaintProductResponse(BaseModel):
    """Schema for paint product catalog item with brand details and pack choices."""

    id: UUID
    brand_id: UUID
    brand: Optional[PaintBrandResponse] = None
    name: str
    paint_type: str
    finish: str
    description: Optional[str] = None
    coverage_sqft_per_litre: float
    recommended_coats: int
    price_per_litre: decimal.Decimal
    is_active: bool
    packs: List[PaintPackResponse] = []
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaintProductListResponse(BaseModel):
    """Paginated list of paint products."""

    items: List[PaintProductResponse]
    total: int
    page: int
    limit: int
    pages: int
