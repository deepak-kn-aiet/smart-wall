from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class PaintBrandResponse(BaseModel):
    """Schema for paint brand catalog item."""

    id: UUID
    name: str
    description: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaintBrandListResponse(BaseModel):
    """Paginated list of paint brands."""

    items: List[PaintBrandResponse]
    total: int
    page: int
    limit: int
    pages: int
