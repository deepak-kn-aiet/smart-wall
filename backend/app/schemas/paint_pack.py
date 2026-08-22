import decimal
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class PaintPackResponse(BaseModel):
    """Schema for paint product pack size and price."""

    id: UUID
    paint_product_id: UUID
    pack_size_litres: float
    price: decimal.Decimal
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
