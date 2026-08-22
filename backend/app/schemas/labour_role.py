from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class LabourRoleResponse(BaseModel):
    """Schema for labour role catalog item."""

    id: UUID
    name: str
    description: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LabourRoleListResponse(BaseModel):
    """Paginated list of labour roles."""

    items: List[LabourRoleResponse]
    total: int
    page: int
    limit: int
    pages: int
