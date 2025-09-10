from __future__ import annotations

from typing import Dict, Any, List

from kivy.properties import DictProperty, ObjectProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.clock import Clock

from kivymd.uix.picker import MDTimePicker
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton, MDRaisedButton


WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


class AlarmFormContent(BoxLayout):
    values = DictProperty({})
    time_label = StringProperty("07:00")

    def set_values(self, data: Dict[str, Any]):
        self.values = data.copy()
        self.time_label = data.get("time", "07:00")
        self.ids.tag.text = data.get("tag", "")
        self.ids.snooze.text = str(data.get("snooze_minutes", 10))
        self.ids.max_snoozes.text = str(data.get("max_snoozes", 3))
        self.ids.auto_delete.active = bool(data.get("auto_delete", False))
        self.ids.vibrate.active = bool(data.get("vibrate", True))
        self._apply_days(data.get("days", []))

    def _apply_days(self, days: List[int]):
        for i, name in enumerate(WEEKDAYS):
            chip = self.ids.get(f"day_{i}")
            if chip:
                chip.active = i in days

    def get_days(self) -> List[int]:
        days: List[int] = []
        for i in range(7):
            chip = self.ids.get(f"day_{i}")
            if chip and chip.active:
                days.append(i)
        return days

    def open_time_picker(self):
        picker = MDTimePicker()
        def on_time(_, time):
            self.time_label = time.strftime("%H:%M")
        picker.bind(time=on_time)
        picker.open()


class AlarmFormDialog(MDDialog):
    on_save = ObjectProperty(None)
    content_cls: AlarmFormContent

    def __init__(self, initial: Dict[str, Any] | None, on_save_cb, **kwargs):
        self.on_save = on_save_cb
        super().__init__(
            type="custom",
            content_cls=AlarmFormContent(),
            buttons=[
                MDFlatButton(text="Cancel", on_release=lambda *_: self.dismiss()),
                MDRaisedButton(text="Save", on_release=lambda *_: self._save()),
            ],
            **kwargs,
        )
        Clock.schedule_once(lambda *_: self._apply_initial(initial), 0)

    def _apply_initial(self, initial: Dict[str, Any] | None):
        data = initial or {
            "time": "07:00",
            "days": [],
            "snooze_minutes": 10,
            "max_snoozes": 3,
            "tag": "",
        }
        self.content_cls.set_values(data)

    def _save(self):
        vals = self.content_cls.values.copy()
        vals["time"] = self.content_cls.time_label
        vals["tag"] = self.content_cls.ids.tag.text.strip()
        try:
            vals["snooze_minutes"] = int(self.content_cls.ids.snooze.text or 10)
        except Exception:
            vals["snooze_minutes"] = 10
        try:
            vals["max_snoozes"] = int(self.content_cls.ids.max_snoozes.text or 3)
        except Exception:
            vals["max_snoozes"] = 3
        vals["days"] = self.content_cls.get_days()
        vals["auto_delete"] = bool(self.content_cls.ids.auto_delete.active)
        vals["vibrate"] = bool(self.content_cls.ids.vibrate.active)
        if self.on_save:
            self.on_save(vals)
        self.dismiss()

