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
    assert words == 767 and 619 + words == 1386  # 648 + 119 IELTS 6+ words (2026-11-14)
    assert len(data["groups"]) == 19 and len(data["dialogues"]) == 19
    assert sum(len(d["lines"]) for d in data["dialogues"]) == 152
    assert "src=\"assets/ielts45.js?v=" in index
    assert "warmUp(allIds.slice(0, 40))" in index
    assert "audioUrl(id)" in index and 'AUDIO + "ielts45/"' in index
    assert len(list((ROOT / "assets/audio").glob("*.mp3"))) == 2812  # 1.0.32 already shipped 2812
    ids = [x[0] for x in clips]
    assert len(ids) == len(set(ids)) and len(ids) >= 1800
    assert len(data["wordDialogues"]) == words, "Every new target word must have a dialogue"
    assert len(data["sentences"]) == words, "Every new target word must have an example sentence"
    for group in data["groups"]:
        for word, _, _, aid in group["words"]:
            rows = data["wordDialogues"][word]
            assert len(rows) >= 2, word
            assert any(re.search(r"(?<![A-Za-z])" + re.escape(word) + r"(?![A-Za-z])", x[0], re.I)
                       for x in rows), f"{word}: target missing from dialogue"
            assert aid in ids, word
            assert all(row[0].strip() and row[1].strip() and row[2] in ids for row in rows)
            example = data["sentences"][word.lower()]
            assert example[2] == "i45s_" + re.sub(r"[^a-z0-9]+", "_", word.lower()).strip("_"), word
            assert example[2] in ids and example[0].strip() != rows[0][0].strip(), f"{word}: example repeats line A"
            assert re.search(r"(?<![A-Za-z])" + re.escape(word) + r"(?![A-Za-z])", example[0], re.I), word
    if args.require_audio:
        missing = [name for name in ids if not (AUDIO / (name + ".m4a")).is_file()]
        short = [name for name in ids if (AUDIO / (name + ".m4a")).is_file()
                 and (AUDIO / (name + ".m4a")).stat().st_size < 1024]
        assert not missing and not short, f"missing {missing[:6]}; short {short[:6]}"
    with_ipa = sum(1 for g in data["groups"] for w in g["words"] if w[1].strip())
    missing_ipa = [w[0] for g in data["groups"] for w in g["words"] if not w[1].strip()]
    assert not missing_ipa, f"{len(missing_ipa)} IELTS words missing IPA, e.g. {missing_ipa[:10]}"
    # Source TSV must also carry IPA for every vocabulary row, including
    # baseline duplicates that the builder skips.
    tsv_missing = []
    for n, line in enumerate((ROOT / "data/ielts45_words.tsv").read_text(encoding="utf-8").splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = [x.strip() for x in s.split("|")]
        if len(parts) < 3 or not parts[2]:
            tsv_missing.append(f"{parts[0]}:L{n}")
    assert not tsv_missing, f"{len(tsv_missing)} TSV rows missing IPA, e.g. {tsv_missing[:10]}"
    # Baseline WORD_GROUPS in index.html already show IPA; keep them complete.
    page = index
    base_missing = []
    for name in ["WORD_GROUPS"] + [f"WORD_GROUPS_{i}" for i in range(2, 11)]:
        match = re.search(r"\bvar\s+" + name + r"\s*=\s*\[", page)
        assert match, name
        seg = page[match.start():page.find("];", match.end()) + 2]
        for en, ipa, zh, aid in re.findall(
            r'\[\s*"([^"]+)"\s*,\s*"([^"]*)"\s*,\s*"([^"]*)"\s*,\s*"([^"]+)"\s*\]', seg
        ):
            if not ipa.strip():
                base_missing.append(en)
    assert not base_missing, f"baseline words missing IPA: {base_missing[:10]}"
    print(f"PASS: {619 + words} unique target words, {len(data['groups'])} categories, 19 new dialogues, 152 spoken lines, "
          f"{len(ids)} new audio ids, every card has its own example, {with_ipa}/{words} words with IPA")


if __name__ == "__main__":
    main()
