import decimal
import uuid
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, Float, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.paint_brand import PaintBrand
    from app.models.paint_pack import PaintPack


class PaintProduct(BaseModel):
    """SQLAlchemy model representing a global paint product catalog entry."""

    __tablename__ = "paint_products"

    brand_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("paint_brands.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    paint_type: Mapped[str] = mapped_column(String(50), nullable=False)
    finish: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    coverage_sqft_per_litre: Mapped[float] = mapped_column(Float, nullable=False)
    recommended_coats: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    price_per_litre: Mapped[decimal.Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    brand: Mapped["PaintBrand"] = relationship("PaintBrand", back_populates="products")
    packs: Mapped[List["PaintPack"]] = relationship(
        "PaintPack",
        back_populates="product",
        cascade="all, delete-orphan",
    )
