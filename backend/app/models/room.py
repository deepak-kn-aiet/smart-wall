import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.building import Building


class Room(BaseModel):
    """SQLAlchemy model representing a room within a building."""

    __tablename__ = "rooms"

    building_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("buildings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    length: Mapped[float] = mapped_column(Float, nullable=False)
    width: Mapped[float] = mapped_column(Float, nullable=False)
    height: Mapped[float] = mapped_column(Float, nullable=False)

    door_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    window_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    door_area: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    window_area: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    ceiling_required: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    building: Mapped["Building"] = relationship("Building", back_populates="rooms")
