#!/usr/bin/env python3
"""Create local prerecorded audio for original sentence pattern examples.

Needs macOS 'say' and 'afconvert'. No network / credentials. Each English
example has exactly one matching audio ID; reruns skip verified output.
"""
import argparse
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "assets" / "sentence_patterns.js"
# Never overwrite the v1 clips: old Android installs can have these cached.
OUTPUT = ROOT / "assets" / "audio" / "sentence_patterns_v2"
TMP = ROOT / "build" / "sentence-audio-v2-tmp"
OVERRIDES = {
    "up_he_2": "He is my colleague.",
    "up_she_2": "She is a doctor.",
    "up_man_2": "He is our manager.",
    "up_woman_2": "She is the shop owner.",
}

def entries():
    source = DATA.read_text(encoding="utf-8")
    assert source.startswith("/* Original ESL/IETLS")
    payload = source.split("window.SENTENCE_PATTERNS = ", 1)[1].strip().removesuffix(";")
    data = json.loads(payload)
    result = {}
    for group in data["groups"]:
        for item in group["patterns"]:
            assert "{x}" in item["en"] and len(item["choices"]) == 3
            for i, choice in enumerate(item["choices"]):
                key = f'{item["id"]}_{i}'
                result[key] = item["en"].replace("{x}", choice[0])
    result.update(OVERRIDES)
    assert len(result) == 154
    return result

def generate(item):
    key, sentence = item
    target = OUTPUT / (key + ".m4a")
    if target.exists() and target.stat().st_size > 1500:
        return "cached"
    tmp = TMP / (key + ".aiff")
    try:
        subprocess.run(["/usr/bin/say", "-v", "Samantha", "-r", "148",
                        "-o", str(tmp), sentence], check=True,
                       capture_output=True, timeout=30)
        subprocess.run(["/usr/bin/afconvert", "-f", "m4af", "-d", "aac",
                        "-b", "48000", str(tmp), str(target)], check=True,
                       capture_output=True, timeout=25)
        if target.stat().st_size < 1500:
            raise RuntimeError("audio empty: " + key)
        return "generated"
    finally:
        tmp.unlink(missing_ok=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=154)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    items = list(entries().items())[:args.limit]
    counts = {"cached":0, "generated":0}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(generate, item):item[0] for item in items}
        for future in as_completed(futures):
            counts[future.result()] += 1
    total_bytes = sum((OUTPUT / (key + ".m4a")).stat().st_size for key,_ in items)
    print("SENTENCE_AUDIO_RESULT", len(items), counts, "bytes", total_bytes)

if __name__ == "__main__":
    main()
