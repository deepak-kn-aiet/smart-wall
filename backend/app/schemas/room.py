from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class RoomCreate(BaseModel):
    """Schema for creating a new room."""

    name: str = Field(..., min_length=1, max_length=255)
    length: float = Field(..., gt=0, description="Room length in linear units")
    width: float = Field(..., gt=0, description="Room width in linear units")
    height: float = Field(..., gt=0, description="Room height in linear units")

    door_count: int = Field(0, ge=0)
    window_count: int = Field(0, ge=0)

    door_area: float = Field(0.0, ge=0)
    window_area: float = Field(0.0, ge=0)

    ceiling_required: bool = Field(True)

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Room name cannot be empty or whitespace only")
        return stripped


class RoomUpdate(BaseModel):
    """Schema for updating an existing room."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    length: Optional[float] = Field(None, gt=0)
    width: Optional[float] = Field(None, gt=0)
    height: Optional[float] = Field(None, gt=0)

    door_count: Optional[int] = Field(None, ge=0)
    window_count: Optional[int] = Field(None, ge=0)

    door_area: Optional[float] = Field(None, ge=0)
    window_area: Optional[float] = Field(None, ge=0)

    ceiling_required: Optional[bool] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            stripped = v.strip()
            if not stripped:
                raise ValueError("Room name cannot be empty or whitespace only")
            return stripped
        return v


class RoomResponse(BaseModel):
    """Schema for returning room details along with dynamically calculated areas."""

    id: UUID
    building_id: UUID
    name: str
    length: float
    width: float
    height: float
    door_count: int
    window_count: int
    door_area: float
    window_area: float
    ceiling_required: bool

    # Calculated areas
    wall_area: float
    ceiling_area: float
    paintable_wall_area: float
    total_paintable_area: float

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RoomListResponse(BaseModel):
    """List response schema for building rooms."""

    items: List[RoomResponse]
    total: int
