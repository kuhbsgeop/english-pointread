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
        options = {"headless": True}
        chrome = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
        if chrome.exists():
            options["executable_path"] = str(chrome)
        browser = pw.chromium.launch(**options)
        for width in (320, 390, 768):
            page = browser.new_page(viewport={"width": width, "height": 844})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto("http://127.0.0.1:%d/" % server.server_port,
                wait_until="domcontentloaded")
            page.locator("#tab-words").click()
            topic_buttons = page.locator("#topic-directory-list .topic-link")
            assert topic_buttons.count() == 72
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
                allSwapGroups: TOPIC_RECORDS.slice(0, 57).every(t => t.practice &&
                    t.practice.deck.every(g => g.choices.length >= 2 &&
                        g.choices.every(c => c.q[2] && c.a[2]))) &&
                  TOPIC_RECORDS.slice(57).every(t => !t.practice ||
                    t.practice.deck.every(g => g.choices.length >= 2 &&
                        g.choices.every(c => c.q[2] && c.a[2])))
            })""")
            assert integrity == {"hints":44,"allWords":True,"allSwapGroups":True},integrity
            scene = page.locator("#topic-detail-scene")
            assert scene.is_visible()
            assert scene.locator(".card-dlg .bubble").count() >= 4
            # The topic sequential player must finish with the different
            # original-recording scene shown below the word list.
            page.evaluate("""() => {
                window.__previousPlayChain = playChain;
                window.__seqIds = [];
                playChain = (ids) => { window.__seqIds = ids.slice(); };
            }""")
            page.locator("#topic-detail-once").click()
            spoken = page.evaluate("""() => ({
                ids:window.__seqIds,
                sceneIds:document.querySelector(
                    '#topic-detail-scene-body .card-dlg')._ids
            })""")
            assert spoken["sceneIds"] and spoken["ids"][-len(spoken["sceneIds"]):] == spoken["sceneIds"]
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
            page.locator('[data-pager-mode="practice"]').click()
            practice = page.locator("#pager .pager-practice")
            assert practice.is_visible()
            assert practice.locator(".practice-controls button").count() == 3
            assert practice.locator(".practice-prev,.practice-next").count() == 0
            assert practice.locator(".practice-status").count() == 0
            data = page.evaluate("""() => ({
                groupCount:pagerState.topic.practice.deck.length,
                choiceCount:pagerState.topic.practice.deck[0].choices.length,
                first:pagerState.topic.practice.deck[0].choices[0].q[0],
                second:pagerState.topic.practice.deck[0].choices[1].q[0]
            })""")
            assert data["groupCount"] >= 1
            assert data["choiceCount"] == 3, data
            assert practice.locator(".practice-option").count() == 3
            assert data["first"] in practice.locator(".practice-turn").first.inner_text()
            old_token = page.evaluate("playToken")
            practice.locator(".practice-option").nth(1).click()
            assert data["second"] in practice.locator(".practice-turn").first.inner_text()
            assert page.evaluate("playToken") > old_token
            assert practice.locator(".practice-turn.answer").is_visible()
            assert page.locator("#pager .practice-page-tag").is_visible()
            if data["groupCount"] > 1:
                before = page.evaluate("pagerState.topic.practice.getIndex()")
                page.locator("#pager").focus()
                page.keyboard.press("ArrowRight")
                assert page.evaluate("pagerState.topic.practice.getIndex()") != before
            assert not errors, errors
            print("PASS", width, "collection, progress, audio, nonrepeat scene, substitutions")
            browser.close() if width == 768 else page.close()
finally:
    server.shutdown()
