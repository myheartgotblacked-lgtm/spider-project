from datetime import datetime
from pathlib import Path
import json


LOG_PATH = Path(__file__).resolve().parent.parent / "spider_activity.jsonl"


def write_log(message, level="INFO"):
    record = {
        "time": datetime.now().astimezone().isoformat(timespec="seconds"),
        "level": str(level).upper(),
        "message": str(message),
    }
    try:
        with LOG_PATH.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError:
        pass
    return record


def read_logs(limit=150):
    if not LOG_PATH.exists():
        return []
    try:
        lines = LOG_PATH.read_text(encoding="utf-8").splitlines()[-limit:]
        records = []
        for line in lines:
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return records
    except OSError:
        return []
