import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.environ.get("W5_DB", ROOT / "data" / "weather.sqlite"))
LOG_FILE = ROOT / "logs" / "ingest.log"

SOURCE_URL = "https://api.open-meteo.com/v1/forecast"
DAILY_VARS = "temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max"
TIMEZONE = "Asia/Baku"
MAX_PAST_DAYS = 92

# slug -> (gosterilen ad, en, uzunluq)
CITIES = {
    "baku": ("Bakı", 40.4093, 49.8671),
    "ganja": ("Gəncə", 40.6828, 46.3606),
    "sumgait": ("Sumqayıt", 40.5855, 49.6317),
    "shaki": ("Şəki", 41.1919, 47.1706),
    "lankaran": ("Lənkəran", 38.7529, 48.8475),
    "nakhchivan": ("Naxçıvan", 39.2090, 45.4122),
}

MAX_ATTEMPTS = int(os.environ.get("W5_MAX_ATTEMPTS", "5"))
BASE_DELAY = float(os.environ.get("W5_BASE_DELAY", "0.5"))
MAX_DELAY = float(os.environ.get("W5_MAX_DELAY", "8"))
TIMEOUT = (3, 15)
