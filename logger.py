import json
from datetime import datetime

from config import EVENT_LOG_PATH, LOG_DIR


def log_event(result):
    """Хранит только технические метаданные; текст обращения не записывается."""
    LOG_DIR.mkdir(exist_ok=True)
    event = {
        "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
        "category": result["category"],
        "matched": bool(result["matched"]),
        "escalated": bool(result["escalated"]),
        "match_score": int(result["match_score"]),
        "source": result.get("source", "unknown"),
    }
    with open(EVENT_LOG_PATH, "a", encoding="utf-8") as file:
        file.write(json.dumps(event, ensure_ascii=False) + "\n")


def read_events():
    if not EVENT_LOG_PATH.exists():
        return []
    events = []
    with open(EVENT_LOG_PATH, "r", encoding="utf-8") as file:
        for line in file:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return events
