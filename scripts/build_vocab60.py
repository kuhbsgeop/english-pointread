#!/usr/bin/env python3
"""Build topics 60–74 and, on macOS only, their AAC clips.

    python3 scripts/build_vocab60.py
    python3 scripts/build_vocab60.py --audio --jobs 4

The pack lives in data/vocab-expansion/. This script writes assets/vocab60.js.
It does not edit topics 1–59 and it does not overwrite audio that is already
on disk.

Audio (macOS `say` + `afconvert`, AAC .m4a, 64 kbps), matching the voices
already used for later cards:

- word, example sentence, and dialogue line A: Daniel, rate 155
  → assets/audio/vocab60/<id>.m4a
- dialogue line B: Samantha, rate 153, with the same fade as
  scripts/rebuild_card_answers.py
  → assets/audio/answers/<id>.m4a

Line B is played through the answers/ path, the same way every other card
reply is. Do not run --audio on Linux; this script refuses to synthesize
speech there, and it never writes into the topic 1–59 audio trees.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "data" / "vocab-expansion"
INDEX = ROOT / "index.html"
MODULE = ROOT / "assets" / "vocab60.js"
VOCAB_AUDIO = ROOT / "assets" / "audio" / "vocab60"
ANSWER_AUDIO = ROOT / "assets" / "audio" / "answers"
SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

TOPIC_COUNTS = {
    60: 20, 61: 20, 62: 25, 63: 18, 64: 20, 65: 20, 66: 20,
    67: 20, 68: 18, 69: 18, 70: 18, 71: 18, 72: 18, 73: 18, 74: 18,
}
BRITISH = ("colour", "grey", "trousers", "autumn", "yoghurt", "analyse", "fertiliser")
AMERICAN = ("color", "gray", "colorful", "yogurt", "analyze", "fertilize", "fertilizer")
ID_RE = re.compile(r"^(?:ws|w|cwd)(?:6\d|7[0-4])_[a-z0-9_]+(?:_[12])?$")
BRITISH_IPA = ("ɒ", "əʊ", "ɑː")


def slug(word: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", word.lower()).strip("_")


def example_has_target(word: str, sentence: str) -> bool:
    """True when the example uses the lemma or a regular inflection of it."""
    key = word.lower()
    if key in sentence.lower():
        return True
    for tok in re.findall(r"[a-z]+(?:-[a-z]+)*", sentence.lower()):
        if tok == key:
            return True
        stems = []
        if tok.endswith("ies") and len(tok) > 4:
            stems.append(tok[:-3] + "y")
        if tok.endswith("es") and len(tok) > 3:
            stems.append(tok[:-2])
        if tok.endswith("s") and len(tok) > 3:
            stems.append(tok[:-1])
        if tok.endswith("ing") and len(tok) > 5:
            stems.extend((tok[:-3], tok[:-3] + "e"))
        if tok.endswith("ed") and len(tok) > 4:
            stems.extend((tok[:-2], tok[:-1], tok[:-2] + "e"))
        if key in stems:
            return True
    return False


def existing_lemmas() -> set[str]:
    from build_ielts45 import baseline_words

    words = set(baseline_words(INDEX.read_text(encoding="utf-8")))
    ielts = json.loads(
        (ROOT / "assets" / "ielts45.js").read_text(encoding="utf-8").split("window.IELTS45 = ", 1)[1].rsplit(";", 1)[0]
    )
    words.update(word[0].lower() for group in ielts["groups"] for word in group["words"])
    if len(words) != 1386:
        raise ValueError(f"Topics 1–59 should stay at 1386 lemmas, found {len(words)}")
    return words


def dataset():
    topics = json.loads((PACK / "topics_60_74.json").read_text(encoding="utf-8"))
    sentences = json.loads((PACK / "sentences.json").read_text(encoding="utf-8"))
    dialogues = json.loads((PACK / "dialogues.json").read_text(encoding="utf-8"))
    if [topic["no"] for topic in topics] != list(range(60, 75)):
        raise ValueError("topics must be numbered 60–74 in order")
    taken = existing_lemmas()
    groups = []
    sentence_map = {}
    dialogue_map = {}
    audio_ids = []
    seen = set()
    ipa_blob = []
    for topic in topics:
        number = topic["no"]
        words = topic["words"]
        if len(words) != TOPIC_COUNTS[number]:
            raise ValueError(f"topic {number} has {len(words)} words, expected {TOPIC_COUNTS[number]}")
        rows = []
        for word, ipa, chinese, word_id in words:
            key = word.lower()
            if key in seen:
                raise ValueError("duplicate lemma inside topics 60–74: " + word)
            if key in taken:
                raise ValueError("lemma already in topics 1–59: " + word)
            if not ipa or not chinese:
                raise ValueError("missing IPA or Chinese gloss: " + word)
            token = slug(word)
            expect = {
                "word": f"w{number}_{token}",
                "sentence": f"ws{number}_{token}",
                "a": f"cwd{number}_{token}_1",
                "b": f"cwd{number}_{token}_2",
            }
            if word_id != expect["word"]:
                raise ValueError(f"{word}: word id {word_id} != {expect['word']}")
            sentence = sentences.get(key)
            dialogue = dialogues.get(key)
            if not sentence or len(sentence) != 3 or sentence[2] != expect["sentence"]:
                raise ValueError("example sentence missing or mis-id'd: " + word)
            if (not dialogue or len(dialogue) != 2 or len(dialogue[0]) != 3 or len(dialogue[1]) != 3
                    or dialogue[0][2] != expect["a"] or dialogue[1][2] != expect["b"]):
                raise ValueError("two-line dialogue missing or mis-id'd: " + word)
            if not all(part.strip() for line in dialogue for part in line[:2]) or not sentence[0].strip() or not sentence[1].strip():
                raise ValueError("empty example or dialogue text: " + word)
            if not example_has_target(word, sentence[0]):
                raise ValueError("example does not include the target word: " + word)
            for aid in (word_id, sentence[2], dialogue[0][2], dialogue[1][2]):
                if not ID_RE.fullmatch(aid):
                    raise ValueError("audio id outside the topics 60–74 scheme: " + aid)
            seen.add(key)
            rows.append([word, ipa, chinese, word_id])
            sentence_map[key] = sentence
            dialogue_map[key] = dialogue
            audio_ids.extend((word_id, sentence[2], dialogue[0][2], dialogue[1][2]))
            ipa_blob.append(ipa)
        # These dialogues do not share one substitution frame, so the topic
        # must not grow a replacement drill.
        groups.append({
            "no": number,
            "name": f"{number} {topic['name']}",
            "noSubstitution": True,
            "words": rows,
        })
    if len(seen) != 289 or len(audio_ids) != len(set(audio_ids)):
        raise ValueError(f"expected 289 unique words and unique audio ids, got {len(seen)} / {len(set(audio_ids))}")
    missing_british = [word for word in BRITISH if word not in seen]
    present_american = [word for word in AMERICAN if word in seen]
    if missing_british or present_american:
        raise ValueError(f"spelling drift: missing {missing_british}; unexpected {present_american}")
    ipa_text = "\n".join(ipa_blob)
    missing_ipa = [mark for mark in BRITISH_IPA if mark not in ipa_text]
    if missing_ipa:
        raise ValueError("British IPA marks missing from the pack: " + ", ".join(missing_ipa))
    occupied = "\n".join((
        INDEX.read_text(encoding="utf-8"),
        (ROOT / "assets" / "ielts45.js").read_text(encoding="utf-8"),
        (ROOT / "assets" / "topic_learning.js").read_text(encoding="utf-8"),
        (ROOT / "assets" / "palace_scenes.js").read_text(encoding="utf-8"),
        (ROOT / "assets" / "sentence_patterns.js").read_text(encoding="utf-8"),
    ))
    clash = [aid for aid in audio_ids if re.search(r"(?<![A-Za-z0-9_])" + re.escape(aid) + r"(?![A-Za-z0-9_])", occupied)]
    if clash:
        raise ValueError("audio id already used by topics 1–59: " + ", ".join(clash[:8]))
    return {"groups": groups, "sentences": sentence_map, "wordDialogues": dialogue_map}, audio_ids


def write_module(mod) -> None:
    MODULE.write_text(
        "/* Topics 60–74 vocabulary, built from data/vocab-expansion/ */\n"
        + "window.VOCAB60 = " + json.dumps(mod, ensure_ascii=False, separators=(",", ":"))
        + ";\n",
        encoding="utf-8",
    )


def clips(mod):
    """(id, english, voice, rate, destination, soften)."""
    tasks = []
    for group in mod["groups"]:
        for word, _ipa, _zh, word_id in group["words"]:
            key = word.lower()
            tasks.append((word_id, word, "Daniel", "155", VOCAB_AUDIO / f"{word_id}.m4a", False))
            sentence = mod["sentences"][key]
            tasks.append((sentence[2], sentence[0], "Daniel", "155", VOCAB_AUDIO / f"{sentence[2]}.m4a", False))
            ask, reply = mod["wordDialogues"][key]
            tasks.append((ask[2], ask[0], "Daniel", "155", VOCAB_AUDIO / f"{ask[2]}.m4a", False))
            tasks.append((reply[2], reply[0], "Samantha", "153", ANSWER_AUDIO / f"{reply[2]}.m4a", True))
    if len(tasks) != len({task[0] for task in tasks}):
        raise ValueError("TTS task id collision")
    allowed = {VOCAB_AUDIO.resolve(), ANSWER_AUDIO.resolve()}
    for _aid, _text, _voice, _rate, dest, soften in tasks:
        parent = dest.parent.resolve()
        if parent not in allowed:
            raise ValueError("refusing to write audio outside vocab60/ or answers/: " + str(dest))
        if soften and parent != ANSWER_AUDIO.resolve():
            raise ValueError("line B must stay in assets/audio/answers/")
        if not soften and parent != VOCAB_AUDIO.resolve():
            raise ValueError("word, example, and line A must stay in assets/audio/vocab60/")
    return tasks


def render_clip(task):
    aid, text, voice, rate, dest, soften = task
    if dest.exists():
        if dest.stat().st_size < 1024:
            print("WARNING: existing audio is tiny and was left untouched:", dest, flush=True)
        return "skip"
    if sys.platform != "darwin":
        raise RuntimeError("Audio synthesis is macOS-only")
    from rebuild_card_answers import soften_aiff

    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="vocab60_") as tmp:
        folder = Path(tmp)
        raw = folder / "spoken.aiff"
        encoded = folder / "ready.m4a"
        import subprocess
        subprocess.run(
            ["say", "-v", voice, "-r", rate, "-o", str(raw), text],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
        source = raw
        if soften:
            standard = folder / "spoken-pcm.aiff"
            clean = folder / "clean.wav"
            subprocess.run(
                ["afconvert", "-f", "AIFF", "-d", "BEI16", str(raw), str(standard)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            )
            soften_aiff(standard, clean)
            source = clean
        subprocess.run(
            ["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000", str(source), str(encoded)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
        if encoded.stat().st_size < 1024:
            raise RuntimeError("Audio too small: " + aid)
        # replace() would overwrite. dest was absent at the start of this call;
        # if another job created it, leave the existing file alone.
        if dest.exists():
            return "skip"
        encoded.replace(dest)
    return "wrote"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--audio", action="store_true", help="render AAC on macOS; never overwrites existing files")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    mod, _ids = dataset()
    write_module(mod)
    print(
        f"Topics {len(mod['groups'])}, words {sum(len(g['words']) for g in mod['groups'])}, "
        f"examples {len(mod['sentences'])}, dialogues {len(mod['wordDialogues'])}",
        flush=True,
    )
    if not args.audio:
        return 0
    if sys.platform != "darwin":
        print("Audio synthesis needs macOS (say + afconvert). No audio files were written.", file=sys.stderr)
        return 2
    if not 1 <= args.jobs <= 8:
        raise ValueError("--jobs must be 1..8")
    import concurrent.futures
    tasks = clips(mod)
    wrote = skipped = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for i, status in enumerate(pool.map(render_clip, tasks), 1):
            if status == "wrote":
                wrote += 1
            else:
                skipped += 1
            if i % 100 == 0 or i == len(tasks):
                print(f"Audio {i}/{len(tasks)} (wrote {wrote}, left existing {skipped})", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
