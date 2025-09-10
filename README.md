KivyMD Alarm App
================

A modern alarm, clock, timer, and stopwatch app built with KivyMD and pyjnius. Android-ready via Buildozer.

Features (current)
- Alarms list and simple add
- Scheduler with daily or weekday repeats (basic)
- Ring screen with blocking math quiz, snooze
- Persistent JSON storage
- Android vibration stub via pyjnius

Run (Desktop/dev)
```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Build for Android with Buildozer
```bash
pip install buildozer cython==0.29.36
buildozer android debug
buildozer android deploy run logcat
```

Structure
- `app/app.py`: MDApp and root screens
- `app/services/`: storage, scheduler, android, i18n
- `app/screens/`: Alarms and Ring screens
- `app/kv/`: Kivy language layouts

Notes
- On desktop, scheduling uses a periodic poller; on Android, integrate AlarmManager via pyjnius.
- Extend RingScreen to support additional quizzes and rising volume.
