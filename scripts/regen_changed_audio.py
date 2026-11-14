#!/usr/bin/env python3
"""Re-record only the clips whose English text changed (2026-11-14 content pass).

Reads data/audio_regen_manifest_20261114.json (id, text, kind, target, also)
and uses the SAME voices/settings as the original builders, per clip kind:
  * answer   assets/audio/answers/*.m4a   rebuild_card_answers settings
             (say -v Samantha -r 153, 35 ms fade + peak guard, AAC 64 kbps)
  * ielts45  assets/audio/ielts45/*.m4a   build_ielts45 settings: new word
             audio (i45w_), dedicated examples (i45s_), mini lines (i45d_v_)
             (say -v Daniel -r 155, AAC 64 kbps). IPA is text only, no audio.
  * topic    assets/audio/topic_learning/tpl_*.m4a  build_topic_learning
             settings (say -v Samantha -r 158, AAC 64 kbps)
  * scene_a  assets/audio/topic_learning/tsc_*_{1,3,5}.m4a  Daniel -r 155
  * scene_b  assets/audio/topic_learning/tsc_*_{2,4,6}.m4a  Samantha -r 153
             + the card-answer softening (B speaker sounds like card answers)
  * mp3      assets/audio/<id>.mp3 (8 legacy base clips) -> Samantha -r 153 ->
             MP3 via ffmpeg (24 kHz mono 64 kbps, like the old clips)
  "also" paths (i45 B lines) get a Daniel copy in ielts45/, as build_ielts45
  --audio would, so check_ielts45 --require-audio passes.
Default output is a staging tree new_audio/<same relative path>; review, then
copy over assets/ (or pass --install to overwrite in place; existing files are
always replaced because the text changed, unlike the original builders which
skip existing clips).

macOS only (needs `say`, `afconvert`; `ffmpeg` for the 8 MP3s):
    python3 scripts/regen_changed_audio.py --jobs 6
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/audio_regen_manifest_20261114.json"
sys.path.insert(0, str(Path(__file__).resolve().parent))


def say(voice, rate, text, out):
    last = None
    for attempt in range(4):
        try:
            subprocess.run(["say", "-v", voice, "-r", str(rate), "-o", str(out), text],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=45)
            return
        except subprocess.TimeoutExpired as e:  # `say` occasionally hangs; retry
            last = e
    raise last


def make_answer(text, dest):
    from rebuild_card_answers import soften_aiff
    with tempfile.TemporaryDirectory(prefix="regen_ans_") as tmp:
        t = Path(tmp)
        say("Samantha", 153, text, t / "raw.aiff")
        subprocess.run(["afconvert", "-f", "AIFF", "-d", "BEI16", str(t / "raw.aiff"), str(t / "pcm.aiff")],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        soften_aiff(t / "pcm.aiff", t / "clean.wav")
        subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000", str(t / "clean.wav"), str(t / "out.m4a")],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        shutil.move(str(t / "out.m4a"), dest)


def make_ielts45(text, dest):
    with tempfile.TemporaryDirectory(prefix="regen_i45_") as tmp:
        t = Path(tmp)
        say("Daniel", 155, text, t / "voice.aiff")
        subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000", str(t / "voice.aiff"), str(t / "voice.m4a")],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        shutil.move(str(t / "voice.m4a"), dest)


def make_topic(text, dest):
    with tempfile.TemporaryDirectory(prefix="regen_tpl_") as tmp:
        t = Path(tmp)
        say("Samantha", 158, text, t / "voice.aiff")
        subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000", str(t / "voice.aiff"), str(t / "voice.m4a")],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        shutil.move(str(t / "voice.m4a"), dest)


def make_mp3(text, dest):
    with tempfile.TemporaryDirectory(prefix="regen_mp3_") as tmp:
        t = Path(tmp)
        say("Samantha", 153, text, t / "voice.aiff")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(t / "voice.aiff"),
                        "-ac", "1", "-ar", "24000", "-b:a", "64k", str(t / "voice.mp3")], check=True)
        shutil.move(str(t / "voice.mp3"), dest)


MAKERS = {"answer": make_answer, "scene_b": make_answer, "ielts45": make_ielts45,
          "scene_a": make_ielts45, "topic": make_topic, "mp3": make_mp3}


FORCE = False


def render(job):
    rel, text, kind, base = job
    dest = base / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size >= 1024 and not FORCE:
        return rel
    MAKERS[kind](text, dest)
    if dest.stat().st_size < 1024:
        raise RuntimeError("audio too small: " + rel)
    return rel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--install", action="store_true", help="overwrite assets/ in place")
    ap.add_argument("--dry-run", action="store_true", help="only print what would be recorded")
    ap.add_argument("--kinds", default="", help="comma list to limit, e.g. ielts45,answer")
    ap.add_argument("--force", action="store_true", help="re-record clips that already exist in the output")
    args = ap.parse_args()
    global FORCE
    FORCE = args.force or args.install
    if args.dry_run:
        items = json.loads(MANIFEST.read_text(encoding="utf-8"))
        from collections import Counter
        kinds = Counter(it["kind"] for it in items)
        files = sum(1 + len(it.get("also", [])) for it in items)
        print("manifest ids:", len(items), dict(kinds), "files:", files)
        return
    if not shutil.which("say") or not shutil.which("afconvert"):
        raise SystemExit("Needs macOS `say` and `afconvert` (same voices as the original audio).")
    items = json.loads(MANIFEST.read_text(encoding="utf-8"))
    base = ROOT if args.install else ROOT / "new_audio"
    jobs = []
    wanted = {k for k in args.kinds.split(",") if k}
    for it in items:
        if wanted and it["kind"] not in wanted:
            continue
        jobs.append((it["target"], it["text"], it["kind"], base))
        for rel in it.get("also", []):
            jobs.append((rel, it["text"], "ielts45", base))
    with ThreadPoolExecutor(max_workers=max(1, min(8, args.jobs))) as pool:
        for i, _ in enumerate(pool.map(render, jobs), 1):
            if i % 100 == 0 or i == len(jobs):
                print(f"Audio {i}/{len(jobs)}", flush=True)
    print("REGEN_DONE", len(jobs), "clips ->", base)


if __name__ == "__main__":
    main()
