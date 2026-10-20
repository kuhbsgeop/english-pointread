#!/usr/bin/env python3
"""Browser smoke checks for Space-to-play and local-only resume history.

Requires Playwright for Python and a locally installed Google Chrome.
Does not contact the production server or send real audio to speakers.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def run():
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(Handler, directory=str(ROOT))
    )
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    errors = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=CHROME, headless=True)
            context = browser.new_context()
            page = context.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)))
            address = "http://127.0.0.1:%d/" % server.server_port
            page.goto(address, wait_until="domcontentloaded")
            assert page.evaluate("ALL_WORDS.length") == 1267

            # Switching sections moves focus from the tab to the content;
            # a plain Space must trigger audio immediately.
            page.locator("#tab-dialogues").click()
            before = page.evaluate("playToken")
            page.keyboard.press("Space")
            assert page.evaluate("playToken") > before

            # Words: a key press acts like full-card playback and the second page is saved.
            page.locator("#entry-words").click()
            page.locator(".word-thumb").first.click()
            assert page.locator("#pager").is_visible()
            first = page.evaluate("playToken")
            page.keyboard.press("Space")
            assert page.evaluate("playToken") > first
            page.keyboard.press("ArrowRight")
            assert page.locator("#pager-count").inner_text().startswith("2 / ")
            chosen_key = page.evaluate("JSON.parse(localStorage.getItem(HISTORY_KEY)).key")
            page.reload(wait_until="domcontentloaded")
            assert page.locator("#pager").is_visible()
            assert page.locator("#pager-count").inner_text().startswith("2 / ")
            assert page.evaluate("JSON.parse(localStorage.getItem(HISTORY_KEY)).key") == chosen_key
            before = page.evaluate("playToken")
            page.keyboard.press("Space")
            assert page.evaluate("playToken") > before

            # Typing a space remains normal input, without starting playback.
            page.evaluate("""() => {
                const input = document.createElement('input');
                input.id = 'check-input'; document.body.appendChild(input);
                input.focus();
            }""")
            before = page.evaluate("playToken")
            page.keyboard.press("Space")
            assert page.locator("#check-input").input_value() == " "
            assert page.evaluate("playToken") == before

            # Native button Space behavior still works.
            page.locator("#pager-close").focus()
            page.keyboard.press("Space")
            assert not page.locator("#pager").is_visible()

            # Dialogue: restore the exact dialogue sentence.
            page.locator("#tab-dialogues").click()
            page.locator("#dlg-list .dlg").nth(2).locator(".bubble").nth(3).click()
            assert page.evaluate("lastPlace.kind") == "dialogue"
            assert page.evaluate("lastPlace.dialogue") == 2
            assert page.evaluate("lastPlace.line") == 3
            page.reload(wait_until="domcontentloaded")
            assert page.locator("#dlg-list .dlg").nth(2).locator(".bubble").nth(3).evaluate(
                "(el) => el.classList.contains('resume-target')"
            )
            before = page.evaluate("playToken")
            page.keyboard.press("Space")
            assert page.evaluate("playToken") > before

            # Drill: restore the selected variation.
            page.locator("#tab-drills").click()
            page.locator("#drill-list .drill").nth(1).locator(".chip").nth(3).click()
            page.reload(wait_until="domcontentloaded")
            assert page.locator("#drill-list .drill").nth(1).locator(".chip").nth(3).evaluate(
                "(el) => el.classList.contains('on')"
            )

            # Review queue and last card survive reload.
            page.locator("#tab-flashcards").click()
            page.locator("#fc-card").click()
            page.locator("#fc-know").click()
            word_id = page.evaluate("current[3]")
            mastered = page.evaluate("mastered")
            page.reload(wait_until="domcontentloaded")
            assert page.evaluate("current[3]") == word_id
            assert page.evaluate("mastered") == mastered == 1
            before = page.evaluate("playToken")
            page.keyboard.press("Space")
            assert page.evaluate("playToken") > before
            assert not errors, errors[:4]
            context.close()
            browser.close()
        print("PASS: words, Space playback, pager resume, inputs, native buttons,"
              " dialogue line, drill option, review queue, and no JS page errors")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    run()
