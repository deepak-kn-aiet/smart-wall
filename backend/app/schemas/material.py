import decimal
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class MaterialResponse(BaseModel):
    """Schema for material catalog item."""

    id: UUID
    name: str
    category: str
    unit: str
    consumption_rate: Optional[float] = None
    consumption_unit: Optional[str] = None
    price: decimal.Decimal
    description: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MaterialListResponse(BaseModel):
    """Paginated list of materials."""

    items: List[MaterialResponse]
    total: int
    page: int
    limit: int
    pages: int
