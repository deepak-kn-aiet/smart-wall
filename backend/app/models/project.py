import enum
from typing import TYPE_CHECKING, List
from uuid import UUID

from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.building import Building
    from app.models.construction_stage import ConstructionStage
    from app.models.customer import Customer
    from app.models.quotation import Quotation
    from app.models.user import User
    from app.models.project_expense import ProjectExpense
    from app.models.project_worker import ProjectWorker


class ProjectStatus(str, enum.Enum):
    PLANNING = "PLANNING"


class Project(BaseModel):
    """SQLAlchemy model representing a construction project created from an accepted quotation."""

    __tablename__ = "projects"

    name: Mapped[str] = mapped_column(String(255), nullable=False)

    customer_id: Mapped[UUID] = mapped_column(
        ForeignKey("customers.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    building_id: Mapped[UUID] = mapped_column(
        ForeignKey("buildings.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    quotation_id: Mapped[UUID] = mapped_column(
        ForeignKey("quotations.id", ondelete="RESTRICT"),
        unique=True,
        index=True,
        nullable=False,
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )

    status: Mapped[ProjectStatus] = mapped_column(
        Enum(ProjectStatus),
        default=ProjectStatus.PLANNING,
        nullable=False,
        index=True,
    )

    # Relationships
    customer: Mapped["Customer"] = relationship("Customer")
    building: Mapped["Building"] = relationship("Building")
    quotation: Mapped["Quotation"] = relationship("Quotation")
    user: Mapped["User"] = relationship("User")
    stages: Mapped[List["ConstructionStage"]] = relationship(
        "ConstructionStage",
        back_populates="project",
        cascade="all, delete-orphan",
        order_by="ConstructionStage.sequence",
    )
    expenses: Mapped[List["ProjectExpense"]] = relationship(
        "ProjectExpense",
        back_populates="project",
        cascade="all, delete-orphan",
    )
    workers: Mapped[List["ProjectWorker"]] = relationship(
        "ProjectWorker",
        back_populates="project",
        cascade="all, delete-orphan",
    )


