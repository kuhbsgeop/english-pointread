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

## How to rebuild the pack files
From this directory:

```bash
python3 build_pack.py
```

That rewrites the JSON, TSV, and Markdown in this folder only. It does not edit the app.

## App integration
`scripts/build_vocab60.py` reads this folder and writes `assets/vocab60.js`. The page merges `window.VOCAB60` on the same path as `window.IELTS45`. Topics 1–59, their audio IDs, and memory-palace data stay as they are.

On a Mac, after the supplement is wired in:

```bash
python3 scripts/build_vocab60.py --audio --jobs 4
```

That renders AAC with `say` and `afconvert` (64 kbps). Daniel at rate 155 speaks the word, the example, and dialogue line A into `assets/audio/vocab60/`. Samantha at rate 153, with the same fade as card answers, speaks line B into `assets/audio/answers/`. Existing files are left in place, including every clip for topics 1–59.

Spelling is British throughout (`colour`, `grey`, `trousers`, `autumn`, `yoghurt`, `fertiliser`, `analyse`). `neighbourhood` is the British spelling used in a sentence. `neighbour` is already a topic 1–59 card, so it is not added again.
