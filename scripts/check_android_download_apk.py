#!/usr/bin/env python3
"""Ensure the Android APK stays small and uses separately downloaded audio."""
from pathlib import Path
from zipfile import ZipFile
import sys

ROOT = Path(__file__).resolve().parents[1]
apk = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "android-app/build/outputs/apk/release/android-app-release.apk"
if not apk.is_absolute():
    apk = (Path.cwd() / apk).resolve()
expected = {
    "assets/index.html": ROOT / "index.html",
    "assets/assets/ielts45.js": ROOT / "assets/ielts45.js",
    "assets/assets/topic_learning.js": ROOT / "assets/topic_learning.js",
    "assets/assets/sentence_patterns.js": ROOT / "assets/sentence_patterns.js",  # bundled since 1.0.21
    "assets/assets/vocab60.js": ROOT / "assets/vocab60.js",
    "assets/assets/palace_scenes.js": ROOT / "assets/palace_scenes.js",  # 1.0.34 memory palace
    "assets/assets/palace_gallery.js": ROOT / "assets/palace_gallery.js",  # 1.0.44 palace tab
}
for _scene in sorted((ROOT / "assets/scenes").glob("*_bg.webp")):
    expected["assets/assets/scenes/" + _scene.name] = _scene
with ZipFile(apk) as z:
    have = {n for n in z.namelist() if n.startswith("assets/")}
    assert have == set(expected), (sorted(have - set(expected))[:5], sorted(set(expected) - have))
    for name, file in expected.items():
        assert z.read(name) == file.read_bytes(), f"Bundled file differs: {name}"
    assert z.testzip() is None
# Scene webp files ship in the APK (about 30MB). Audio stays out; a full pack is ~100MB.
assert apk.stat().st_size < 50_000_000, f"APK unexpectedly includes audio: {apk.stat().st_size} bytes"
print(f"PASS lightweight APK {apk.stat().st_size:,} bytes, complete HTML/JS, no bundled audio")
