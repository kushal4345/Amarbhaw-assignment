import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"

DOCUMENTS_DIR = DATA_DIR / "documents"
DPR_INCOMING_DIR = DATA_DIR / "dpr_incoming"
DPR_PROCESSED_DIR = DATA_DIR / "dpr_processed"
VECTOR_STORE_DIR = DATA_DIR / "vector_store"
SAMPLE_DATA_DIR = BASE_DIR / "sample_data"

# Ensure all data directories exist
for path in [DATA_DIR, DOCUMENTS_DIR, DPR_INCOMING_DIR, DPR_PROCESSED_DIR, VECTOR_STORE_DIR]:
    path.mkdir(parents=True, exist_ok=True)

SQLITE_PATH = DATA_DIR / "appl_offline.db"
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{SQLITE_PATH}")

# Local LLM and Embedding settings
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
DEFAULT_LLM_MODEL = os.getenv("DEFAULT_LLM_MODEL", "qwen2.5:7b")
FALLBACK_LLM_MODEL = os.getenv("FALLBACK_LLM_MODEL", "llama3.1:8b")
EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME", "BAAI/bge-small-en-v1.5")

# Watchdog thresholds
OCR_CONFIDENCE_THRESHOLD = float(os.getenv("OCR_CONFIDENCE_THRESHOLD", "0.65"))
DELAY_THRESHOLD_DAYS = int(os.getenv("DELAY_THRESHOLD_DAYS", "3"))

# LAN & Server settings
SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("SERVER_PORT", "8000"))
