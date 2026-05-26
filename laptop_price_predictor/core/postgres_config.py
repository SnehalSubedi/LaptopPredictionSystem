from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from laptop_price_predictor.core.config import settings
from laptop_price_predictor.core.logger import logger


class Base(DeclarativeBase):
    """Declarative base for all ORM models."""


_engine = create_engine(
    settings.postgres_url,
    pool_pre_ping=True,
    future=True,
)

SessionLocal = sessionmaker(bind=_engine, autoflush=False, autocommit=False, future=True)


def get_engine():
    return _engine


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a SQLAlchemy session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables. Called once at app startup."""
    from laptop_price_predictor.models.db import (  # noqa: F401 - register models
        user as _user,
        model_version as _model_version,
    )

    Base.metadata.create_all(bind=_engine)
    logger.info("PostgreSQL tables ensured")
