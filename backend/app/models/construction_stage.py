import enum
from datetime import datetime
from typing import TYPE_CHECKING, Optional
from uuid import UUID

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.project import Project


class ConstructionStageType(str, enum.Enum):
    PLANNING = "PLANNING"
    SITE_PREPARATION = "SITE_PREPARATION"
    SURFACE_PRIMING = "SURFACE_PRIMING"
    FIRST_COAT = "FIRST_COAT"
    SECOND_COAT = "SECOND_COAT"
    INSPECTION = "INSPECTION"
    COMPLETED = "COMPLETED"


class ConstructionStageStatus(str, enum.Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"


class ConstructionStage(BaseModel):
    """SQLAlchemy model representing a construction stage within a project."""

    __tablename__ = "construction_stages"
    __table_args__ = (
        UniqueConstraint("project_id", "sequence", name="uq_project_stage_sequence"),
        UniqueConstraint("project_id", "stage", name="uq_project_stage_type"),
    )

    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    stage: Mapped[ConstructionStageType] = mapped_column(
        Enum(ConstructionStageType),
        nullable=False,
    )
    sequence: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    status: Mapped[ConstructionStageStatus] = mapped_column(
        Enum(ConstructionStageStatus),
        default=ConstructionStageStatus.PENDING,
        nullable=False,
        index=True,
    )
    started_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="stages")
