from __future__ import annotations

import datetime as dt
from typing import Optional


def _is_android() -> bool:
    try:
        import jnius  # type: ignore
        return True
    except Exception:
        return False


class AndroidIntegration:
    """Android-specific integrations via pyjnius.

    All methods are safe no-ops on non-Android platforms.
    """

    def __init__(self):
        self._android = _is_android()

    def initialize(self):
        if not self._android:
            return
        # Here we could create notification channels, request exact alarm permission, etc.
        try:
            from jnius import autoclass  # type: ignore
            # Example: Notification channel setup could go here
        except Exception:
            pass

    def schedule_exact(self, alarm_id: str, when: dt.datetime):
        if not self._android:
            return
        try:
            from jnius import autoclass, cast  # type: ignore
            # Implement AlarmManager scheduling here (stubbed for brevity)
            # This would typically create a PendingIntent to a BroadcastReceiver
            # and register exact time with setExactAndAllowWhileIdle.
        except Exception:
            pass

    def cancel_all(self):
        if not self._android:
            return
        # Cancel any PendingIntents we created (out of scope in this stub)
        try:
            pass
        except Exception:
            pass

    def start_vibration(self):
        if not self._android:
            return
        try:
            from jnius import autoclass  # type: ignore
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            activity = PythonActivity.mActivity
            Context = autoclass('android.content.Context')
            vibrator = activity.getSystemService(Context.VIBRATOR_SERVICE)
            if vibrator:
                vibrator.vibrate(500)
        except Exception:
            pass

