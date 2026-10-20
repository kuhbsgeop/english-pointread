#!/usr/bin/env python3
"""Check IELTS 5–6 topic lessons, substitution slots, review and matching audio."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
import json
import re

ROOT = Path(__file__).resolve().parents[1]
JS = ROOT / "assets/topic_learning.js"
AUDIO = ROOT / "assets/audio/topic_learning"
data = json.loads(JS.read_text(encoding="utf-8").split("= ", 1)[1].rsplit(";", 1)[0])
assert len(data) == 57
ids = set()
for topic in data:
    assert topic["title"] and topic["grammar"] and topic["explain"]
    assert len(topic["choices"]) == 3
    for choice in topic["choices"]:
        assert choice["term"] and choice["zh"]
        assert any(choice["term"].casefold() in choice[part][0].casefold()
                   for part in ("q", "a")), (topic["title"], choice["term"])
        for side in ("q", "a"):
            line, translation, aid = choice[side]
            assert translation and aid not in ids, aid
            assert re.fullmatch(r"tpl_\d{2}_\d_[qa]", aid)
            ids.add(aid)
            path = AUDIO / (aid + ".m4a")
            assert path.is_file() and path.stat().st_size > 900, str(path)
assert len(ids) == 342

server = ThreadingHTTPServer(("127.0.0.1", 0),
                             partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            headless=True,
        )
        page = browser.new_page(viewport={"width": 390, "height": 844})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto("http://127.0.0.1:%d/" % server.server_port, wait_until="domcontentloaded")
        info = page.evaluate("""() => ({
          topics: TOPIC_RECORDS.length,
          valid: TOPIC_RECORDS.every((topic,i) =>
            TOPIC_LEARNING[i].title === topic.group.name &&
            topic.practice.deck.length >= 9 &&
            topic.sceneHolder.children.length >= 7),
          voices: TOPIC_LEARNING.reduce((n,t) => n+t.choices.length*2,0),
          missing: TOPIC_RECORDS.filter(t=>!t.practice || !t.sceneHolder.children.length).length,
        })""")
        assert info["topics"] == 57 and info["valid"] and info["voices"] == 342 and not info["missing"], info
        page.locator("#entry-words").click()
        page.locator(".word-thumb").nth(620).click()
        assert page.locator('[data-pager-mode="dialogues"]').count() == 0
        assert page.locator("#pager .word-card .card-dlg").count() >= 1
        page.locator('[data-pager-mode="practice"]').click()
        card = page.locator("#pager .pager-practice")
        assert card.locator(".swap-slot").count() >= 1
        assert card.locator(".practice-learning-row").is_visible()
        assert "语法：" in card.locator(".practice-learning-row").inner_text()
        before = page.evaluate("pagerState.topic.practice.getIndex()")
        card.locator(".practice-option").nth(1).click()
        assert page.evaluate("pagerState.topic.practice.getIndex()") != before
        assert card.locator(".swap-slot").count() >= 1
        card.get_by_role("button", name="听回答", exact=True).click()
        assert card.locator(".practice-turn.answer").is_visible()
        card.get_by_role("button", name="还不熟 · 10分钟后练").click()
        assert "稍后" in card.locator(".lesson-feedback").inner_text()
        assert page.evaluate("Object.keys(recallProgress).length") >= 1
        card.get_by_role("button", name="会了 · 间隔复习").click()
        assert "1 天" in card.locator(".lesson-feedback").inner_text()
        assert page.evaluate("Object.values(recallProgress).some(x => x.stage === 1)")
        before = page.evaluate("playToken")
        page.locator("#pager-topic-once").click()
        assert page.evaluate("playToken") > before
        page.locator("#pager-topic-once").click()
        page.reload(wait_until="domcontentloaded")
        assert page.evaluate("Object.values(recallProgress).some(x => x.stage === 1)")
        assert not errors, errors[:6]
        browser.close()
finally:
    server.shutdown()
    server.server_close()

print("PASS: 57 topic lessons, 342 audio clips, targeted conversations, highlighted swaps, "
      "grammar explanations, active recall and persistent review")
