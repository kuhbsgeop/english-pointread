#!/usr/bin/env python3
"""Build a deterministic, independently downloadable audio pack for Android."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "audio"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "android-app" / "build" / "audio-pack-20261023.zip"
files = sorted(p for p in SRC.rglob("*") if p.is_file())
assert len(files) >= 6200, f"Audio source incomplete: {len(files)}"
assert all(p.suffix.lower() in {".mp3", ".m4a"} for p in files)
OUT.parent.mkdir(parents=True, exist_ok=True)
total_bytes = sum(f.stat().st_size for f in files)
with ZipFile(OUT, "w", compression=ZIP_STORED, allowZip64=True) as archive:
    for f in files:
        rel = "audio/" + f.relative_to(SRC).as_posix()
        item = ZipInfo(rel, date_time=(2026, 10, 23, 0, 0, 0))
        item.compress_type = ZIP_STORED
        item.external_attr = 0o644 << 16
        archive.writestr(item, f.read_bytes())
    manifest = json.dumps({"version": 1, "fileCount": len(files), "totalBytes": total_bytes},
                          separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    item = ZipInfo("manifest.json", date_time=(2026, 10, 23, 0, 0, 0))
    item.compress_type = ZIP_STORED
    archive.writestr(item, manifest)
with ZipFile(OUT) as archive:
    assert archive.testzip() is None
    assert len(archive.namelist()) == len(files) + 1
h = hashlib.sha256(OUT.read_bytes()).hexdigest()
print(f"PACK {OUT} size={OUT.stat().st_size} audioFiles={len(files)} rawBytes={total_bytes} sha256={h}")
