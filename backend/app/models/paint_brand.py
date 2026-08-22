from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.paint_product import PaintProduct


class PaintBrand(BaseModel):
    """SQLAlchemy model representing a global paint brand catalog entry."""

    __tablename__ = "paint_brands"

    name: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    products: Mapped[List["PaintProduct"]] = relationship(
        "PaintProduct",
        back_populates="brand",
        cascade="all, delete-orphan",
    )
