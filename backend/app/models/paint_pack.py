import decimal
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Float, ForeignKey, Numeric
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.paint_product import PaintProduct


class PaintPack(BaseModel):
    """SQLAlchemy model representing a specific pack size and price for a paint product."""

    __tablename__ = "paint_packs"

    paint_product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("paint_products.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    pack_size_litres: Mapped[float] = mapped_column(Float, nullable=False)
    price: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    product: Mapped["PaintProduct"] = relationship(
        "PaintProduct", back_populates="packs"
    )
