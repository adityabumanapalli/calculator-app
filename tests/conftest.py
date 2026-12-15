import os
import tempfile
from pathlib import Path

import pytest

# Use a throwaway SQLite database for tests (must be set before the app is imported).
_test_db_dir = tempfile.mkdtemp()
os.environ.setdefault("DATABASE_URL", f"sqlite:///{Path(_test_db_dir) / 'test.db'}")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        test_client.delete("/api/history")
        yield test_client
