import os
from functools import lru_cache
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config import get_settings
from app.db.models import Base

os.makedirs("data", exist_ok=True)


@lru_cache
def get_engine():
    """Return (and cache) the SQLAlchemy engine, reading config lazily."""
    url = get_settings().database_url
    return create_engine(url, connect_args={"check_same_thread": False})


def new_session():
    factory = sessionmaker(autocommit=False, autoflush=False, bind=get_engine())
    return factory()


def init_db() -> None:
    Base.metadata.create_all(bind=get_engine())


def get_db():
    db = new_session()
    try:
        yield db
    finally:
        db.close()
