from __future__ import annotations

from typing import Dict

from kivy.properties import StringProperty

from .storage import StorageService


STRINGS: Dict[str, Dict[str, str]] = {
    "en": {
        "alarms": "Alarms",
        "add_alarm": "Add Alarm",
        "ringing": "Ringing",
        "dismiss": "Dismiss",
        "snooze": "Snooze",
        "math_quiz": "Solve to stop",
    }
}


class I18NService:
    def __init__(self, storage: StorageService):
        self.storage = storage
        self.current_locale = storage.get_settings().get("locale", "en")

    def t(self, key: str) -> str:
        return STRINGS.get(self.current_locale, STRINGS["en"]).get(key, key)

