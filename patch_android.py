#!/usr/bin/env python3
"""Дорабатывает сгенерированный Capacitor-проект android/: разрешения для будильников,
звук будильника, иконка уведомления и иконка приложения."""
import math, os, re, struct, wave

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "android", "app", "src", "main")
ROOT = os.path.normpath(ROOT)

# 1. Разрешения
mf = os.path.join(ROOT, "AndroidManifest.xml")
text = open(mf, encoding="utf-8").read()
perms = [
    '<uses-permission android:name="android.permission.POST_NOTIFICATIONS" />',
    '<uses-permission android:name="android.permission.VIBRATE" />',
    '<uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED" />',
    '<uses-permission android:name="android.permission.WAKE_LOCK" />',
    '<uses-permission android:name="android.permission.USE_EXACT_ALARM" />',
    '<uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM" android:maxSdkVersion="32" />',
    '<uses-permission android:name="android.permission.CAMERA" />',
]
add = "".join("    %s\n" % p for p in perms if p.split('"')[1] not in text)
if add:
    text = text.replace("</manifest>", add + "</manifest>")
open(mf, "w", encoding="utf-8").write(text)

# 2. Звук будильника (~12 с: серии двухтонных сигналов с паузами)
raw = os.path.join(ROOT, "res", "raw")
os.makedirs(raw, exist_ok=True)
sr = 22050
frames = bytearray()
def tone(freq, dur):
    n = int(sr * dur)
    for i in range(n):
        t = i / sr
        env = min(1.0, i / (sr * 0.01), (n - i) / (sr * 0.02))
        v = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        frames.extend(struct.pack("<h", int(v * 0.5 * env * 32767)))
def silence(dur):
    frames.extend(b"\x00\x00" * int(sr * dur))
for _ in range(6):
    for k in range(6):
        tone(1175 if k % 2 else 880, 0.17)
        silence(0.05)
    silence(0.7)
with wave.open(os.path.join(raw, "alarm.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(bytes(frames))

# 3. Иконки: колокольчик
BELL = "M12,22c1.1,0 2,-0.9 2,-2h-4c0,1.1 0.89,2 2,2zM18,16v-5c0,-3.07 -1.64,-5.64 -4.5,-6.32V4c0,-0.83 -0.67,-1.5 -1.5,-1.5s-1.5,0.67 -1.5,1.5v0.68C7.63,5.36 6,7.92 6,11v5l-2,2v1h16v-1l-2,-2z"
drawable = os.path.join(ROOT, "res", "drawable")
os.makedirs(drawable, exist_ok=True)
open(os.path.join(drawable, "ic_stat_plans.xml"), "w").write(
    '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" '
    'android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFFFF" android:pathData="%s"/></vector>' % BELL)
fg = ('<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" '
      'android:viewportWidth="108" android:viewportHeight="108"><group android:scaleX="2.2" android:scaleY="2.2" '
      'android:translateX="27.6" android:translateY="27.6"><path android:fillColor="#FFFFFFFF" android:pathData="%s"/></group></vector>' % BELL)
for d in ("drawable-v24", "drawable"):
    p = os.path.join(ROOT, "res", d, "ic_launcher_foreground.xml")
    if os.path.exists(p):
        open(p, "w").write(fg)
bg = os.path.join(ROOT, "res", "values", "ic_launcher_background.xml")
open(bg, "w").write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#2C6E5C</color>\n</resources>\n')
print("patched OK")
