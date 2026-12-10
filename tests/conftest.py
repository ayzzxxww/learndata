"""Always use a disposable database, never the user's DATABASE_URL/.env."""
import os
import tempfile
from pathlib import Path

_test_dir = tempfile.TemporaryDirectory(prefix="learndata-tests-")
os.environ["DATABASE_URL"] = os.environ.get("TEST_DATABASE_URL", f"sqlite:///{Path(_test_dir.name) / 'test.db'}")
os.environ["LEARNDATA_SEED"] = "0"

os.environ["JWT_SECRET_KEY"] = "test-only-secret-32-bytes-minimum-never-production"

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import text
from app.database import engine
from app.models import Base


@pytest.fixture(scope="session", autouse=True)
def migrated_database():
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    command.upgrade(config, "head")
    yield
    engine.dispose()
    _test_dir.cleanup()


@pytest.fixture(autouse=True)
def clean_db(migrated_database):
    # TEST_DATABASE_URL must point to a dedicated disposable PostgreSQL database.
    with engine.begin() as connection:
        if engine.dialect.name == "postgresql":
            names = ', '.join('"' + t.name + '"' for t in Base.metadata.sorted_tables)
            connection.execute(text(f"TRUNCATE TABLE {names} RESTART IDENTITY CASCADE"))
        else:
            for table in reversed(Base.metadata.sorted_tables):
                connection.execute(table.delete())
    yield


@pytest.fixture(autouse=True)
def legacy_admin_context(request):
    if request.node.path.name == "test_auth.py":
        yield
        return
    from app.main import app
    from app.dependencies import get_current_user
    app.dependency_overrides[get_current_user] = lambda: {"id": 0, "role": "admin", "student_id": 0}
    yield
    app.dependency_overrides.pop(get_current_user, None)
