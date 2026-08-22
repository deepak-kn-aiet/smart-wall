import uuid
from sqlalchemy import Column, String, Text, Float, Date, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base


class ProjectExpense(Base):
  __tablename__ = "project_expenses"

  id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
  project_id = Column(
      UUID(as_uuid=True),
      ForeignKey("projects.id", ondelete="CASCADE"),
      nullable=False,
      index=True,
  )
  category = Column(String(100), nullable=False)
  description = Column(Text, nullable=False)
  amount = Column(Float, nullable=False)
  expense_date = Column(Date, nullable=False)
  created_at = Column(
      DateTime(timezone=True), server_default=func.now(), nullable=False
  )
  updated_at = Column(
      DateTime(timezone=True),
      server_default=func.now(),
      onupdate=func.now(),
      nullable=False,
  )

  # Relationship
  project = relationship("Project", back_populates="expenses")
