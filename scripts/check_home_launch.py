#!/usr/bin/env python3
"""Opening YingShuoDianDu always shows Home without deleting study progress."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=CHROME, headless=True)
            context = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            url = f"http://127.0.0.1:{server.server_port}/"
            page.goto(url, wait_until="domcontentloaded")
            assert page.locator("#view-home").is_visible()
            assert page.locator("#view-words").is_hidden()

            for place in (
                {"kind": "pagerMode", "mode": "words", "topic": "topic-0-0", "index": 5},
                {"kind": "pager", "section": "phonics", "key": "ph-short-a"},
                {"kind": "flashcard", "word": "w_you"},
            ):
                page.evaluate(
                    "place => { localStorage.setItem('english-pointread:last-place:v1', JSON.stringify(place));"
                    " localStorage.setItem('english-pointread:recent-pages:v1', JSON.stringify([place])); }",
                    place
                )
                page.reload(wait_until="domcontentloaded")
                assert page.locator("#view-home").is_visible(), f"Should land on Home after {place}"
                assert page.locator("#view-words").is_hidden()
                assert page.locator("#view-phonics").is_hidden()
                assert page.locator("#pager").is_hidden()
                assert page.locator("#resume-note").is_hidden()
                assert page.evaluate(
                    "document.scrollingElement.scrollTop"
                ) == 0, "Home should start at top"
                stored = page.evaluate(
                    "() => JSON.parse(localStorage.getItem('english-pointread:last-place:v1'))"
                )
                assert stored == place, "Saved position must be preserved, not erased"

            # Navigation still works on demand, including the topic directory.
            page.locator("#tab-words").click()
            assert page.locator("#view-words").is_visible()
            assert page.locator("#topic-directory").is_visible()
            page.locator(".topic-link").first.click()
            assert page.locator("#topic-detail").is_visible()
            page.reload(wait_until="domcontentloaded")
            assert page.locator("#view-home").is_visible()
            assert page.locator("#topic-detail").is_hidden()
            assert not errors, errors
            context.close()
            browser.close()
        print("PASS fresh launch/reload starts Home; saved positions survive; topic navigation is voluntary")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
