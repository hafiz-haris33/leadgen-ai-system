"""
Central configuration. All values are pulled from environment variables (.env).
Every agent imports `settings` from here instead of reading os.environ directly.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
import os

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Supabase / Postgres
    SUPABASE_URL: str = ""
    SUPABASE_ANON_KEY: str = ""
    SUPABASE_DB_URL: str = ""

    # LLM
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    # Scraping / enrichment
    GOOGLE_PLACES_API_KEY: str = ""
    HUNTER_API_KEY: str = ""

    # Email sending
    GMAIL_ADDRESS: str = ""
    GMAIL_APP_PASSWORD: str = ""

    TEST_RECEIVER_EMAIL: str = os.getenv("TEST_RECEIVER_EMAIL", "")

    # Pipeline tuning
    SCRAPE_TARGET_COUNT: int = 900
    DB_BATCH_SIZE: int = 20
    QA_SCORE_THRESHOLD: int = 90
    QA_MAX_REWRITES: int = 3
    CSV_PATH: str = "data/leads.csv"


settings = Settings()
