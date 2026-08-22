import decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class MaterialCalculationRequest(BaseModel):
    """Schema for requesting material quantity and cost calculation for an estimate."""

    material_id: UUID
    area_scope: str = Field(
        "TOTAL_PAINTABLE_AREA",
        description="Surface area scope: WALLS, CEILINGS, or TOTAL_PAINTABLE_AREA",
    )


class MaterialCalculationResponse(BaseModel):
    """Schema for material calculation preview result."""

    estimate_id: UUID
    material_id: UUID
    material_name: str
    category: str

    area_sqft: float
    area_scope: str

    consumption_rate: float
    consumption_unit: str

    required_quantity: float
    unit: str

    price: decimal.Decimal
    material_cost: decimal.Decimal

    model_config = ConfigDict(from_attributes=True)
