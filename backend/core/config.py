import os
from dotenv import load_dotenv

load_dotenv()

# --- Google APIs ---
GOOGLE_PLACES_API_KEY = os.getenv("GOOGLE_PLACES_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# --- Database ---
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///leadforge.db")

# --- Server ---
SERVER_API_KEY = os.getenv("SERVER_API_KEY", "")
JWT_SECRET = os.getenv("JWT_SECRET") or SERVER_API_KEY or "dev-insecure-change-me"
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = int(os.getenv("JWT_EXPIRE_HOURS", "168"))

# --- Email (SendGrid) ---
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY", "")
FROM_EMAIL = os.getenv("FROM_EMAIL", "kurt@leadforge.app")

# --- Scoring defaults ---
CC_VOLUME_WEIGHTS = {
    "restaurant": 0.95,
    "bar": 0.90,
    "nightclub": 0.90,
    "retail": 0.85,
    "grocery": 0.90,
    "convenience_store": 0.85,
    "medical": 0.80,
    "dental": 0.80,
    "auto_repair": 0.85,
    "salon": 0.75,
    "barber": 0.75,
    "spa": 0.80,
    "gym": 0.70,
    "hotel": 0.95,
    "lodging": 0.95,
    "ecommerce": 0.90,
    "pet_grooming": 0.70,
    "dry_cleaning": 0.65,
    "laundry": 0.65,
    "towing": 0.75,
    "event_venue": 0.85,
}
