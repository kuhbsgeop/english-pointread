#!/usr/bin/env python3
"""Re-record every vocabulary-card B reply in one consistent clean voice.

The original vocabulary bank mixes low-bitrate 24 kHz MP3 and newer AAC.
This tool never overwrites originals. It gathers the authoritative ID/text
mapping from the built browser page, then synthesizes a separate AAC asset
per unique B reply. A short fade-in/out and conservative peak normalization
reduce boundary clicks and clipping risk during continuous reading.

On macOS:
    python3 scripts/rebuild_card_answers.py --jobs 6
"""
import argparse
import aifc
import array
from concurrent.futures import ThreadPoolExecutor
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/audio/answers"


def dialogue_replies():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            headless=True,
        )
        try:
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto((ROOT / "index.html").as_uri(), wait_until="domcontentloaded")
            reply_pairs = page.evaluate("""() => Object.values(WORD_DIALOGUES)
              .filter(lines => lines && lines.length >= 2)
              .map(lines => [lines[1][2], lines[1][0]])""")
            assert not errors, errors
            assert len(reply_pairs) == 1267, len(reply_pairs)
        finally:
            browser.close()
    replies = {}
    for aid, sentence in reply_pairs:
        if aid in replies and replies[aid] != sentence:
            raise RuntimeError("Conflicting text for audio ID " + aid)
        if not aid or not sentence.strip() or "/" in aid or ".." in aid:
            raise RuntimeError("Invalid audio ID/text " + repr(aid))
        replies[aid] = sentence.strip()
    return replies


def soften_aiff(src, dest):
    with aifc.open(str(src), "rb") as audio:
        nchannels = audio.getnchannels()
        sample_rate = audio.getframerate()
        sample_width = audio.getsampwidth()
        samples = array.array("h")
        samples.frombytes(audio.readframes(audio.getnframes()))
    if sample_width != 2 or nchannels != 1 or not samples:
        raise RuntimeError("Unexpected PCM format from say")
    if sys.byteorder == "little":
        samples.byteswap()
    peak = max(abs(v) for v in samples)
    # Avoid forcing quiet clips to become loud; only attenuate peaks > -4dBFS.
    gain = min(1.0, 20600.0 / max(1, peak))
    fade_samples = min(len(samples) // 4, int(sample_rate * 0.035))
    size = len(samples)
    for i, sample in enumerate(samples):
        envelope = 1.0
        if fade_samples:
            envelope = min(1.0, i / fade_samples, (size - 1 - i) / fade_samples)
        samples[i] = round(sample * gain * max(0.0, envelope))
    with wave.open(str(dest), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        output.writeframes(samples.tobytes())


def render(task):
    aid, sentence = task
    target = OUT / (aid + ".m4a")
    if target.is_file() and target.stat().st_size > 1024:
        return
    with tempfile.TemporaryDirectory(prefix="card_answer_") as tmp:
        folder = Path(tmp)
        raw = folder / "spoken.aiff"
        standard = folder / "spoken-pcm.aiff"
        clean = folder / "clean.wav"
        encoded = folder / "ready.m4a"
        subprocess.run(["say", "-v", "Samantha", "-r", "153", "-o", str(raw), sentence],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        # macOS say defaults to AIFC with a PCM codec that Python's aifc
        # reader doesn't recognize; convert the container to ordinary AIFF.
        subprocess.run(["afconvert", "-f", "AIFF", "-d", "BEI16",
                        str(raw), str(standard)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        soften_aiff(standard, clean)
        # CoreAudio AAC encoder caps mono 22050 Hz input at 64000 bit/s.
        # Higher rates return !dat, even though the source is valid PCM.
        subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000",
                        str(clean), str(encoded)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        if encoded.stat().st_size < 1024:
            raise RuntimeError("Empty AAC output " + aid)
        encoded.replace(target)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--jobs", type=int, default=6)
    args = parser.parse_args()
    if not 1 <= args.jobs <= 8:
        parser.error("jobs must be in 1..8")
    replies = dialogue_replies()
    OUT.mkdir(parents=True, exist_ok=True)
    print("B replies:", len(replies), "unique audio IDs:", len(replies), flush=True)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for i, _ in enumerate(pool.map(render, sorted(replies.items())), 1):
            if i % 100 == 0 or i == len(replies):
                print("Processed replies:", i, "/", len(replies), flush=True)
    missing = [name for name in replies if not (OUT / (name + ".m4a")).is_file()]
    if missing:
        raise RuntimeError("Missing reply audio: " + repr(missing[:5]))
    print("PASS: every word-card B reply has clean AAC audio", flush=True)


if __name__ == "__main__":
    main()
