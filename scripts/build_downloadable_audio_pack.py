#!/usr/bin/env python3
"""Build a deterministic, independently downloadable audio pack for Android.

    python3 scripts/build_downloadable_audio_pack.py [OUT.zip] [--update-java]

--update-java writes the pack's SHA-256, size, clip count and raw audio bytes
into AudioDownloadManager.java (PACK_SHA256 / PACK_BYTES / CLIPS / AUDIO_BYTES),
so the app accepts exactly this pack. Upload the zip to
https://www.liangziheikeji.com/english-pointread/app/ under the same file name
as PACK_URL (EnglishCommunicationIELTS-audio-20261114.zip) BEFORE releasing
the APK that contains the new constants.
"""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "audio"
JAVA = ROOT / "android-app/src/main/java/com/liangziheikeji/englishpointread/AudioDownloadManager.java"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
UPDATE_JAVA = "--update-java" in sys.argv[1:]
OUT = Path(args[0]) if args else ROOT / "android-app" / "build" / "EnglishCommunicationIELTS-audio-20261114.zip"
STAMP = (2026, 11, 14, 0, 0, 0)
files = sorted(p for p in SRC.rglob("*") if p.is_file() and not p.name.startswith("."))
assert len(files) >= 6200, f"Audio source incomplete: {len(files)}"
assert all(p.suffix.lower() in {".mp3", ".m4a"} for p in files), [p for p in files if p.suffix.lower() not in {".mp3", ".m4a"}][:5]
# Every clip referenced by the 2026-11-14 regen manifest must be present.
manifest_path = ROOT / "data/audio_regen_manifest_20261114.json"
if manifest_path.is_file():
    need = set()
    for item in json.loads(manifest_path.read_text(encoding="utf-8")):
        need.add(item["target"]); need.update(item.get("also", []))
    have = {"assets/audio/" + f.relative_to(SRC).as_posix() for f in files}
    missing = sorted(need - have)
    assert not missing, f"{len(missing)} regenerated clips missing, e.g. {missing[:5]}"
OUT.parent.mkdir(parents=True, exist_ok=True)
total_bytes = sum(f.stat().st_size for f in files)
with ZipFile(OUT, "w", compression=ZIP_STORED, allowZip64=True) as archive:
    for f in files:
        rel = "audio/" + f.relative_to(SRC).as_posix()
        item = ZipInfo(rel, date_time=STAMP)
        item.compress_type = ZIP_STORED
        item.external_attr = 0o644 << 16
        archive.writestr(item, f.read_bytes())
    manifest = json.dumps({"version": 1, "fileCount": len(files), "totalBytes": total_bytes},
                          separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    item = ZipInfo("manifest.json", date_time=STAMP)
    item.compress_type = ZIP_STORED
    archive.writestr(item, manifest)
with ZipFile(OUT) as archive:
    assert archive.testzip() is None
    assert len(archive.namelist()) == len(files) + 1
h = hashlib.sha256(OUT.read_bytes()).hexdigest()
size = OUT.stat().st_size
print(f"PACK {OUT} size={size} audioFiles={len(files)} rawBytes={total_bytes} sha256={h}")
if UPDATE_JAVA:
    java = JAVA.read_text(encoding="utf-8")
    for pattern, value in [
        (r'(PACK_SHA256 = ")[0-9a-f]{64}(";)', h),
        (r"(PACK_BYTES = )\d+(L;)", str(size)),
        (r"(CLIPS = )\d+(;)", str(len(files))),
        (r"(AUDIO_BYTES = )\d+(L;)", str(total_bytes)),
    ]:
        java, n = re.subn(pattern, lambda m: m.group(1) + value + m.group(2), java)
        assert n == 1, pattern
    JAVA.write_text(java, encoding="utf-8")
    print("UPDATED", JAVA.relative_to(ROOT))
