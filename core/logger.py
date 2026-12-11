"""Thread-safe JSONL activity log with size rotation.  Author: Arian"""

from datetime import datetime
import json
import threading

from core.paths import LOG_PATH, ensure_dirs

MAX_LOG_BYTES = 1024 * 1024
_lock = threading.Lock()


def _rotate():
    try:
        if LOG_PATH.exists() and LOG_PATH.stat().st_size > MAX_LOG_BYTES:
            backup = LOG_PATH.with_suffix(".jsonl.1")
            if backup.exists():
                backup.unlink()
            LOG_PATH.rename(backup)
    except OSError:
        pass


def write_log(message, level="INFO"):
    record = {
        "time": datetime.now().astimezone().isoformat(timespec="seconds"),
        "level": str(level).upper(),
        "message": str(message),
    }
    with _lock:
        ensure_dirs()
        _rotate()
        try:
            with LOG_PATH.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record, ensure_ascii=False) + "\n")
        except OSError:
            pass
    return record


def read_logs(limit=200, level=None):
    if not LOG_PATH.exists():
        return []
    with _lock:
        try:
            lines = LOG_PATH.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            return []
    records = []
    for line in lines:
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if level and record.get("level") != level:
            continue
        records.append(record)
    return records[-limit:]


def clear_logs():
    with _lock:
        try:
            LOG_PATH.write_text("", encoding="utf-8")
            return True
        except OSError:
            return False
