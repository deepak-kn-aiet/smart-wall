from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.schemas.construction_stage import ConstructionStageResponse


class ProjectProgressSummaryResponse(BaseModel):
    """Read-only summary of construction progress derived from ConstructionStage records."""

    project_id: UUID
    total_stages: int
    completed_stages: int
    current_stage: Optional[ConstructionStageResponse] = None

    model_config = ConfigDict(from_attributes=True)
