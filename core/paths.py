"""Common file locations used by SPIDER PROJECT.  Author: Arian"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
DATA_DIR = BASE_DIR / "data"
QUARANTINE_DIR = DATA_DIR / "quarantine"

LOG_PATH = DATA_DIR / "spider_activity.jsonl"
SETTINGS_PATH = DATA_DIR / "settings.json"
BLOCKLIST_PATH = DATA_DIR / "blocklist.txt"
QUARANTINE_INDEX = QUARANTINE_DIR / "index.json"
REPORTS_DIR = DATA_DIR / "reports"


def ensure_dirs():
    for folder in (DATA_DIR, QUARANTINE_DIR, REPORTS_DIR):
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass
