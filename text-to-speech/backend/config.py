import os
from pathlib import Path
from dotenv import load_dotenv

BASE = Path(__file__).parent
load_dotenv(BASE.parent / ".env")

MAX_CHARS = int(os.getenv("MAX_CHARS", "500"))
ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")
RATE_LIMIT = int(os.getenv("RATE_LIMIT_PER_MINUTE", "10"))
AUDIO_DIR = BASE / "generated_audio"
AUDIO_DIR.mkdir(exist_ok=True)
