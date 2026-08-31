import os

from dotenv import load_dotenv

load_dotenv()

RAG_URL = os.getenv("RAG_URL", "").strip()
HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
DEFAULT_TIMEOUT = int(os.getenv("DEFAULT_TIMEOUT", "20000"))
DEMO_PORT = int(os.getenv("DEMO_PORT", "8765"))
