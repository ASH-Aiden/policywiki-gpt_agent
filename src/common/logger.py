import logging
from pathlib import Path

from .settings import settings

settings.LOG_DIR.mkdir(
    parents=True,
    exist_ok=True
)

LOG_FILE = settings.LOG_DIR / "policy.log"

logging.basicConfig(

    level=logging.INFO,

    format="%(asctime)s | %(levelname)s | %(message)s",

    handlers=[

        logging.FileHandler(

            LOG_FILE,

            encoding="utf-8"

        ),

        logging.StreamHandler()

    ]

)

logger = logging.getLogger(
    "policy-intelligence"
)
