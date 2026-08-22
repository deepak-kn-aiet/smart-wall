import decimal
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.schemas.labour_role import LabourRoleResponse
from app.schemas.labour_work_type import LabourWorkTypeResponse


class LabourRateResponse(BaseModel):
    """Schema for labour rate catalog item including role and work type info."""

    id: UUID
    labour_role_id: UUID
    labour_role: Optional[LabourRoleResponse] = None
    work_type_id: UUID
    work_type: Optional[LabourWorkTypeResponse] = None
    rate: decimal.Decimal
    unit: str
    description: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LabourRateListResponse(BaseModel):
    """Paginated list of labour rates."""

    items: List[LabourRateResponse]
    total: int
    page: int
    limit: int
    pages: int
