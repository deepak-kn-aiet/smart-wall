from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ProjectLabourCreate(BaseModel):
    """Payload to assign a labour requirement to a project."""

    labour_role_id: UUID
    work_type_id: UUID
    labour_rate_id: UUID
    planned_quantity: float = Field(default=1.0, gt=0.0, description="Planned quantity or head count for labour assignment")


class ProjectLabourUpdate(BaseModel):
    """Payload to update project labour planned quantity."""

    planned_quantity: Optional[float] = Field(default=None, gt=0.0, description="Updated planned quantity or head count")


class ProjectLabourResponse(BaseModel):
    """Safe response schema for project labour assignment."""

    id: UUID
    project_id: UUID
    labour_role_id: UUID
    work_type_id: UUID
    labour_rate_id: UUID
    role_name: Optional[str] = None
    work_type_name: Optional[str] = None
    rate_amount: Optional[float] = None
    rate_unit: Optional[str] = None
    planned_quantity: float
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProjectLabourListResponse(BaseModel):
    """List response for project labour assignments."""

    items: List[ProjectLabourResponse]
    total: int
