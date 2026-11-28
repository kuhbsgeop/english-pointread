#!/usr/bin/env python3
"""Topic collection, learned marks, recorded dialogue and in-card substitution smoke test."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
server = ThreadingHTTPServer(("127.0.0.1", 0),
    partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()

try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, channel=__import__("os").environ.get("PLAYWRIGHT_CHROME_CHANNEL") or None)
        for width in (320, 390, 768):
            page = browser.new_page(viewport={"width": width, "height": 844})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto("http://127.0.0.1:%d/" % server.server_port,
                wait_until="domcontentloaded")
            page.locator("#tab-words").click()
            topic_buttons = page.locator("#topic-directory-list .topic-link")
            assert topic_buttons.count() == 74
            assert page.locator("#topic-detail").is_hidden()
            topic_buttons.first.click()
            assert page.locator("#topic-directory").is_hidden()
            assert page.locator("#topic-detail").is_visible()
            expected = page.evaluate("TOPIC_RECORDS[0].group.words.length")
            thumbnails = page.locator("#topic-detail-words .word-thumb")
            assert thumbnails.count() == expected
            assert page.locator("#topic-detail-knowledge").is_visible()
            assert page.locator("#topic-detail-once").is_visible()
            assert page.locator("#topic-detail-loop").is_visible()
            integrity = page.evaluate("""() => ({
                hints: TOPIC_PHONEME_HINTS.length,
                allWords: TOPIC_RECORDS.every(t =>
                    t.wordThumbnails.length === t.group.words.length),
                allSwapGroups: TOPIC_RECORDS.every(t => !t.practice || (
                    t.practice.deck.every(g => g.choices.length >= 2 &&
                        g.choices.every(c => c.q[2] && c.a[2]))))
                    && TOPIC_RECORDS.slice(59).every(t => t.noSubstitution && !t.practice)
                    && TOPIC_RECORDS.slice(0, 59).every(t => !t.noSubstitution)
            })""")
            assert integrity == {"hints":44,"allWords":True,"allSwapGroups":True},integrity
            scene = page.locator("#topic-detail-scene")
            assert scene.is_visible()
            assert scene.locator(".card-dlg .bubble").count() >= 4
            # 1.0.38 plays the topic list as words only. The scene dialogue stays
            # on the page and is not appended to that queue.
            page.evaluate("""() => {
                window.__previousPlayChain = playChain;
                window.__seqIds = [];
                playChain = (ids) => { window.__seqIds = ids.slice(); };
            }""")
            page.locator("#topic-detail-once").click()
            spoken = page.evaluate("""() => ({
                ids:window.__seqIds,
                words:TOPIC_RECORDS[0].group.words.map(w => w[3]),
                sceneIds:document.querySelector(
                    '#topic-detail-scene-body .card-dlg')._ids
            })""")
            assert spoken["sceneIds"] and spoken["ids"] == spoken["words"]
            page.evaluate("() => { playChain = window.__previousPlayChain; }")
            thumbnails.first.click()
            assert page.evaluate("pagerState.mode") == "words"
            assert page.locator("#pager .word-study-toolbar").count() == 0
            assert page.locator("#pager .word-card .card-dlg").count() > 0
            page.locator("#pager-close").click()
            assert page.locator("#topic-detail").is_visible()
            assert "1 / " in page.locator("#topic-detail-progress").inner_text()
            assert page.locator("#topic-detail-words .word-thumb").first.get_attribute(
                "data-visited") == "true"
            page.locator("#topic-detail-back").click()
            assert page.locator("#topic-directory").is_visible()
            assert "has-visited" in topic_buttons.first.get_attribute("class")
            topic_buttons.first.click()
            page.locator("#topic-detail-words .word-thumb").first.click()
            assert page.locator("#pager [data-pager-mode='practice']").count() == 0
            assert page.evaluate("pagerState.topic.noSubstitution") is False
            assert page.locator("#pager .word-card .card-dlg").count() > 0
            page.locator("#pager-close").click()
            page.locator("#topic-detail-back").click()
            page.locator("#topic-directory-list .topic-link", has_text="60 颜色与外貌").click()
            assert page.evaluate("activeCollectionTopic.noSubstitution") is True
            assert page.locator("#topic-detail .practice-panel").count() == 0
            assert page.locator("#topic-palace").is_hidden()
            assert not errors, errors
            print("PASS", width, "collection, progress, word-only audio, scene kept, no new substitution drill")
            browser.close() if width == 768 else page.close()
finally:
    server.shutdown()
