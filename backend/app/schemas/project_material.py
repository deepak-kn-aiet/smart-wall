from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, computed_field


class ProjectMaterialCreate(BaseModel):
    """Payload to record material delivery and consumption tracking for a project."""

    material_id: UUID
    delivered_quantity: float = Field(default=0.0, ge=0.0, description="Quantity delivered to site")
    consumed_quantity: float = Field(default=0.0, ge=0.0, description="Quantity consumed on site")


class ProjectMaterialUpdate(BaseModel):
    """Payload to update material site quantities."""

    delivered_quantity: Optional[float] = Field(default=None, ge=0.0, description="Updated quantity delivered to site")
    consumed_quantity: Optional[float] = Field(default=None, ge=0.0, description="Updated quantity consumed on site")


class ProjectMaterialResponse(BaseModel):
    """Safe response schema for project material tracking."""

    id: UUID
    project_id: UUID
    material_id: UUID
    material_name: Optional[str] = None
    material_category: Optional[str] = None
    material_unit: Optional[str] = None
    delivered_quantity: float
    consumed_quantity: float
    created_at: datetime
    updated_at: datetime

    @computed_field
    def remaining_quantity(self) -> float:
        """Derived remaining quantity on site (delivered - consumed)."""
        return round(self.delivered_quantity - self.consumed_quantity, 4)

    model_config = ConfigDict(from_attributes=True)


class ProjectMaterialListResponse(BaseModel):
    """List response for project materials."""

    items: List[ProjectMaterialResponse]
    total: int
