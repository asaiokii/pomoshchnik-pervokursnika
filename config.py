from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"
KNOWLEDGE_BASE_PATH = DATA_DIR / "knowledge_base.json"
EVENT_LOG_PATH = LOG_DIR / "events.jsonl"
