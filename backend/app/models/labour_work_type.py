from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.labour_rate import LabourRate


class LabourWorkType(BaseModel):
    """SQLAlchemy model representing a global labour work type catalog entry."""

    __tablename__ = "labour_work_types"

    name: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    rates: Mapped[List["LabourRate"]] = relationship(
        "LabourRate",
        back_populates="work_type",
        cascade="all, delete-orphan",
    )
