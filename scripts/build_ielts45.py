#!/usr/bin/env python3
"""Build supplemental IELTS vocabulary and optional local audio.

On macOS: python3 scripts/build_ielts45.py [--audio --jobs 4]
Uses macOS say and afconvert for prerecorded AAC when --audio is set.
"""
import argparse
import concurrent.futures
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from ielts45_minis import make_mini
from ielts45_minis_v2 import CUSTOM_V2
from ielts45_examples import EXAMPLES

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
WORDS = ROOT / "data/ielts45_words.tsv"
DIALOGUES = ROOT / "data/ielts45_dialogues.json"
MODULE = ROOT / "assets/ielts45.js"
AUDIO = ROOT / "assets/audio/ielts45"


def slug(word):
    return re.sub(r"[^a-z0-9]+", "_", word.lower()).strip("_")


def baseline_words(page):
    found = []
    for name in ["WORD_GROUPS"] + [f"WORD_GROUPS_{i}" for i in range(2, 11)]:
        match = re.search(r"\bvar\s+" + name + r"\s*=\s*\[", page)
        if not match:
            raise ValueError("Cannot find baseline: " + name)
        seg = page[match.start():page.find("];", match.end())+2]
        found.extend(re.findall(r'\[\s*"([^"]+)"\s*,\s*"[^"]*"\s*,\s*"[^"]*"\s*,\s*"[^"]+"\s*\]', seg))
    if len(found) != 619 or len(set(map(str.lower, found))) != 619:
        raise ValueError(f"Baseline vocabulary changed: {len(found)}")
    return {x.lower() for x in found}


def dataset():
    seen = baseline_words(INDEX.read_text(encoding="utf-8"))
    groups = []
    current = None
    for n, text in enumerate(WORDS.read_text(encoding="utf-8").splitlines(), 1):
        text = text.strip()
        if not text:
            continue
        if text.startswith("## "):
            current = {"name": text[3:].strip(), "words": []}
            groups.append(current)
            continue
        if text.startswith("#"):
            continue
        if current is None or text.count("|") not in (1, 2):
            raise ValueError(f"Malformed TSV line {n}: {text!r}")
        # Optional third column: British IPA without slashes (2026-11-14).
        parts = [x.strip() for x in text.split("|")]
        word, chinese = parts[0], parts[1]
        ipa = parts[2] if len(parts) == 3 else ""
        if not re.fullmatch(r"[a-z]+(?:-[a-z]+)?", word) or not chinese:
            raise ValueError(f"Invalid vocabulary entry at line {n}: {text}")
        if word.lower() in seen:
            continue
        seen.add(word.lower())
        current["words"].append([word, ipa, chinese, f"i45w_{slug(word)}"])
    groups = [g for g in groups if g["words"]]
    dialogues = json.loads(DIALOGUES.read_text(encoding="utf-8"))
    sentences = {}
    mini = {}
    spoken = []
    for di, dlg in enumerate(dialogues, 1):
        if not 6 <= len(dlg["lines"]) <= 14:
            raise ValueError(f"Dialogue {di} length is unusual")
        drows = []
        for li, line in enumerate(dlg["lines"], 1):
            speaker, english, chinese = line
            if speaker not in ("A", "B") or not english or not chinese:
                raise ValueError(f"Malformed dialogue {di}:{li}")
            aid = f"i45d_{di:02d}_{li:02d}"
            drows.append([speaker, english, chinese, aid])
            spoken.append((aid, english))
        dlg["lines"] = drows
        for group in groups:
            for word, _, _, _ in group["words"]:
                key = word.lower()
                # v2: hand-written minis win over shared standalone excerpts.
                if key in sentences or key in CUSTOM_V2:
                    continue
                hit = next((j for j, line in enumerate(drows) if re.search(
                    r"(?<![a-z])" + re.escape(word) + r"(?![a-z])", line[1], re.I)), None)
                if hit is not None:
                    line = drows[hit]
                    sentences[key] = [line[1], line[2], line[3]]
                    pair = drows[hit:hit+2] if hit+1 < len(drows) else drows[max(0,hit-1):hit+1]
                    mini[key] = [[x[1], x[2], x[3]] for x in pair]
    # The original extension only gave mini-dialogues to words found in the
    # fourteen standalone conversations. Complete the remaining cards with
    # fresh two-turn examples and independent offline audio for both turns.
    for gi, group in enumerate(groups):
        for wi, (word, _, chinese, _) in enumerate(group["words"]):
            key = word.lower()
            if key in mini:
                continue
            turns = make_mini(word, chinese, gi, wi)
            if len(turns) != 2 or not any(re.search(
                r"(?<![A-Za-z])" + re.escape(word) + r"(?![A-Za-z])", line[0], re.I
            ) for line in turns):
                raise ValueError("Mini dialogue does not include target word: " + word)
            created = []
            for ti, (english, zh) in enumerate(turns, 1):
                aid = f"i45d_v_{slug(word)}_{ti}"
                created.append([english, zh, aid])
                spoken.append((aid, english))
            mini[key] = created
            target = next((ln for ln in created if re.search(
                r"(?<![A-Za-z])" + re.escape(word) + r"(?![A-Za-z])", ln[0], re.I
            )), created[0])
            sentences[key] = target
    # 2026-11-14: every card gets its own example sentence + audio ID, so a
    # full card read no longer repeats mini-dialogue line A as the example.
    for group in groups:
        for word, _, _, _ in group["words"]:
            key = word.lower()
            if key not in EXAMPLES:
                raise ValueError("Missing dedicated example: " + word)
            english, zh = EXAMPLES[key]
            if not re.search(r"(?<![A-Za-z])" + re.escape(word) + r"(?![A-Za-z])", english, re.I):
                raise ValueError("Example does not include target word: " + word)
            if english.strip() == mini[key][0][0].strip():
                raise ValueError("Example repeats dialogue line A: " + word)
            aid = f"i45s_{slug(word)}"
            sentences[key] = [english, zh, aid]
            spoken.append((aid, english))
    ids = [w[3] for g in groups for w in g["words"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Audio ID collision")
    mod = {"groups": groups, "sentences": sentences, "wordDialogues": mini,
           "dialogues": dialogues}
    tasks = [(w[3], w[0]) for g in groups for w in g["words"]] + spoken
    if len(tasks) != len(set(t[0] for t in tasks)):
        raise ValueError("TTS task ID collision")
    return mod, tasks


def make_audio(task):
    aid, text = task
    output = AUDIO / f"{aid}.m4a"
    if output.is_file() and output.stat().st_size > 1024:
        return
    with tempfile.TemporaryDirectory(prefix="ielts45_") as tmp:
        aiff = Path(tmp) / "voice.aiff"
        m4a = Path(tmp) / "voice.m4a"
        subprocess.run(["say", "-v", "Daniel", "-r", "155", "-o", str(aiff), text],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000",
                        str(aiff), str(m4a)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        if m4a.stat().st_size < 1024:
            raise RuntimeError("Audio too small: " + aid)
        m4a.replace(output)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--audio", action="store_true")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    mod, tasks = dataset()
    MODULE.write_text("/* IELTS 4–5 vocabulary, built from data/ */\n"
                      + "window.IELTS45 = " + json.dumps(mod, ensure_ascii=False, separators=(",", ":"))
                      + ";\n", encoding="utf-8")
    print("Added words:", sum(len(g["words"]) for g in mod["groups"]),
          "groups:", len(mod["groups"]), "dialogues:", len(mod["dialogues"]),
          "word examples:", len(mod["sentences"]),
          "audio clips:", len(tasks), flush=True)
    if args.audio:
        if not 1 <= args.jobs <= 8:
            raise ValueError("--jobs must be 1..8")
        AUDIO.mkdir(parents=True, exist_ok=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
            for i, _ in enumerate(pool.map(make_audio, tasks), 1):
                if i % 100 == 0 or i == len(tasks):
                    print(f"Audio {i}/{len(tasks)}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
