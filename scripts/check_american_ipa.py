#!/usr/bin/env python3
"""Fail if word-level IPA still uses British conventions.

Checks data/ielts45_words.tsv, assets/ielts45.js, index.html WORD_GROUPS,
and assets/palace_scenes.js hotspot ipa fields. Phoneme teaching charts
(TOPIC_PHONEME_HINTS, letter-to-sound maps) are not word data and are skipped.

American style in this dataset: rhotic (ər/ɑr/ɔr/ɜr/ɪr/ɛr/ʊr), ɑ not ɒ,
oʊ not əʊ, length marks only as iː / uː (no ɑː ɔː ɜː).
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def spelling_expects_rhotic(word: str) -> bool:
    w = word.lower().replace("-", "")
    if w.endswith("re") and len(w) > 3 and w[-3] not in "aeiou":
        w = w[:-2] + "r"
    return bool(re.search(r"r([^aeiouy]|$)", w))


def british_reasons(word: str, ipa: str) -> list:
    reasons = []
    if not ipa or not ipa.strip():
        return ["empty"]
    if "ɒ" in ipa:
        reasons.append("ɒ")
    if "əʊ" in ipa:
        reasons.append("əʊ")
    if "eə" in ipa:
        reasons.append("eə")
    if "ː" in ipa.replace("iː", "").replace("uː", ""):
        reasons.append("bad-length")
    if "ɪə" in ipa.replace("aɪə", "").replace("eɪə", "").replace("ɔɪə", ""):
        reasons.append("ɪə")
    if "ʊə" in ipa.replace("aʊə", "").replace("oʊə", ""):
        reasons.append("ʊə")
    if spelling_expects_rhotic(word) and "r" not in ipa:
        reasons.append("non-rhotic")
    return reasons


def collect():
    found = []
    # TSV
    for n, line in enumerate((ROOT / "data/ielts45_words.tsv").read_text(encoding="utf-8").splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = [x.strip() for x in s.split("|")]
        if len(parts) >= 3:
            rs = british_reasons(parts[0], parts[2])
            if rs:
                found.append(("tsv", parts[0], parts[2], rs, f"L{n}"))
    # generated JS
    raw = (ROOT / "assets/ielts45.js").read_text(encoding="utf-8")
    data = json.loads(raw.split("window.IELTS45 = ", 1)[1].rsplit(";", 1)[0])
    for g in data["groups"]:
        for row in g["words"]:
            word, ipa = row[0], row[1]
            rs = british_reasons(word, ipa)
            if rs:
                found.append(("ielts45.js", word, ipa, rs, g.get("name", "")))
    # WORD_GROUPS in index.html
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    for name in ["WORD_GROUPS"] + [f"WORD_GROUPS_{i}" for i in range(2, 11)]:
        m = re.search(r"\bvar\s+" + name + r"\s*=\s*\[", page)
        assert m, name
        seg = page[m.start():page.find("];", m.end()) + 2]
        for en, ipa, zh, aid in re.findall(
            r'\[\s*"([^"]+)"\s*,\s*"([^"]*)"\s*,\s*"([^"]*)"\s*,\s*"([^"]+)"\s*\]', seg
        ):
            rs = british_reasons(en, ipa)
            if rs:
                found.append((name, en, ipa, rs, aid))
    # palace hotspots
    praw = (ROOT / "assets/palace_scenes.js").read_text(encoding="utf-8")
    for word, ipa in re.findall(r'"word":\s*"([^"]+)"\s*,\s*"ipa":\s*"([^"]*)"', praw):
        rs = british_reasons(word, ipa)
        if rs:
            found.append(("palace_scenes", word, ipa, rs, ""))
    return found


def main():
    found = collect()
    assert not found, "British IPA still present (" + str(len(found)) + "): " + repr(found[:12])
    print("PASS american IPA: TSV, ielts45.js, WORD_GROUPS, and palace_scenes use American IPA")


if __name__ == "__main__":
    main()
