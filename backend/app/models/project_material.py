from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import Float, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.material import Material
    from app.models.project import Project


class ProjectMaterial(BaseModel):
    """SQLAlchemy model representing material site delivery and consumption tracking for a project."""

    __tablename__ = "project_materials"
    __table_args__ = (
        UniqueConstraint("project_id", "material_id", name="uq_project_material"),
    )

    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    material_id: Mapped[UUID] = mapped_column(
        ForeignKey("materials.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    delivered_quantity: Mapped[float] = mapped_column(
        Float,
        default=0.0,
        nullable=False,
    )
    consumed_quantity: Mapped[float] = mapped_column(
        Float,
        default=0.0,
        nullable=False,
    )

    # Relationships
    project: Mapped["Project"] = relationship("Project")
    material: Mapped["Material"] = relationship("Material")
