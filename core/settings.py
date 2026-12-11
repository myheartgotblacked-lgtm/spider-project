"""Persistent user settings stored in data/settings.json.  Author: Arian"""

import json

from core.paths import SETTINGS_PATH, ensure_dirs

DEFAULTS = {
    "downloads_guard": True,
    "notifications": True,
    "close_to_tray": True,
    "animations": True,
    "max_analyze_mb": 100,
    "skip_hidden_folders": True,
}


class Settings:
    def __init__(self):
        self.data = dict(DEFAULTS)
        self.load()

    def load(self):
        try:
            stored = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
            if isinstance(stored, dict):
                self.data.update({k: v for k, v in stored.items() if k in DEFAULTS})
        except (OSError, ValueError):
            pass

    def save(self):
        ensure_dirs()
        try:
            SETTINGS_PATH.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        except OSError:
            pass

    def get(self, key):
        return self.data.get(key, DEFAULTS.get(key))

    def set(self, key, value):
        self.data[key] = value
        self.save()


settings = Settings()
