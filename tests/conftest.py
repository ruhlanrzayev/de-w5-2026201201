import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import config  # noqa: E402
from api import create_app  # noqa: E402
from db import connect  # noqa: E402


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "test.sqlite"
    monkeypatch.setattr(config, "DB_PATH", path)
    with connect(path) as conn:
        for city in ("baku", "ganja"):
            for day in range(1, 11):
                conn.execute(
                    "INSERT INTO daily_weather VALUES (?, ?, ?, ?, ?, ?, datetime('now'))",
                    (city, f"2026-12-{day:02d}", 10 + day, 2 + day, 0.0 if day % 2 else 3.0, 20.0),
                )
    return path


@pytest.fixture
def client(db_path):
    return create_app(db_path).test_client()
