"""Application configuration."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Safety & Scope
DEFAULT_SCOPE_CIDR = os.getenv("DEFAULT_SCOPE_CIDR", "192.168.1.0/24")
USER_AGENT = "AegisRecon-Educational-Tool/1.0"

# AI (Phase 4)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
