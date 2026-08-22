from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ProjectWorkerBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    phone: str = Field(..., min_length=1, max_length=30)
    labour_role_id: UUID


class ProjectWorkerCreate(ProjectWorkerBase):
    pass


class ProjectWorkerUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    phone: Optional[str] = Field(None, min_length=1, max_length=30)
    labour_role_id: Optional[UUID] = None


class ProjectWorkerResponse(ProjectWorkerBase):
    id: UUID
    project_id: UUID
    role_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProjectWorkerListResponse(BaseModel):
    items: List[ProjectWorkerResponse]
    total: int
