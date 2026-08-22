from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import Float, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.labour_rate import LabourRate
    from app.models.labour_role import LabourRole
    from app.models.labour_work_type import LabourWorkType
    from app.models.project import Project


class ProjectLabour(BaseModel):
    """SQLAlchemy model representing site labour requirement assignment for a project."""

    __tablename__ = "project_labours"
    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "labour_role_id",
            "work_type_id",
            "labour_rate_id",
            name="uq_project_labour",
        ),
    )

    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    labour_role_id: Mapped[UUID] = mapped_column(
        ForeignKey("labour_roles.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    work_type_id: Mapped[UUID] = mapped_column(
        ForeignKey("labour_work_types.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    labour_rate_id: Mapped[UUID] = mapped_column(
        ForeignKey("labour_rates.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    planned_quantity: Mapped[float] = mapped_column(
        Float,
        default=1.0,
        nullable=False,
    )

    # Relationships
    project: Mapped["Project"] = relationship("Project")
    labour_role: Mapped["LabourRole"] = relationship("LabourRole")
    work_type: Mapped["LabourWorkType"] = relationship("LabourWorkType")
    labour_rate: Mapped["LabourRate"] = relationship("LabourRate")
