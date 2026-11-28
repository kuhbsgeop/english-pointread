#!/usr/bin/env python3
"""Topics 60–74 stay disjoint from topics 1–59 and render as full word cards.

Pure checks always run. The browser half needs Playwright plus Chrome and
confirms the directory, one full card, British spellings, and audio paths.
Missing AAC files are expected until they are rendered on macOS.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from build_vocab60 import BRITISH, INDEX, MODULE, ROOT, dataset

BASELINE_WORDS_SHA256 = "53d04619e6637a276faab71faa059ac4d03524c024c40abf08fac0188ebdd5c9"
IELTS_WORDS_SHA256 = "016299027d5311e292429b4fe5de66f301d1e5f7e78330b621951aaa14c3009c"
WORD_RE = re.compile(
    r'\[\s*"((?:\\.|[^"\\])*)"\s*,\s*"((?:\\.|[^"\\])*)"\s*,\s*"((?:\\.|[^"\\])*)"\s*,\s*"((?:\\.|[^"\\])*)"\s*\]'
)


def sha256_json(value) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False).encode()).hexdigest()


def baseline_tuples(page: str):
    found = []
    for name in ["WORD_GROUPS"] + [f"WORD_GROUPS_{i}" for i in range(2, 11)]:
        match = re.search(r"\bvar\s+" + name + r"\s*=\s*\[", page)
        if not match:
            raise AssertionError("missing " + name)
        segment = page[match.start():page.find("];", match.end()) + 2]
        found.extend(WORD_RE.findall(segment))
    return found


def main():
    page = INDEX.read_text(encoding="utf-8")
    mod, audio_ids = dataset()
    generated = MODULE.read_text(encoding="utf-8").split("window.VOCAB60 = ", 1)[1].rsplit(";", 1)[0]
    assert json.loads(generated) == mod, "assets/vocab60.js does not match data/vocab-expansion"
    words = [word for group in mod["groups"] for word in group["words"]]
    assert len(mod["groups"]) == 15 and len(words) == 289
    assert len(mod["sentences"]) == 289 and len(mod["wordDialogues"]) == 289
    assert sha256_json(baseline_tuples(page)) == BASELINE_WORDS_SHA256
    ielts = json.loads(
        (ROOT / "assets" / "ielts45.js").read_text(encoding="utf-8").split("window.IELTS45 = ", 1)[1].rsplit(";", 1)[0]
    )
    ielts_words = [tuple(word) for group in ielts["groups"] for word in group["words"]]
    assert len(ielts_words) == 648 and sha256_json(ielts_words) == IELTS_WORDS_SHA256
    assert 'src="assets/vocab60.js?v=' in page
    assert 'AUDIO + "vocab60/"' in page and 'AUDIO + "answers/"' in page
    for lemma in BRITISH:
        assert lemma in mod["sentences"], lemma
    packed = "\n".join((ROOT / "data" / "vocab-expansion" / name).read_text(encoding="utf-8")
                        for name in ("topics_60_74.json", "sentences.json", "dialogues.json"))
    for spelling in ("color", "gray", "yogurt", "analyze", "fertilize"):
        assert spelling not in packed, spelling
    answer_ids = {dialogue[1][2] for dialogue in mod["wordDialogues"].values()}
    assert answer_ids <= set(audio_ids)
    assert all(aid.startswith("cwd") and aid.endswith("_2") for aid in answer_ids)
    vocab_dir = ROOT / "assets" / "audio" / "vocab60"
    if vocab_dir.exists():
        tiny = [path.name for path in vocab_dir.glob("*.m4a") if path.stat().st_size < 1024]
        assert not tiny, tiny
    browser_check(mod)
    print("PASS: 15 topics, 289 words, topics 1–59 unchanged, British spellings and audio paths")


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        return


def browser_check(mod):
    from playwright.sync_api import sync_playwright

    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    chrome = next((path for path in (
        Path("/usr/bin/google-chrome"),
        Path("/usr/bin/google-chrome-stable"),
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
    ) if path.exists()), None)
    if chrome is None:
        server.shutdown()
        raise SystemExit("Chrome is required for the topics 60–74 browser check")
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                executable_path=str(chrome),
                headless=True,
                args=["--no-sandbox", "--disable-dev-shm-usage"],
            )
            page = browser.new_page(viewport={"width": 390, "height": 844})
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.goto(f"http://127.0.0.1:{server.server_port}/", wait_until="domcontentloaded")
            summary = page.evaluate("""() => {
              var added = VOCAB60.groups.reduce(function (n, g) { return n + g.words.length; }, 0);
              var red = ALL_WORDS.find(function (w) { return w[3] === "w60_red"; });
              var law = ALL_WORDS.find(function (w) { return w[3] === "w63_mother_in_law"; });
              return {
                words: ALL_WORDS.length,
                topics: TOPIC_RECORDS.length,
                added: added,
                batches: document.querySelectorAll(".topic-directory-batch").length,
                first: WORD_GROUPS[0].words[0],
                titles: TOPIC_RECORDS.slice(-15).map(function (t) { return t.group.name; }),
                counts: TOPIC_RECORDS.slice(-15).map(function (t) { return t.group.words.length; }),
                red: red && WORD_SENTENCES.red.concat(WORD_DIALOGUES.red[0], WORD_DIALOGUES.red[1]),
                law: law && [law[0], law[1], WORD_SENTENCES["mother-in-law"][2], WORD_DIALOGUES["mother-in-law"][1][2]],
                urls: {
                  word: audioUrl("w60_red"),
                  sentence: audioUrl("ws60_red"),
                  ask: audioUrl("cwd60_red_1"),
                  reply: audioUrl("cwd60_red_2"),
                  oldWord: audioUrl("w_i"),
                  oldReply: audioUrl(WORD_DIALOGUES.i[1][2])
                },
                spellings: ["colour", "grey", "trousers", "autumn", "yoghurt", "analyse", "fertiliser"].map(
                  function (w) { return ALL_WORDS.some(function (row) { return row[0] === w; }); })
              };
            }""")
            assert summary["words"] == 1556 and summary["topics"] == 72 and summary["added"] == 289, summary
            assert summary["batches"] == 21, summary["batches"]
            assert summary["first"] == ["I", "aɪ", "我", "w_i"], summary["first"]
            assert summary["titles"] == [group["name"] for group in mod["groups"]], summary["titles"]
            assert summary["counts"] == [len(group["words"]) for group in mod["groups"]]
            assert summary["red"][:3] == ["The red car is new.", "那辆红色的车是新的。", "ws60_red"]
            assert summary["red"][3:6] == ["Is your coat red?", "你的外套是红色的吗？", "cwd60_red_1"]
            assert summary["red"][6:9] == ["Yes, my new coat is red.", "是的，我的新外套是红色的。", "cwd60_red_2"]
            assert summary["law"] == ["mother-in-law", "ˈmʌðər ɪn lɔː", "ws63_mother_in_law", "cwd63_mother_in_law_2"]
            assert summary["urls"] == {
                "word": "assets/audio/vocab60/w60_red.m4a",
                "sentence": "assets/audio/vocab60/ws60_red.m4a",
                "ask": "assets/audio/vocab60/cwd60_red_1.m4a",
                "reply": "assets/audio/answers/cwd60_red_2.m4a?v=20261021-clean-1",
                "oldWord": "assets/audio/w_i.mp3",
                "oldReply": "assets/audio/answers/cwd_i_2.m4a?v=20261021-clean-1",
            }, summary["urls"]
            assert summary["spellings"] == [True] * 7
            page.locator("#tab-words").click()
            assert page.locator("#topic-directory-list .topic-link").count() == 72
            page.locator("#topic-directory-list .topic-link", has_text="60 颜色与外貌").click()
            assert page.locator("#topic-detail-title").inner_text() == "60 颜色与外貌"
            assert page.locator("#topic-detail-words .word-thumb").count() == 20
            page.locator("#topic-detail-words .word-thumb", has_text="红色的").click()

            def shown_card():
                index = page.evaluate("pagerState.idx")
                return page.locator("#pager .pager-slide").nth(index).locator(".word-card")

            card_text = shown_card().inner_text()
            for line in ("red", "/red/", "红色的", "The red car is new.", "那辆红色的车是新的。",
                         "Is your coat red?", "Yes, my new coat is red."):
                assert line in card_text, line
            assert page.locator("#pager [data-pager-mode='practice']").is_hidden()
            assert page.locator("#pager [data-pager-mode='words']").is_visible()
            page.locator("#pager").focus()
            page.keyboard.press("ArrowRight")
            assert "I like that yellow shirt." in shown_card().inner_text()
            assert page.evaluate("pagerState.idx") == 1
            page.locator("#pager-close").click()
            page.locator("#topic-detail-back").click()
            page.locator("#topic-search").fill("colour")
            visible = page.locator("#topic-directory-list .topic-link:visible")
            assert visible.count() == 1
            assert "60 颜色与外貌" in visible.first.inner_text()
            page.locator("#topic-search").fill("")
            page.locator("#topic-directory-list .topic-link").first.click()
            page.locator("#topic-detail-words .word-thumb").first.click()
            assert "I am a mechanic." in shown_card().inner_text()
            assert page.locator("#pager [data-pager-mode='practice']").is_visible()
            assert not errors, errors[:4]
            browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    sys.exit(main())
