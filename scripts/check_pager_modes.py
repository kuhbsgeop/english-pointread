#!/usr/bin/env python3
"""Card-mode navigation and history smoke tests (Chrome, local static files)."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from chrome_path import CHROME_PATH

ROOT = Path(__file__).resolve().parents[1]
CHROME = CHROME_PATH


def run():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(
        SimpleHTTPRequestHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=CHROME, headless=True)
            context = browser.new_context(viewport={"width": 390, "height": 844})
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto("http://127.0.0.1:%d/" % server.server_port, wait_until="domcontentloaded")
            page.locator("#entry-words").click()
            page.locator(".word-thumb").nth(620).click()
            assert page.locator("#pager-modes").is_visible()
            assert page.locator("#pager-modes .pager-mode-btn").count() == 2
            assert page.evaluate("pagerState.mode") == "words"
            key = page.evaluate("pagerState.cards[pagerState.idx]._resumeKey")
            topic = page.evaluate("pagerState.topic.key")
            assert page.evaluate("pagerState.topic.group.name") == "家庭人物与个人信息"

            # Every word card already includes its own A/B mini-dialogue.
            assert page.locator("#pager .word-card .card-dlg").count() > 0
            assert page.locator("#pager .word-card .focus-term").count() > 0
            assert page.locator("#pager [data-pager-mode='dialogues']").count() == 0
            first_word = page.locator("#pager .pager-slide").nth(
                page.evaluate("pagerState.idx")).locator(".word-card")
            first_word.locator(".word-study-toolbar button", has_text="盲听").click()
            assert first_word.evaluate("(el)=>el.classList.contains('blind-listening')")
            first_word.locator(".word-study-toolbar button", has_text="显示").click()
            before = page.evaluate("playToken")
            page.locator("#pager").focus()
            page.keyboard.press("Space")
            assert page.evaluate("playToken") > before

            # Swap uses ONE generous theme-wide panel, not a slide per line.
            page.locator('[data-pager-mode="practice"]').click()
            assert page.evaluate("pagerState.mode") == "practice"
            assert page.evaluate("pagerState.cards.length") == 1
            assert page.locator("#pager .pager-practice").count() == 1
            assert page.locator("#pager .practice-option").count() == 3
            assert page.locator("#pager-topic-once").inner_text() == "▶ 自动问答"
            assert page.locator("#pager-topic-loop").is_hidden()
            assert page.locator("#pager .pager-speed").is_hidden()
            assert page.locator("#pager-history").is_hidden()
            assert page.locator("#pager-topic-once").is_hidden()
            panel = page.locator("#pager .pager-practice")
            assert panel.locator(".practice-turn.answer").is_visible()
            assert panel.locator(".practice-controls button").count() == 5
            before = page.evaluate("playToken")
            page.locator("#pager").focus()
            page.keyboard.press("Space")
            assert page.evaluate("playToken") > before
            before = page.evaluate("playToken")
            page.keyboard.press("Space")
            assert page.evaluate("playToken") > before
            page.keyboard.press("ArrowRight")
            assert page.evaluate("pagerState.topic.practice.getIndex()") == 1
            assert panel.locator(".practice-turn.answer").is_visible()

            # Refresh stays in the exact practice mode and question.
            assert page.evaluate("lastPlace.kind") == "pagerMode"
            assert page.evaluate("lastPlace.mode") == "practice"
            saved_index = page.evaluate("pagerState.topic.practice.getIndex()")
            page.reload(wait_until="domcontentloaded")
            assert page.evaluate("pagerState.mode") == "practice"
            assert page.evaluate("pagerState.topic.practice.getIndex()") == saved_index
            assert page.locator("#pager-modes").is_visible()

            # Switching back gets the original topic rather than resetting to
            # another part of the global word bank.
            page.locator('[data-pager-mode="words"]').click()
            assert page.evaluate("pagerState.mode") == "words"
            assert page.evaluate("pagerState.topic.key") == topic
            assert page.evaluate("pagerState.cards[pagerState.idx]._resumeKey") == key
            page.locator("#pager-close").click()
            assert page.locator("#pager").is_hidden()
            assert page.evaluate("TOPIC_RECORDS.find(t=>t.key===%r).sceneHolder.children.length" % topic) > 0

            # Direct entry from theme sections (without a word card) is possible.
            page.locator("#" + topic + " .word-thumb").first.click()
            assert page.evaluate("pagerState.mode") == "words"
            page.locator("#pager-close").click()
            page.locator("#" + topic + " .practice-card-entry").click()
            assert page.evaluate("pagerState.mode") == "practice"
            page.locator("#pager-close").click()

            # Phonics keeps its own pager, without irrelevant word-mode tabs.
            page.locator("#tab-phonics").click()
            page.locator(".ph-thumb").first.click()
            assert page.evaluate("pagerState.mode") == "phonics"
            assert page.locator("#pager-modes").is_hidden()
            page.locator("#pager-close").click()
            assert not errors, errors[:5]
            context.close()
            browser.close()
            print("PASS: mobile word-dialogue integration and large-panel practice, audio, loops, "
                  "history, direct entry, phonics isolation and no JS errors")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    run()
