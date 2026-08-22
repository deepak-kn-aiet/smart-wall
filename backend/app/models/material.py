import decimal
from typing import Optional

from sqlalchemy import Boolean, Float, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class Material(BaseModel):
    """SQLAlchemy model representing a global material catalog entry."""

    __tablename__ = "materials"

    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    unit: Mapped[str] = mapped_column(String(50), nullable=False)

    consumption_rate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    consumption_unit: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    price: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
