import decimal
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.estimate_item import EstimateItemResponse
from app.schemas.labour_calculation import LabourCalculationRequest
from app.schemas.material_calculation import MaterialCalculationRequest
from app.schemas.paint_calculation import PaintCalculationRequest


class EstimateCalculateRequest(BaseModel):
    """Schema for requesting full estimate cost calculation and snapshot persistence."""

    paint: List[PaintCalculationRequest] = Field(
        default_factory=list, description="List of paint product calculations"
    )
    materials: List[MaterialCalculationRequest] = Field(
        default_factory=list, description="List of material calculations"
    )
    labour: List[LabourCalculationRequest] = Field(
        default_factory=list, description="List of labour calculations"
    )
    discount_percentage: float = Field(
        0.0, ge=0.0, le=100.0, description="Discount percentage (0 to 100%)"
    )
    tax_percentage: float = Field(
        0.0, ge=0.0, le=100.0, description="Tax percentage (0 to 100%)"
    )


class EstimateCalculationResponse(BaseModel):
    """Schema for complete estimate calculation result and snapshot breakdown."""

    estimate_id: UUID
    estimate_number: str
    status: str

    paint_subtotal: decimal.Decimal
    material_subtotal: decimal.Decimal
    labour_subtotal: decimal.Decimal

    subtotal: decimal.Decimal
    discount_percentage: float
    discount_amount: decimal.Decimal
    taxable_amount: decimal.Decimal
    tax_percentage: float
    tax_amount: decimal.Decimal
    final_total: decimal.Decimal

    items: List[EstimateItemResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
