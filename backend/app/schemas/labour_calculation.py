import decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class LabourCalculationRequest(BaseModel):
    """Schema for requesting labour quantity and cost calculation for an estimate."""

    labour_rate_id: UUID
    area_scope: Optional[str] = Field(
        "TOTAL_PAINTABLE_AREA",
        description="Surface area scope: WALLS, CEILINGS, or TOTAL_PAINTABLE_AREA",
    )
    coats: Optional[int] = Field(
        None, gt=0, description="Number of coats for PER_SQFT_PER_COAT rate"
    )
    labour_days: Optional[float] = Field(
        None, gt=0.0, description="Labour days required for PER_DAY rate"
    )
    labour_hours: Optional[float] = Field(
        None, gt=0.0, description="Labour hours required for PER_HOUR rate"
    )


class LabourCalculationResponse(BaseModel):
    """Schema for labour calculation preview result."""

    estimate_id: UUID
    labour_rate_id: UUID

    labour_role_id: UUID
    labour_role_name: str

    work_type_id: UUID
    work_type_name: str

    rate: decimal.Decimal
    unit: str

    area_sqft: Optional[float] = None
    room_count: Optional[int] = None
    coats: Optional[int] = None
    labour_days: Optional[float] = None
    labour_hours: Optional[float] = None

    labour_quantity: float
    labour_cost: decimal.Decimal

    model_config = ConfigDict(from_attributes=True)
