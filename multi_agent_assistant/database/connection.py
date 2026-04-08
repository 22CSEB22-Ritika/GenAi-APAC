"""
Database connection and session management.
Supports both sync and async operations.
"""
import logging
from contextlib import contextmanager, asynccontextmanager
from typing import Generator, AsyncGenerator

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, Session

from config.settings import settings
from .models import Base

logger = logging.getLogger(__name__)


# ============================================================================
# Sync Database (for simple operations and ADK tools)
# ============================================================================

def get_sync_engine():
    """Create synchronous database engine."""
    # Convert async URL to sync if needed
    db_url = settings.database_url
    if db_url.startswith("sqlite"):
        # SQLite works the same for sync
        db_url = db_url.replace("sqlite+aiosqlite", "sqlite")
    elif "asyncpg" in db_url:
        db_url = db_url.replace("asyncpg", "psycopg2")
    
    return create_engine(
        db_url,
        echo=settings.debug,
        pool_pre_ping=True
    )


# Create sync engine and session factory
sync_engine = get_sync_engine()
SyncSessionLocal = sessionmaker(
    bind=sync_engine,
    class_=Session,
    autocommit=False,
    autoflush=False
)


@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """Get a synchronous database session."""
    session = SyncSessionLocal()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        logger.error(f"Database error: {e}")
        raise
    finally:
        session.close()


def get_db():
    """Dependency for FastAPI - returns sync session."""
    session = SyncSessionLocal()
    try:
        yield session
    finally:
        session.close()


# ============================================================================
# Async Database (for API server)
# ============================================================================

def get_async_engine():
    """Create asynchronous database engine."""
    db_url = settings.database_url
    
    # Convert sync URL to async if needed
    if db_url.startswith("sqlite:///"):
        db_url = db_url.replace("sqlite:///", "sqlite+aiosqlite:///")
    elif db_url.startswith("postgresql://"):
        db_url = db_url.replace("postgresql://", "postgresql+asyncpg://")
    
    return create_async_engine(
        db_url,
        echo=settings.debug,
        pool_pre_ping=True
    )


# Create async engine and session factory
async_engine = get_async_engine()
AsyncSessionLocal = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)


@asynccontextmanager
async def get_async_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Get an asynchronous database session."""
    session = AsyncSessionLocal()
    try:
        yield session
        await session.commit()
    except Exception as e:
        await session.rollback()
        logger.error(f"Database error: {e}")
        raise
    finally:
        await session.close()


async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for FastAPI - returns async session."""
    async with AsyncSessionLocal() as session:
        yield session


# ============================================================================
# Database Initialization
# ============================================================================

def init_db():
    """Initialize the database - create all tables."""
    logger.info("Initializing database...")
    settings.ensure_directories()
    Base.metadata.create_all(bind=sync_engine)
    logger.info("Database initialized successfully.")


async def init_async_db():
    """Initialize the database asynchronously."""
    logger.info("Initializing database (async)...")
    settings.ensure_directories()
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialized successfully.")


def drop_all_tables():
    """Drop all tables - USE WITH CAUTION."""
    logger.warning("Dropping all database tables...")
    Base.metadata.drop_all(bind=sync_engine)
    logger.info("All tables dropped.")


# Initialize on import if needed
if __name__ == "__main__":
    init_db()
