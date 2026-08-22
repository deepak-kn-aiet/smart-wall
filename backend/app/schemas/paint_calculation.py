import decimal
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.paint_pack import PaintPackResponse


class PaintCalculationRequest(BaseModel):
    """Schema for requesting paint quantity and cost calculation for an estimate."""

    paint_product_id: UUID
    coats: int = Field(2, gt=0, description="Number of paint coats (must be > 0)")
    wastage_percentage: float = Field(
        10.0, ge=0.0, le=100.0, description="Wastage allowance percentage (0 to 100%)"
    )
    include_ceilings: bool = Field(
        False, description="Whether to include ceiling area in paint calculation"
    )


class PaintCalculationResponse(BaseModel):
    """Schema for paint calculation preview result."""

    estimate_id: UUID
    paint_product_id: UUID
    paint_product_name: str
    brand_name: str

    paintable_area_sqft: float
    coverage_sqft_per_litre: float
    coats: int
    wastage_percentage: float

    base_quantity_litres: float
    wastage_quantity_litres: float
    required_quantity_litres: float

    price_per_litre: decimal.Decimal
    paint_cost: decimal.Decimal

    available_packs: List[PaintPackResponse] = []

    model_config = ConfigDict(from_attributes=True)
