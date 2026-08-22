import decimal
import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Float, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.estimate import Estimate


class EstimateItem(BaseModel):
    """SQLAlchemy model representing a breakdown item in an estimate."""

    __tablename__ = "estimate_items"

    estimate_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("estimates.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    item_type: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)

    quantity: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    unit: Mapped[str] = mapped_column(String(50), nullable=False)

    unit_price: Mapped[decimal.Decimal] = mapped_column(
        Numeric(12, 2), default=decimal.Decimal("0.00"), nullable=False
    )
    total_price: Mapped[decimal.Decimal] = mapped_column(
        Numeric(12, 2), default=decimal.Decimal("0.00"), nullable=False
    )

    source_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    estimate: Mapped["Estimate"] = relationship("Estimate", back_populates="items")
