from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.project import ProjectStatus


class ProjectCreate(BaseModel):
    """Schema for creating a project foundation instance."""

    name: str = Field(..., min_length=1, max_length=255)
    customer_id: UUID
    building_id: UUID
    quotation_id: UUID

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Project name cannot be empty or whitespace only")
        return stripped


class ProjectUpdate(BaseModel):
    """Schema for updating an existing project."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            stripped = v.strip()
            if not stripped:
                raise ValueError("Project name cannot be empty or whitespace only")
            return stripped
        return v


class ProjectResponse(BaseModel):
    """Response schema for a project entity."""

    id: UUID
    name: str
    customer_id: UUID
    building_id: UUID
    quotation_id: UUID
    user_id: UUID
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProjectListResponse(BaseModel):
    """Paginated list response for projects."""

    items: List[ProjectResponse]
    total: int
    page: int
    limit: int
    pages: int
