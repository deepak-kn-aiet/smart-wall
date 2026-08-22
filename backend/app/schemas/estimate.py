import decimal
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.estimate import EstimateStatus
from app.schemas.estimate_item import EstimateItemResponse


class EstimateCreate(BaseModel):
    """Schema for creating a new estimate."""

    customer_id: UUID
    building_id: UUID
    title: str = Field(..., min_length=1, max_length=255)
    notes: Optional[str] = None


class EstimateUpdate(BaseModel):
    """Schema for updating draft estimate metadata."""

    title: Optional[str] = Field(None, min_length=1, max_length=255)
    notes: Optional[str] = None
    status: Optional[EstimateStatus] = None


class EstimateResponse(BaseModel):
    """Schema for estimate response."""

    id: UUID
    customer_id: UUID
    building_id: UUID
    estimate_number: str
    title: str
    status: EstimateStatus
    notes: Optional[str] = None

    subtotal: decimal.Decimal
    discount: decimal.Decimal
    tax: decimal.Decimal
    total: decimal.Decimal

    items: List[EstimateItemResponse] = []
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EstimateListResponse(BaseModel):
    """Paginated list of estimates."""

    items: List[EstimateResponse]
    total: int
    page: int
    limit: int
    pages: int
