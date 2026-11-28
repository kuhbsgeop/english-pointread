# Vocabulary expansion pack (topics 60–74)

Content pack for the English point-reading app **英语沟通过雅思**.

This pack **adds** 15 topics after the existing 59. It does **not** change topics 1–59 (memory palaces and audio already depend on those lists). It does **not** patch the live app and does **not** include audio.

## What is in the pack
- **15 topics**, **289 new words** (everyday A1–A2 holes, then high-frequency IELTS theme words)
- Every word has British IPA, a short Chinese gloss, one example sentence, and a two-line A/B dialogue
- Examples and dialogues **review** already-taught words (topics 1–59 and earlier new topics) and **preview** 1–2 words from the next one or two new topics
- Topic 74 recycles earlier new-topic words instead of previewing untaught items

## Files
| File | Purpose |
|------|---------|
| `topics_60_74.json` | Same shape as canonical `topics.json` |
| `words.tsv` | Spreadsheet-friendly list: topic_no, topic_name, word, ipa, zh, id |
| `sentences.json` | Example sentence keyed by lowercase English, with audio id `ws60_red` |
| `dialogues.json` | Two-line dialogues with ids `cwd60_red_1` / `cwd60_red_2` |
| `preview_map.md` | Review / preview words found in each card |
| `coverage_report.md` | Counts, dropped duplicates, remaining gaps, integration note |
| `build_pack.py` | Rebuilds the JSON/TSV/Markdown and runs the checker |
| `words_data.py`, `cards_60_66.py`, `cards_67_74.py` | Source data |

## Word ids
- Word card: `w60_red`
- Example audio: `ws60_red`
- Dialogue audio: `cwd60_red_1`, `cwd60_red_2`
- Hyphenated lemmas use underscores in ids, e.g. `w63_mother_in_law`

## How to rebuild
```bash
cd /workspace/ep/work/vocab-expansion
python3 build_pack.py
```

Spelling is British throughout (`colour`, `grey`, `trousers`, `autumn`, `yoghurt`, `fertiliser`, `analyse`).
