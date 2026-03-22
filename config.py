# config.py
import os
from pathlib import Path
from dotenv import load_dotenv

# Загружаем .env из корня проекта
load_dotenv(Path(__file__).parent / ".env")

def _require(key: str) -> str:
    """Читает переменную окружения. Предупреждает если не задана."""
    val = os.getenv(key, "")
    if not val:
        print(f"⚠️  Переменная {key} не задана в .env")
    return val

# ── Общее ────────────────────────────────────────────────
JARVIS_NAME = "Jarvis"

# ── Аудио ────────────────────────────────────────────────
SAMPLE_RATE   = 44100
RECORD_SECONDS = 3
MIC_DEVICE    = 6

# ── Пути ─────────────────────────────────────────────────
OWNER_VOICE_PATH = "data/owner_voice.wav"

# ── Голосовая проверка ───────────────────────────────────
VOICE_THRESHOLD            = 0.40
VOICE_VERIFICATION_ENABLED = True
MAX_FAILED_VERIFICATIONS   = 3

# ── Погода ───────────────────────────────────────────────
WEATHER_API_KEY = _require("WEATHER_API_KEY")
WEATHER_CITY    = os.getenv("WEATHER_CITY", "Tashkent")

# ── Email ────────────────────────────────────────────────
EMAIL_ADDRESS          = _require("EMAIL_ADDRESS")
EMAIL_PASSWORD         = _require("EMAIL_PASSWORD")
EMAIL_SMTP_SERVER      = os.getenv("EMAIL_SMTP_SERVER", "smtp.gmail.com")
EMAIL_SMTP_PORT        = int(os.getenv("EMAIL_SMTP_PORT", "587"))
EMAIL_DEFAULT_RECIPIENT = os.getenv("EMAIL_DEFAULT_RECIPIENT", "")

# ── Telegram ─────────────────────────────────────────────
TELEGRAM_BOT_TOKEN = _require("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID   = _require("TELEGRAM_CHAT_ID")
