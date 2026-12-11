"""Common file locations used by SPIDER PROJECT.  Author: Arian"""

import os
import sys
from pathlib import Path

if getattr(sys, "frozen", False):          # running as a built .exe
    BASE_DIR = Path(sys.executable).resolve().parent
    RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", BASE_DIR))
    DATA_DIR = Path(os.environ.get("LOCALAPPDATA", BASE_DIR)) / "SPIDER PROJECT"
else:                                       # running from source
    BASE_DIR = Path(__file__).resolve().parent.parent
    RESOURCE_DIR = BASE_DIR
    DATA_DIR = BASE_DIR / "data"

ASSETS_DIR = RESOURCE_DIR / "assets"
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