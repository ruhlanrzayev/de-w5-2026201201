import sqlite3

import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS daily_weather (
    city          TEXT NOT NULL,
    date          TEXT NOT NULL,
    temp_max_c    REAL,
    temp_min_c    REAL,
    precip_mm     REAL,
    wind_max_kmh  REAL,
    fetched_at    TEXT NOT NULL,
    PRIMARY KEY (city, date)
)
"""


def connect(path=None):
    path = path or config.DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute(SCHEMA)
    return conn
