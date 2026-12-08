"""SQLite connection and SQLAlchemy setup for Society Doom."""

import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    """Base class shared by all database models."""


# Keep the default local database beside this file so commands work from any directory.
DATABASE_PATH = Path(__file__).resolve().parent / "society_doom.db"


def get_database_url() -> str:
    """Use a configured database URL, defaulting to the local SQLite database."""
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        return f"sqlite:///{DATABASE_PATH.as_posix()}"
    if database_url.startswith("postgres://"):
        return "postgresql+psycopg://" + database_url.removeprefix("postgres://")
    if database_url.startswith("postgresql://"):
        return "postgresql+psycopg://" + database_url.removeprefix("postgresql://")
    return database_url


DATABASE_URL = get_database_url()
engine_options = {"connect_args": {"check_same_thread": False}} if DATABASE_URL.startswith("sqlite:") else {}
engine = create_engine(DATABASE_URL, **engine_options)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def create_tables() -> None:
    """Create any tables that do not exist yet."""
    # Import models here so SQLAlchemy knows about them before creating tables.
    from backend import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
