import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base


class ProjectWorker(Base):
  __tablename__ = "project_workers"

  id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
  project_id = Column(
      UUID(as_uuid=True),
      ForeignKey("projects.id", ondelete="CASCADE"),
      nullable=False,
      index=True,
  )
  labour_role_id = Column(
      UUID(as_uuid=True),
      ForeignKey("labour_roles.id", ondelete="RESTRICT"),
      nullable=False,
      index=True,
  )
  name = Column(String(255), nullable=False)
  phone = Column(String(30), nullable=False)
  created_at = Column(
      DateTime(timezone=True), server_default=func.now(), nullable=False
  )
  updated_at = Column(
      DateTime(timezone=True),
      server_default=func.now(),
      onupdate=func.now(),
      nullable=False,
  )

  # Relationships
  project = relationship("Project", back_populates="workers")
  labour_role = relationship("LabourRole")
