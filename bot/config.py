import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

MIDJOURNEY_API_KEY = os.getenv("MIDJOURNEY_API_KEY")
FLUX_API_KEY = os.getenv("FLUX_API_KEY")
REPLICATE_API_KEY = os.getenv("REPLICATE_API_KEY")
VEO_API_KEY = os.getenv("VEO_API_KEY")
KLING_API_KEY = os.getenv("KLING_API_KEY")
HAILUO_API_KEY = os.getenv("HAILUO_API_KEY")
PIKA_API_KEY = os.getenv("PIKA_API_KEY")
SUNO_API_KEY = os.getenv("SUNO_API_KEY")

ADMIN_USER_IDS = [int(x) for x in os.getenv("ADMIN_USER_IDS", "").split(",") if x.strip()]

FREE_TIER_LIMITS = {
    "text": {"daily": 10, "models": ["gpt-4o-mini", "gemini-2.5-flash"]},
    "image": {"daily": 3, "models": ["flux", "stable-diffusion"]},
    "video": {"daily": 0, "models": []},
    "audio": {"daily": 0, "models": []}
}

BASIC_TIER_LIMITS = {
    "text": {"monthly": 1000},
    "image": {"monthly": 100},
    "video": {"monthly": 20},
    "audio": {"monthly": 50}
}

ADVANCED_TIER_LIMITS = {
    "text": {"monthly": 5000},
    "image": {"monthly": 500},
    "video": {"monthly": 100},
    "audio": {"monthly": 200}
}

SUBSCRIPTION_PRICES = {
    "basic": {"amount": 990, "currency": "RUB"},
    "advanced": {"amount": 2990, "currency": "RUB"}
}
