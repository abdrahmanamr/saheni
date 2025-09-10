from __future__ import annotations

import uuid
from typing import Any, Dict

from kivy.properties import ObjectProperty
from kivy.uix.screenmanager import Screen
from kivy.clock import Clock

from kivymd.uix.list import OneLineAvatarIconListItem

from ..services.storage import StorageService
from ..app import AlarmApp
from ..widgets.alarm_form import AlarmFormDialog


class AlarmListItem(OneLineAvatarIconListItem):
    _alarm_id: str

    def toggle(self):
        app: AlarmApp = AlarmApp.get_running_app()  # type: ignore
        alarms = app.storage.list_alarms()
        alarm = alarms.get(self._alarm_id)
        if not alarm:
            return
        alarm["enabled"] = not alarm.get("enabled", True)
        app.storage.save_alarm(self._alarm_id, alarm)
        app.scheduler.schedule_all_enabled_alarms()

    def open_edit(self):
        app: AlarmApp = AlarmApp.get_running_app()  # type: ignore
        screen = app.root.get_screen("alarms")
        screen.edit_alarm(self._alarm_id)


class AlarmsScreen(Screen):
    def on_enter(self):
        Clock.schedule_once(lambda *_: self.refresh(), 0)

    def refresh(self):
        app: AlarmApp = AlarmApp.get_running_app()  # type: ignore
        rv = self.ids.get("rv")
        query = (self.ids.get("search").text or "").strip().lower() if self.ids.get("search") else ""
        items = list(app.storage.list_alarms().items())
        # Sort by time then tag
        items.sort(key=lambda kv: (kv[1].get('time', ''), kv[1].get('tag', '')))
        data = []
        for alarm_id, alarm in items:
            if query:
                hay = f"{alarm.get('time','')} {alarm.get('tag','')}".lower()
                if query not in hay:
                    continue
            row = {
                "text": f"{alarm.get('time', '07:00')}",
                "_alarm_id": alarm_id,
            }
            data.append(row)
        if rv:
            rv.data = data

    def add_alarm(self):
        app: AlarmApp = AlarmApp.get_running_app()  # type: ignore
        def save_cb(values):
            alarm_id = str(uuid.uuid4())
            data = {
                **values,
                "enabled": True,
                "quiz": {"type": "math", "a": 2, "b": 3},
                "auto_delete": False,
                "snooze_count": 0,
            }
            app.storage.save_alarm(alarm_id, data)
            app.scheduler.schedule_all_enabled_alarms()
            self.refresh()
            app.show_toast("Alarm saved")
        dlg = AlarmFormDialog(None, save_cb, title="Add Alarm")
        dlg.open()

    def edit_alarm(self, alarm_id: str):
        app: AlarmApp = AlarmApp.get_running_app()  # type: ignore
        alarm = app.storage.get_alarm(alarm_id)
        if not alarm:
            return
        def save_cb(values):
            data = {**alarm, **values}
            app.storage.save_alarm(alarm_id, data)
            app.scheduler.schedule_all_enabled_alarms()
            self.refresh()
            app.show_toast("Alarm updated")
        dlg = AlarmFormDialog(alarm, save_cb, title="Edit Alarm")
        dlg.open()

    def toggle_search(self):
        s = self.ids.get("search")
        if not s:
            return
        if s.height == 0:
            s.height = s.minimum_height
            s.opacity = 1
        else:
            s.text = ""
            s.height = 0
            s.opacity = 0

    def manage_groups(self):
        app: AlarmApp = AlarmApp.get_running_app()  # type: ignore
        app.show_toast("Groups UI coming soon")

