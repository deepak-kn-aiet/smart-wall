import decimal
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class EstimateItemResponse(BaseModel):
    """Schema for estimate item breakdown response."""

    id: UUID
    estimate_id: UUID
    item_type: str
    description: str
    quantity: float
    unit: str
    unit_price: decimal.Decimal
    total_price: decimal.Decimal
    source_id: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
