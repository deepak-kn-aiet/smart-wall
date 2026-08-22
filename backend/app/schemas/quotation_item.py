import decimal
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class QuotationItemResponse(BaseModel):
    """Schema representing an item in a quotation snapshot response."""

    id: UUID
    quotation_id: UUID
    item_type: str
    source_id: Optional[UUID] = None
    description: str
    quantity: decimal.Decimal
    unit: str
    unit_price: decimal.Decimal
    total_price: decimal.Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
