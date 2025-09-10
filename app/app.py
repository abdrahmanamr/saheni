from __future__ import annotations

from typing import Optional

from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, NoTransition
from kivy.clock import Clock

from kivymd.app import MDApp
from kivymd.uix.snackbar import Snackbar

from .services.storage import StorageService
from .services.scheduler import AlarmScheduler
from .services.i18n import I18NService
from .screens.alarms import AlarmsScreen, AlarmListItem  # noqa: F401 - ensure registration
from .screens.ring import RingScreen  # noqa: F401 - ensure registration


class RootScreenManager(ScreenManager):
    pass


class AlarmApp(MDApp):
    """Main application class for the Alarm app."""

    storage: StorageService
    scheduler: AlarmScheduler
    i18n: I18NService

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = "Alarm"
        self.theme_cls.primary_palette = "Teal"
        self.theme_cls.theme_style = "Light"
        self.storage = StorageService()
        self.i18n = I18NService(self.storage)
        self.scheduler = AlarmScheduler(self.storage, self.alert_alarm)

    def build(self):
        Builder.load_file("app/kv/root.kv")
        Builder.load_file("app/kv/alarms.kv")
        Builder.load_file("app/kv/alarm_form.kv")
        Builder.load_file("app/kv/ring.kv")
        return RootScreenManager(transition=NoTransition())

    def on_start(self):
        # Initialize services and schedule existing alarms
        self.scheduler.initialize()
        self.scheduler.schedule_all_enabled_alarms()

    def show_toast(self, text: str):
        Snackbar(text=text, duration=1.2).open()

    def switch_to_ring(self, alarm_id: str):
        sm: RootScreenManager = self.root
        ring = sm.get_screen("ring")
        ring.load_alarm(alarm_id)
        sm.current = "ring"

    def alert_alarm(self, alarm_id: str):
        """Callback invoked by scheduler when an alarm should ring."""
        # Ensure we are on the main thread in Kivy
        Clock.schedule_once(lambda *_: self.switch_to_ring(alarm_id), 0)

