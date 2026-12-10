"""Engine configuration and one transaction per outer service operation."""
import os
from collections.abc import Mapping
from contextvars import ContextVar
from functools import wraps
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError
from app.core.exceptions import ConflictError
from app.models import Base

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://learndata:learndata_dev@localhost:5432/learndata")
if DATABASE_URL.startswith(("postgresql://", "postgres://")):
    DATABASE_URL = "postgresql+psycopg://" + DATABASE_URL.split("://", 1)[1]
engine = create_engine(DATABASE_URL, pool_pre_ping=True,
                       connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})
if engine.dialect.name == "sqlite":
    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
_current_session = ContextVar("learndata_session", default=None)


def session():
    current = _current_session.get()
    if current is None:
        raise RuntimeError("Repository access requires @transactional service operation")
    return current


def snapshot(value):
    if isinstance(value, Base):
        return {key: snapshot(value[key]) for key in value.keys()}
    if isinstance(value, Mapping):
        return {key: snapshot(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [snapshot(item) for item in value]
    return value


def transactional(function):
    """Nested service calls share a session; only the outer call commits.

    A PostgreSQL transaction advisory lock serializes domain operations across
    workers. Deliberately coarse for this educational project; avoids races in
    publishing, grading and attempt counting. Replace with row locks at scale.
    """
    @wraps(function)
    def wrapped(*args, **kwargs):
        if _current_session.get() is not None:
            return function(*args, **kwargs)
        try:
            with SessionLocal.begin() as current:
                token = _current_session.set(current)
                try:
                    if current.bind.dialect.name == "postgresql":
                        current.execute(text("SELECT pg_advisory_xact_lock(6012026)"))
                    result = function(*args, **kwargs)
                    current.flush()
                    result = snapshot(result)
                finally:
                    _current_session.reset(token)
            return result
        except IntegrityError as exc:
            raise ConflictError("Database constraint violated: duplicate or related record conflict") from exc
    return wrapped
