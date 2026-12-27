import os
from pathlib import Path
from dotenv import dotenv_values

ENV_PATH = Path(__file__).resolve().parents[2] / ".env"

config = {
    **dotenv_values(ENV_PATH),
    **os.environ
}

GEMINI_API_KEY = config.get("GEMINI_API_KEY")

GEMINI_MODEL = config.get(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

FALLBACK_MODELS = [
    "gemini-3.1-flash-lite",
    "gemini-3.6-flash",
    "gemini-3.5-flash"
]

MAX_TOOL_CALLS = 12
MAX_HISTORY_MESSAGES = 20
REQUEST_TIMEOUT_MS = 25000

if not GEMINI_API_KEY:
    raise RuntimeError("Gemini API key is missing")
