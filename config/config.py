import os

BASE_URL = os.getenv("BASE_URL", "https://www.automationexercise.com")
DEFAULT_TIMEOUT_MS = int(os.getenv("DEFAULT_TIMEOUT_MS", "10000"))
