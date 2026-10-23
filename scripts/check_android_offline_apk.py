#!/usr/bin/env python3
"""Verify that an Android APK contains the complete offline English curriculum."""
from __future__ import annotations

import sys
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
APK = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "android-app/build/outputs/apk/release/android-app-release.apk"
if not APK.is_absolute():
    APK = (Path.cwd() / APK).resolve()

source_files = [p for p in (ROOT / "assets").rglob("*") if p.is_file()]
audio_files = [p for p in source_files if "audio" in p.relative_to(ROOT / "assets").parts]
assert len(audio_files) >= 6200, f"Unexpectedly incomplete source audio: {len(audio_files)}"
assert sum(p.suffix == ".mp3" for p in audio_files) > 2700
assert sum(p.suffix == ".m4a" for p in audio_files) > 3400
expected = {"assets/index.html": ROOT / "index.html"}
expected.update({
    "assets/assets/" + file.relative_to(ROOT / "assets").as_posix(): file
    for file in source_files
})

with ZipFile(APK) as apk:
    actual = {name for name in apk.namelist() if name.startswith("assets/")}
    missing = sorted(expected.keys() - actual)
    extra = sorted(actual - expected.keys())
    assert not missing, f"Missing {len(missing)} packaged assets: {missing[:5]}"
    assert not extra, f"Unexpected Android assets: {extra[:5]}"
    for name, file in expected.items():
        assert apk.read(name) == file.read_bytes(), f"Packaged asset differs from source: {name}"
    assert apk.testzip() is None, "APK ZIP CRC verification failed"
print(f"PASS offline APK: {APK.stat().st_size:,} bytes; "
      f"{len(audio_files)} audio clips; {len(expected)} bundled resources, "
      "all source bytes and ZIP CRC matched")
