from datetime import datetime
import uuid
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from app.core.config import settings
from app.core.database import check_database_connection, get_db
from app.models.base import Base, BaseModel


def test_database_config():
    """Verify database configuration loads properly from settings."""
    assert hasattr(settings, "DATABASE_URL")
    assert isinstance(settings.DATABASE_URL, str)
    assert settings.DATABASE_URL.startswith("postgresql+asyncpg://")


def test_sqlalchemy_metadata():
    """Verify Base metadata is available and instantiated."""
    assert Base.metadata is not None


def test_base_model_fields():
    """Verify BaseModel defines id, created_at, and updated_at attributes."""
    assert hasattr(BaseModel, "id")
    assert hasattr(BaseModel, "created_at")
    assert hasattr(BaseModel, "updated_at")

    # Verify annotations in abstract BaseModel
    annotations = BaseModel.__annotations__
    assert "id" in annotations
    assert "created_at" in annotations
    assert "updated_at" in annotations

    # Create dummy sub-class to verify column binding in concrete tables
    class DummyModel(BaseModel):
        __tablename__ = "dummy_test_table"

    assert DummyModel.__table__.columns["id"].name == "id"
    assert DummyModel.__table__.columns["created_at"].name == "created_at"
    assert DummyModel.__table__.columns["updated_at"].name == "updated_at"


@pytest.mark.asyncio
async def test_database_session_dependency(monkeypatch):
    """Test get_db dependency yields a valid AsyncSession using in-memory SQLite."""
    test_engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    test_sessionmaker = async_sessionmaker(bind=test_engine, class_=AsyncSession, expire_on_commit=False)

    import app.core.database as db_module
    monkeypatch.setattr(db_module, "AsyncSessionLocal", test_sessionmaker)

    sessions = []
    async for session in get_db():
        sessions.append(session)
        assert isinstance(session, AsyncSession)

    assert len(sessions) == 1
    await test_engine.dispose()


@pytest.mark.asyncio
async def test_check_database_connection_with_mock_engine(monkeypatch):
    """Test check_database_connection executing query against mock/in-memory engine."""
    test_engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    
    import app.core.database as db_module
    monkeypatch.setattr(db_module, "engine", test_engine)

    is_healthy = await check_database_connection()
    assert is_healthy is True
    await test_engine.dispose()
