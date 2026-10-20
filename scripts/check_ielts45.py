#!/usr/bin/env python3
"""Validate the IELTS 4–5 learning module and optionally every audio asset."""
import argparse
import json
import re
from pathlib import Path

from build_ielts45 import ROOT, MODULE, AUDIO, dataset


def main():
    argp = argparse.ArgumentParser()
    argp.add_argument("--require-audio", action="store_true")
    args = argp.parse_args()
    data, clips = dataset()
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    generated = MODULE.read_text(encoding="utf-8").split("window.IELTS45 = ", 1)[1].rsplit(";", 1)[0]
    assert json.loads(generated) == data, "Generated JS and source data disagree"
    words = sum(len(g["words"]) for g in data["groups"])
    assert words == 648 and 619 + words == 1267
    assert len(data["groups"]) == 17 and len(data["dialogues"]) == 14
    assert sum(len(d["lines"]) for d in data["dialogues"]) == 112
    assert "src=\"assets/ielts45.js?v=" in index
    assert "warmUp(allIds.slice(0, 40))" in index
    assert "audioUrl(id)" in index and 'AUDIO + "ielts45/"' in index
    assert len(list((ROOT / "assets/audio").glob("*.mp3"))) == 2793
    ids = [x[0] for x in clips]
    assert len(ids) == len(set(ids)) == 760
    if args.require_audio:
        missing = [name for name in ids if not (AUDIO / (name + ".m4a")).is_file()]
        short = [name for name in ids if (AUDIO / (name + ".m4a")).is_file()
                 and (AUDIO / (name + ".m4a")).stat().st_size < 1024]
        assert not missing and not short, f"missing {missing[:6]}; short {short[:6]}"
    print(f"PASS: {619 + words} unique target words, 17 categories, 14 new dialogues, 112 spoken lines, {len(ids)} new audio ids")


if __name__ == "__main__":
    main()
