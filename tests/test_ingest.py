import ingest
from db import connect

PAYLOAD = {
    "daily": {
        "time": ["2026-12-17", "2026-12-18"],
        "temperature_2m_max": [8.1, 9.4],
        "temperature_2m_min": [2.0, None],
        "precipitation_sum": [0.0, 1.2],
        "wind_speed_10m_max": [15.3, 18.0],
    }
}


class FakeResp:
    def __init__(self, status, headers=None, body=None):
        self.status_code, self.headers, self._body, self.text = status, headers or {}, body, ""

    def json(self):
        return self._body


class FakeSession:
    def __init__(self, statuses):
        self.statuses = list(statuses)
        self.calls = 0

    def get(self, url, params=None, timeout=None):
        self.calls += 1
        status = self.statuses.pop(0) if self.statuses else 200
        headers = {"Retry-After": "0"} if status == 429 else {}
        return FakeResp(status, headers, PAYLOAD if status == 200 else None)


def test_retries_on_429_and_503_then_succeeds(db_path, monkeypatch):
    monkeypatch.setattr(ingest.time, "sleep", lambda s: None)
    session = FakeSession([429, 503])
    total, count = ingest.ingest(2, cities=["baku"], session=session)
    assert session.calls == 3 and total == 2


def test_ingest_is_idempotent(db_path, monkeypatch):
    monkeypatch.setattr(ingest.time, "sleep", lambda s: None)
    _, after_first = ingest.ingest(2, cities=["baku"], session=FakeSession([]))
    _, after_second = ingest.ingest(2, cities=["baku"], session=FakeSession([]))
    assert after_first == after_second == 22


def test_gives_up_on_non_retryable_status(db_path, monkeypatch):
    monkeypatch.setattr(ingest.time, "sleep", lambda s: None)
    import pytest

    with pytest.raises(RuntimeError):
        ingest.ingest(2, cities=["baku"], session=FakeSession([400]))
