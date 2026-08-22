from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.construction_stage import (
    ConstructionStageStatus,
    ConstructionStageType,
)


class ConstructionStageResponse(BaseModel):
    """Safe response schema for a Construction Stage."""

    id: UUID
    project_id: UUID
    stage: ConstructionStageType
    sequence: int
    status: ConstructionStageStatus
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConstructionStageListResponse(BaseModel):
    """List response for Construction Stages belonging to a project."""

    items: List[ConstructionStageResponse]
    total: int
