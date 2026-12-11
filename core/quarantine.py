"""
SPIDER Quarantine.

Files are moved into data/quarantine and XOR-encoded so they cannot be
started by accident. They can be restored to the original location or
deleted for good.

Author: Arian (ArianIsHere)
"""

from datetime import datetime
import json
import os
import threading
import uuid

from core.paths import QUARANTINE_DIR, QUARANTINE_INDEX, ensure_dirs

_KEY = 0xA5
_lock = threading.Lock()


def _load():
    try:
        data = json.loads(QUARANTINE_INDEX.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def _save(entries):
    ensure_dirs()
    QUARANTINE_INDEX.write_text(json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8")


def _xor_copy(source, destination):
    table = bytes(b ^ _KEY for b in range(256))
    with open(source, "rb") as src, open(destination, "wb") as dst:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            dst.write(chunk.translate(table))


def list_entries():
    with _lock:
        return _load()


def quarantine_file(path, reason="", sha256=None):
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    ensure_dirs()
    entry_id = uuid.uuid4().hex
    stored = QUARANTINE_DIR / f"{entry_id}.spq"
    with _lock:
        _xor_copy(path, stored)
        try:
            os.remove(path)
        except OSError as exc:
            stored.unlink(missing_ok=True)
            raise OSError(f"The file is in use or protected and could not be moved: {exc}")
        entries = _load()
        entries.append({
            "id": entry_id,
            "original": os.path.abspath(path),
            "name": os.path.basename(path),
            "sha256": sha256,
            "reason": reason,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })
        _save(entries)
    return entry_id


def restore_entry(entry_id, overwrite=False):
    with _lock:
        entries = _load()
        entry = next((e for e in entries if e["id"] == entry_id), None)
        if not entry:
            raise KeyError(entry_id)
        target = entry["original"]
        if os.path.exists(target) and not overwrite:
            base, ext = os.path.splitext(target)
            target = f"{base} (restored){ext}"
        os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
        stored = QUARANTINE_DIR / f"{entry_id}.spq"
        _xor_copy(stored, target)
        stored.unlink(missing_ok=True)
        _save([e for e in entries if e["id"] != entry_id])
    return target


def delete_entry(entry_id):
    with _lock:
        entries = _load()
        (QUARANTINE_DIR / f"{entry_id}.spq").unlink(missing_ok=True)
        _save([e for e in entries if e["id"] != entry_id])
    return True
