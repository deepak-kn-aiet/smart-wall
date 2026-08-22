import enum
from datetime import date, datetime
from typing import TYPE_CHECKING, List, Optional
from uuid import UUID

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.customer import Customer
    from app.models.estimate import Estimate
    from app.models.quotation_item import QuotationItem
    from app.models.quotation_status_history import QuotationStatusHistory


class QuotationStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    ISSUED = "ISSUED"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"
    CANCELLED = "CANCELLED"


class Quotation(BaseModel):
    """SQLAlchemy model representing a formal quotation snapshot created from a finalized estimate."""

    __tablename__ = "quotations"

    quotation_number: Mapped[str] = mapped_column(
        String(50), unique=True, index=True, nullable=False
    )
    estimate_id: Mapped[UUID] = mapped_column(
        ForeignKey("estimates.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    customer_id: Mapped[UUID] = mapped_column(
        ForeignKey("customers.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )

    parent_quotation_id: Mapped[Optional[UUID]] = mapped_column(
        ForeignKey("quotations.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    revision_number: Mapped[int] = mapped_column(
        Integer, default=1, nullable=False
    )

    status: Mapped[QuotationStatus] = mapped_column(
        Enum(QuotationStatus),
        default=QuotationStatus.DRAFT,
        nullable=False,
        index=True,
    )

    issue_date: Mapped[date] = mapped_column(Date, nullable=False)
    valid_until: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    subtotal: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    discount_percentage: Mapped[float] = mapped_column(
        Numeric(5, 2), default=0.00, nullable=False
    )
    discount_amount: Mapped[float] = mapped_column(
        Numeric(12, 2), default=0.00, nullable=False
    )
    tax_percentage: Mapped[float] = mapped_column(
        Numeric(5, 2), default=0.00, nullable=False
    )
    tax_amount: Mapped[float] = mapped_column(
        Numeric(12, 2), default=0.00, nullable=False
    )
    final_total: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)

    # Workflow timestamps
    issued_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    accepted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    rejected_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    cancelled_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    expired_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Customer snapshot details
    customer_name_snapshot: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    customer_email_snapshot: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    customer_phone_snapshot: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True
    )
    customer_address_snapshot: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )

    # Building snapshot details
    building_name_snapshot: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )

    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    estimate: Mapped["Estimate"] = relationship("Estimate", lazy="selectin")
    customer: Mapped["Customer"] = relationship("Customer", lazy="selectin")
    parent_quotation: Mapped[Optional["Quotation"]] = relationship(
        "Quotation", remote_side="[Quotation.id]", lazy="selectin"
    )
    items: Mapped[List["QuotationItem"]] = relationship(
        "QuotationItem",
        back_populates="quotation",
        cascade="all, delete-orphan",
        order_by="QuotationItem.created_at",
        lazy="selectin",
    )
    status_history: Mapped[List["QuotationStatusHistory"]] = relationship(
        "QuotationStatusHistory",
        back_populates="quotation",
        cascade="all, delete-orphan",
        order_by="QuotationStatusHistory.changed_at",
        lazy="selectin",
    )
