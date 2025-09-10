[app]
title = KivyMD Alarm
package.name = kivyalarm
package.domain = org.example
source.dir = .
source.include_exts = py,kv,png,jpg,atlas
version = 0.1
requirements = python3,kivy==2.3.0,kivymd==1.2.0,pyjnius,hostpython3,openssl,pytz,python-dateutil
orientation = sensor
fullscreen = 0
android.permissions = WAKE_LOCK,VIBRATE,SCHEDULE_EXACT_ALARM,USE_EXACT_ALARM,FOREGROUND_SERVICE,POST_NOTIFICATIONS
android.minapi = 27
android.sdk = 34
android.ndk = 25b
android.archs = armeabi-v7a, arm64-v8a
android.logcat_filters = *:S python:D

[buildozer]
log_level = 2
warn_on_root = 0

