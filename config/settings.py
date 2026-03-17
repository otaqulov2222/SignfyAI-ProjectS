# Signify AI Configuration Module

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).parent.parent

# ═══════════════════════════════════════════════════════════════
# TELEGRAM BOT
# ═══════════════════════════════════════════════════════════════
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# ═══════════════════════════════════════════════════════════════
# GROQ API
# ═══════════════════════════════════════════════════════════════
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY")
GROQ_MODEL = "whisper-large-v3"
GROQ_CHAT_MODEL = "llama-3.3-70b-versatile"  # Intelligence Layer Model
GROQ_TEMPERATURE = 0.0
GROQ_PROMPTS = {
    'uz': "O'zbek tilida yozing. Kontekst: Assalomu alaykum. Ismlar: Muhammad, Abdulloh, Umar, Bilol, Ali, Usmon, Zafar, Jasur, Sanjar, Shohruh, Bobur, Ulugbek, Farrukh, Anvar, Dilshod, Eldor, Sherzod, Javohir, Shahzod, Oybek, Ilhom, Rustam, Diyor, Sardor, Bekzod, Jamshid, Aziz, Malika, Fotima, Husan, Ziyoda, Otabek, Alisher, Madina, Aziza, Rayhon, Sevara, Shahlo, Gulnoza, Nargiza, Dilnoza, Feruza, Zilola, Laylo, Munisa, Nigora, Shahzoda, Durdona, Sarvinoz, Iroda. Bugun havo qanaqa? Ishlar yaxshimi? Rahmat, hammasi yaxshi. Men O'zbekistondanman. Toshkent shahri. Ob-havo ma'lumoti. Sun'iy intellekt.",
    'ru': "Разговор на русском языке. Примеры: Привет, Как погода сегодня? Все хорошо. Спасибо. Ташкент.",
    'en': "English conversation. Examples: Hello, How is the weather today? Everything is good. Thank you. Tashkent."
}

# ═══════════════════════════════════════════════════════════════
# APPLICATION
# ═══════════════════════════════════════════════════════════════
VERSION = "2.0.0 (Professional)"
RELEASE_DATE = "Dekabr 2024"

# ═══════════════════════════════════════════════════════════════
# DIRECTORIES
# ═══════════════════════════════════════════════════════════════
TEMP_DIR = BASE_DIR / "temp_audio"
HISTORY_DIR = BASE_DIR / "user_history"
STATS_FILE = BASE_DIR / "statistics.json"

# Create directories if they don't exist
TEMP_DIR.mkdir(exist_ok=True)
HISTORY_DIR.mkdir(exist_ok=True)

# ═══════════════════════════════════════════════════════════════
# LIMITS
# ═══════════════════════════════════════════════════════════════
MAX_AUDIO_DURATION = 300  # 5 minutes
MAX_HISTORY_ITEMS = 50

# ═══════════════════════════════════════════════════════════════
# SUPPORTED LANGUAGES
# ═══════════════════════════════════════════════════════════════
SUPPORTED_LANGUAGES = {
    'uz': '🇺🇿 O\'zbek tili',
    'ru': '🇷🇺 Русский язык',
    'en': '🇬🇧 English'
}
DEFAULT_LANGUAGE = 'uz'
