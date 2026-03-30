import os
from dotenv import load_dotenv

load_dotenv()

# ─── Groq (sole LLM provider) ────────────────────────────────────────────────
GROQ_API_KEY       = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL         = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# ─── Memory ──────────────────────────────────────────────────────────────────
MAX_HISTORY_TURNS  = int(os.getenv("MAX_HISTORY_TURNS", "10"))

# ─── Vector Store ─────────────────────────────────────────────────────────────
CHROMA_PATH        = os.getenv("CHROMA_PATH", "chroma_db")
CHROMA_COLLECTION  = os.getenv("CHROMA_COLLECTION", "assistant_docs")

# ─── Voice ────────────────────────────────────────────────────────────────────
TTS_RATE           = int(os.getenv("TTS_RATE", "170"))
TTS_VOICE          = os.getenv("TTS_VOICE", "")
SPEECH_LANGUAGE    = os.getenv("SPEECH_LANGUAGE", "en-in")

# ─── Logging ──────────────────────────────────────────────────────────────────
LOG_LEVEL          = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE           = os.getenv("LOG_FILE", "logs/assistant.log")

# ─── Database ─────────────────────────────────────────────────────────────────
DATABASE_URL       = os.getenv("DATABASE_URL", "sqlite:///./cerebro.db")
DEFAULT_SUBJECT    = os.getenv("DEFAULT_SUBJECT", "High School Physics")
