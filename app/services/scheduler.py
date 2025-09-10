from __future__ import annotations

import datetime as dt
import threading
import uuid
from typing import Callable, Dict, Any, Optional

from kivy.clock import Clock

from .storage import StorageService
from .android import AndroidIntegration


class AlarmScheduler:
    """Schedules and triggers alarms.

    Desktop/dev: uses a periodic check every 20 seconds.
    Android: integrates with AlarmManager when available.
    """

    def __init__(self, storage: StorageService, on_trigger: Callable[[str], None]):
        self.storage = storage
        self.on_trigger = on_trigger
        self.android = AndroidIntegration()
        self._periodic_event = None

    def initialize(self):
        # On Android, we may want to set up channels/permissions
        self.android.initialize()

    def schedule_all_enabled_alarms(self):
        # Cancel and reschedule everything (simple approach)
        self.cancel_all()
        alarms = self.storage.list_alarms()
        for alarm_id, alarm in alarms.items():
            if alarm.get("enabled", True):
                self._schedule_alarm(alarm_id, alarm)
        # Start periodic checker for non-Android or as a fallback
        if self._periodic_event is None:
            self._periodic_event = Clock.schedule_interval(self._periodic_check, 20)

    def cancel_all(self):
        if self._periodic_event is not None:
            self._periodic_event.cancel()
            self._periodic_event = None
        self.android.cancel_all()

    def _schedule_alarm(self, alarm_id: str, alarm: Dict[str, Any]):
        """Schedule a single alarm.

        Alarm fields expected minimal:
        - time: "HH:MM"
        - days: list of weekday ints [0-6] or empty for one-shot today/tomorrow
        - enabled: bool
        - next_at: optional ISO timestamp overridden
        """
        next_time = self._compute_next_fire_time(alarm)
        if not next_time:
            return
        alarm["next_at"] = next_time.isoformat()
        self.storage.save_alarm(alarm_id, alarm)
        # Try Android exact schedule; fallback is periodic poller
        self.android.schedule_exact(alarm_id, next_time)

    def _compute_next_fire_time(self, alarm: Dict[str, Any]) -> Optional[dt.datetime]:
        now = dt.datetime.now()
        if alarm.get("next_at"):
            try:
                ts = dt.datetime.fromisoformat(alarm["next_at"])  # trust stored
                if ts > now:
                    return ts
            except Exception:
                pass
        hh, mm = [int(x) for x in alarm.get("time", "07:00").split(":", 1)]
        target_today = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
        days = alarm.get("days", [])  # empty -> daily
        if not days:
            # Daily
            return target_today if target_today > now else target_today + dt.timedelta(days=1)
        # Specific weekdays
        for i in range(8):
            t = target_today + dt.timedelta(days=i)
            if t.weekday() in days and t > now:
                return t
        return None

    def _periodic_check(self, *_):
        now = dt.datetime.now()
        alarms = self.storage.list_alarms()
        changed = False
        for alarm_id, alarm in alarms.items():
            if not alarm.get("enabled", True):
                continue
            next_at_iso = alarm.get("next_at")
            if not next_at_iso:
                continue
            try:
                next_at = dt.datetime.fromisoformat(next_at_iso)
            except Exception:
                continue
            # Trigger if within past minute
            if next_at <= now:
                self.on_trigger(alarm_id)
                # Compute following next_at
                alarm["next_at"] = None
                self._schedule_alarm(alarm_id, alarm)
                changed = True
        if changed:
            # Save updates
            for alarm_id, alarm in alarms.items():
                self.storage.save_alarm(alarm_id, alarm)

