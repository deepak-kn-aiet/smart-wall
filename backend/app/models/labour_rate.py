import decimal
import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.labour_role import LabourRole
    from app.models.labour_work_type import LabourWorkType


class LabourRate(BaseModel):
    """SQLAlchemy model representing a global labour rate catalog entry."""

    __tablename__ = "labour_rates"

    labour_role_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("labour_roles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    work_type_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("labour_work_types.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    rate: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    unit: Mapped[str] = mapped_column(String(50), default="PER_SQFT", nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    labour_role: Mapped["LabourRole"] = relationship(
        "LabourRole", back_populates="rates"
    )
    work_type: Mapped["LabourWorkType"] = relationship(
        "LabourWorkType", back_populates="rates"
    )
