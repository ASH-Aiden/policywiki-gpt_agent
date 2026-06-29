"""
Policy Intelligence

Application Settings
"""

from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()


class Settings:

    PROJECT_ROOT = Path(__file__).resolve().parents[2]

    DATA_DIR = PROJECT_ROOT / "data"

    RAW_DIR = DATA_DIR / "raw"

    DATABASE_DIR = DATA_DIR / "database"

    LOG_DIR = PROJECT_ROOT / "logs"

    CONFIG_DIR = PROJECT_ROOT / "config"

    VAULT_DIR = PROJECT_ROOT / "vault"

    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

    OPENAI_MODEL = os.getenv(
        "OPENAI_MODEL",
        "gpt-5.5"
    )

    REQUEST_TIMEOUT = 60

    RETRY = 3


settings = Settings()
