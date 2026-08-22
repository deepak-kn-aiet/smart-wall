from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class LabourWorkTypeResponse(BaseModel):
    """Schema for labour work type catalog item."""

    id: UUID
    name: str
    description: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LabourWorkTypeListResponse(BaseModel):
    """Paginated list of labour work types."""

    items: List[LabourWorkTypeResponse]
    total: int
    page: int
    limit: int
    pages: int
