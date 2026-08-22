import decimal
import enum
import uuid
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.building import Building
    from app.models.customer import Customer
    from app.models.estimate_item import EstimateItem


class EstimateStatus(str, enum.Enum):
    """Enum representing the lifecycle status of an estimate."""

    DRAFT = "DRAFT"
    FINALIZED = "FINALIZED"
    CANCELLED = "CANCELLED"


class Estimate(BaseModel):
    """SQLAlchemy model representing an estimate."""

    __tablename__ = "estimates"

    customer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("customers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    building_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("buildings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    estimate_number: Mapped[str] = mapped_column(
        String(50), unique=True, index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[EstimateStatus] = mapped_column(
        Enum(EstimateStatus, native_enum=False, length=20),
        default=EstimateStatus.DRAFT,
        nullable=False,
    )
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Basic financial structure (defaulted until calculation engine in later steps)
    subtotal: Mapped[decimal.Decimal] = mapped_column(
        Numeric(12, 2), default=decimal.Decimal("0.00"), nullable=False
    )
    discount: Mapped[decimal.Decimal] = mapped_column(
        Numeric(12, 2), default=decimal.Decimal("0.00"), nullable=False
    )
    tax: Mapped[decimal.Decimal] = mapped_column(
        Numeric(12, 2), default=decimal.Decimal("0.00"), nullable=False
    )
    total: Mapped[decimal.Decimal] = mapped_column(
        Numeric(12, 2), default=decimal.Decimal("0.00"), nullable=False
    )

    customer: Mapped["Customer"] = relationship("Customer")
    building: Mapped["Building"] = relationship("Building")
    items: Mapped[List["EstimateItem"]] = relationship(
        "EstimateItem",
        back_populates="estimate",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
