from __future__ import annotations

from typing import Dict, Any

from kivy.uix.screenmanager import Screen
from kivy.clock import Clock

from ..app import AlarmApp
from ..services.android import AndroidIntegration


class RingScreen(Screen):
    current_alarm_id: str | None = None
    vibrate_event = None

    def load_alarm(self, alarm_id: str):
        self.current_alarm_id = alarm_id
        app: AlarmApp = AlarmApp.get_running_app()  # type: ignore
        alarm = app.storage.list_alarms().get(alarm_id)
        if not alarm:
            return
        quiz = alarm.get("quiz", {"type": "math", "a": 2, "b": 3})
        self.ids.quiz.hint_text = f"{quiz.get('a', 2)} + {quiz.get('b', 3)} = ?"
        # start vibration and maybe rising volume stub
        self._start_vibration_loop()

    def _start_vibration_loop(self):
        android = AndroidIntegration()
        def vibrate(_dt):
            android.start_vibration()
        self.vibrate_event = Clock.schedule_interval(vibrate, 1.5)

    def _stop_vibration_loop(self):
        if self.vibrate_event is not None:
            self.vibrate_event.cancel()
            self.vibrate_event = None

    def snooze(self):
        app: AlarmApp = AlarmApp.get_running_app()  # type: ignore
        if not self.current_alarm_id:
            return
        alarms = app.storage.list_alarms()
        alarm = alarms.get(self.current_alarm_id)
        if not alarm:
            return
        # Enforce max snoozes
        snooze_count = int(alarm.get("snooze_count", 0))
        max_snoozes = int(alarm.get("max_snoozes", 3))
        if snooze_count >= max_snoozes:
            app.show_toast("Max snoozes reached")
            return
        minutes = int(alarm.get("snooze_minutes", 10))
        from datetime import datetime, timedelta
        next_at = (datetime.now() + timedelta(minutes=minutes)).isoformat()
        alarm["next_at"] = next_at
        alarm["snooze_count"] = snooze_count + 1
        app.storage.save_alarm(self.current_alarm_id, alarm)
        app.scheduler.schedule_all_enabled_alarms()
        self._dismiss_to_list()

    def try_dismiss(self):
        app: AlarmApp = AlarmApp.get_running_app()  # type: ignore
        if not self.current_alarm_id:
            return
        alarms = app.storage.list_alarms()
        alarm = alarms.get(self.current_alarm_id)
        if not alarm:
            return
        quiz = alarm.get("quiz", {"type": "math", "a": 2, "b": 3})
        a = int(quiz.get("a", 2))
        b = int(quiz.get("b", 3))
        try:
            ans = int(self.ids.quiz.text.strip())
        except Exception:
            app.show_toast("Invalid answer")
            return
        if ans != a + b:
            app.show_toast("Wrong answer")
            return
        # Correct -> dismiss
        alarm["next_at"] = None
        alarm["snooze_count"] = 0
        # If one-shot: disable; if daily: compute next at by scheduler
        if bool(alarm.get("auto_delete", False)):
            app.storage.delete_alarm(self.current_alarm_id)
        else:
            app.storage.save_alarm(self.current_alarm_id, alarm)
        app.scheduler.schedule_all_enabled_alarms()
        self._dismiss_to_list()

    def _dismiss_to_list(self):
        self._stop_vibration_loop()
        app: AlarmApp = AlarmApp.get_running_app()  # type: ignore
        app.root.current = "alarms"

