import argparse
import logging
import random
import time

import requests

import config
from db import connect

log = logging.getLogger("ingest")

RETRY_STATUSES = {429, 500, 502, 503, 504}

UPSERT = """
INSERT INTO daily_weather (city, date, temp_max_c, temp_min_c, precip_mm, wind_max_kmh, fetched_at)
VALUES (:city, :date, :tmax, :tmin, :precip, :wind, datetime('now'))
ON CONFLICT (city, date) DO UPDATE SET
    temp_max_c = excluded.temp_max_c,
    temp_min_c = excluded.temp_min_c,
    precip_mm = excluded.precip_mm,
    wind_max_kmh = excluded.wind_max_kmh,
    fetched_at = excluded.fetched_at
"""


def backoff(attempt):
    # eksponensial artim + full jitter
    return random.uniform(0, min(config.MAX_DELAY, config.BASE_DELAY * 2 ** (attempt - 1)))


def get_with_retry(session, params):
    for attempt in range(1, config.MAX_ATTEMPTS + 1):
        try:
            resp = session.get(config.SOURCE_URL, params=params, timeout=config.TIMEOUT)
        except (requests.Timeout, requests.ConnectionError) as exc:
            log.warning("xeta=%s cehd=%s", type(exc).__name__, attempt)
            wait = backoff(attempt)
        else:
            if resp.status_code == 200:
                return resp
            log.warning("status=%s cehd=%s", resp.status_code, attempt)
            if resp.status_code not in RETRY_STATUSES:
                raise RuntimeError(f"API {resp.status_code} qaytardi: {resp.text[:200]}")
            retry_after = resp.headers.get("Retry-After")
            wait = float(retry_after) if retry_after else backoff(attempt)
        if attempt == config.MAX_ATTEMPTS:
            raise RuntimeError(f"{config.MAX_ATTEMPTS} cehdden sonra alinmadi")
        time.sleep(wait)


def parse_daily(payload, slug):
    daily = payload["daily"]
    return [
        {"city": slug, "date": d, "tmax": tmax, "tmin": tmin, "precip": pr, "wind": wd}
        for d, tmax, tmin, pr, wd in zip(
            daily["time"],
            daily["temperature_2m_max"],
            daily["temperature_2m_min"],
            daily["precipitation_sum"],
            daily["wind_speed_10m_max"],
        )
    ]


def ingest(days, cities=None, session=None):
    days = max(1, min(days, config.MAX_PAST_DAYS))
    session = session or requests.Session()
    total = 0
    conn = connect()
    with conn:
        for slug in cities or config.CITIES:
            _, lat, lon = config.CITIES[slug]
            params = {
                "latitude": lat,
                "longitude": lon,
                "daily": config.DAILY_VARS,
                "timezone": config.TIMEZONE,
                "past_days": days,
                "forecast_days": 1,
            }
            rows = parse_daily(get_with_retry(session, params).json(), slug)
            conn.executemany(UPSERT, rows)
            total += len(rows)
            log.info("sheher=%s yazilan_gun=%s", slug, len(rows))
    count = conn.execute("SELECT COUNT(*) FROM daily_weather").fetchone()[0]
    log.info("INGEST_DONE upserted=%s table_rows=%s", total, count)
    return total, count


def setup_logging():
    config.LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[logging.FileHandler(config.LOG_FILE, encoding="utf-8"), logging.StreamHandler()],
    )


if __name__ == "__main__":
    setup_logging()
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=30)
    args = parser.parse_args()
    print(ingest(args.days))
