# config.py

JARVIS_NAME = "Jarvis"

# Аудио
SAMPLE_RATE = 44100
RECORD_SECONDS = 3
MIC_DEVICE = 6

# Пути
OWNER_VOICE_PATH = "data/owner_voice.wav"

# Голосовая проверка
VOICE_THRESHOLD = 0.40
VOICE_VERIFICATION_ENABLED = True
MAX_FAILED_VERIFICATIONS = 3

# Погода (OpenWeatherMap API)
WEATHER_API_KEY = "твой_api_ключ_здесь"
WEATHER_CITY = "Tashkent"

# ═══════════════════════════════════════
# 📧 EMAIL НАСТРОЙКИ
# ═══════════════════════════════════════

# Твой email (от которого отправлять)
EMAIL_ADDRESS = "asilbektashpulatov687@gmail.com"

# Пароль приложения (не обычный пароль!)
# Для Gmail: https://myaccount.google.com/apppasswords
EMAIL_PASSWORD = "zvhd rbyc lvae dubu"

# SMTP сервер
EMAIL_SMTP_SERVER = "smtp.gmail.com"  # Для Gmail
EMAIL_SMTP_PORT = 587

# Email по умолчанию (кому отправлять)
EMAIL_DEFAULT_RECIPIENT = "recipient@example.com"

# ═══════════════════════════════════════
# 📱 TELEGRAM НАСТРОЙКИ
# ═══════════════════════════════════════

# Токен бота (получи у @BotFather)
# 1. Открой @BotFather в Telegram
# 2. Напиши /newbot
# 3. Следуй инструкциям
# 4. Скопируй токен сюда
TELEGRAM_BOT_TOKEN = "8549350583:AAFjJ447AnWYoQXSGImgWq3dNqEGRQoEJbE"

# Твой Chat ID (получи у @userinfobot)
# 1. Открой @userinfobot в Telegram
# 2. Напиши /start
# 3. Скопируй свой ID сюда
TELEGRAM_CHAT_ID = "5544377657"