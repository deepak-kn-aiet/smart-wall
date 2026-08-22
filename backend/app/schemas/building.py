from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class BuildingCreate(BaseModel):
    """Schema for creating a new building."""

    customer_id: UUID
    name: str = Field(..., min_length=1, max_length=255)
    building_type: str = Field("RESIDENTIAL", max_length=50)
    number_of_floors: int = Field(1, ge=1)
    notes: Optional[str] = Field(None, max_length=2000)

    @field_validator("name", "building_type")
    @classmethod
    def validate_non_empty_str(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Field cannot be empty or whitespace only")
        return stripped


class BuildingUpdate(BaseModel):
    """Schema for updating an existing building."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    building_type: Optional[str] = Field(None, max_length=50)
    number_of_floors: Optional[int] = Field(None, ge=1)
    notes: Optional[str] = Field(None, max_length=2000)

    @field_validator("name", "building_type")
    @classmethod
    def validate_non_empty_str(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            stripped = v.strip()
            if not stripped:
                raise ValueError("Field cannot be empty or whitespace only")
            return stripped
        return v


class BuildingResponse(BaseModel):
    """Schema for returning building data."""

    id: UUID
    customer_id: UUID
    name: str
    building_type: str
    number_of_floors: int
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BuildingListResponse(BaseModel):
    """Paginated list of buildings response."""

    items: List[BuildingResponse]
    total: int
    page: int
    limit: int
    pages: int


class BuildingAreaSummaryResponse(BaseModel):
    """Building surface area aggregation summary schema."""

    building_id: UUID
    total_wall_area: float
    total_ceiling_area: float
    total_paintable_wall_area: float
    total_paintable_area: float
    room_count: int
