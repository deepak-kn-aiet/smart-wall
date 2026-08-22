from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr


class UserResponse(BaseModel):
    """Public user profile response schema. Excludes sensitive security data."""

    id: UUID
    name: str
    email: EmailStr
    phone: Optional[str] = None
    company_name: Optional[str] = None
    company_address: Optional[str] = None
    gst_number: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
