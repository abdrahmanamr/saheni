from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

from kivy.storage.jsonstore import JsonStore


class StorageService:
    """Persistent storage for alarms, groups, timers, settings, and more.

    Uses JsonStore for simplicity. Data layout:
    - alarms: dict keyed by alarm_id -> { ...alarm fields... }
    - groups: dict keyed by group_id -> { name, enabled, member_alarm_ids: [] }
    - settings: dict of global settings
    """

    def __init__(self, filename: str = "alarm_app_store.json"):
        self._path = os.path.join(self._get_app_dir(), filename)
        self._store = JsonStore(self._path)
        self._ensure_defaults()

    def _get_app_dir(self) -> str:
        base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
        app_dir = os.path.join(base, "kivyalarm")
        os.makedirs(app_dir, exist_ok=True)
        return app_dir

    def _ensure_defaults(self) -> None:
        if not self._store.exists("alarms"):
            self._store.put("alarms", value={})
        if not self._store.exists("groups"):
            self._store.put("groups", value={})
        if not self._store.exists("settings"):
            self._store.put("settings", value={"locale": "en", "theme": "light"})

    # Generic helpers
    def _get(self, key: str, default: Any) -> Any:
        if self._store.exists(key):
            return self._store.get(key)["value"]
        return default

    def _put(self, key: str, value: Any) -> None:
        self._store.put(key, value=value)

    # Alarms
    def list_alarms(self) -> Dict[str, Dict[str, Any]]:
        return dict(self._get("alarms", {}))

    def get_alarm(self, alarm_id: str) -> Optional[Dict[str, Any]]:
        return self.list_alarms().get(alarm_id)

    def save_alarm(self, alarm_id: str, alarm_data: Dict[str, Any]) -> None:
        alarms = self.list_alarms()
        alarms[alarm_id] = alarm_data
        self._put("alarms", alarms)

    def delete_alarm(self, alarm_id: str) -> None:
        alarms = self.list_alarms()
        if alarm_id in alarms:
            del alarms[alarm_id]
            self._put("alarms", alarms)

    # Groups
    def list_groups(self) -> Dict[str, Dict[str, Any]]:
        return dict(self._get("groups", {}))

    def save_group(self, group_id: str, group_data: Dict[str, Any]) -> None:
        groups = self.list_groups()
        groups[group_id] = group_data
        self._put("groups", groups)

    def delete_group(self, group_id: str) -> None:
        groups = self.list_groups()
        if group_id in groups:
            del groups[group_id]
            self._put("groups", groups)

    # Settings
    def get_settings(self) -> Dict[str, Any]:
        return dict(self._get("settings", {}))

    def save_settings(self, settings: Dict[str, Any]) -> None:
        self._put("settings", settings)

