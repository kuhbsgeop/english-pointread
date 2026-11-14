#!/usr/bin/env python3
"""Check compact mobile card controls and wraparound navigation."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from chrome_path import CHROME_PATH

ROOT = Path(__file__).resolve().parents[1]
CHROME = CHROME_PATH


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=CHROME, headless=True)
            for width, height in [(375, 667), (390, 844), (430, 932)]:
                context = browser.new_context(viewport={"width": width, "height": height}, is_mobile=True, has_touch=True)
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto(f"http://127.0.0.1:{server.server_port}/", wait_until="domcontentloaded")
                page.locator("#entry-phonics").click()
                page.locator(".ph-thumb").first.click()
                assert page.locator("#pager-topic-loop").is_visible()
                assert page.locator("#pager .theme-toggle").is_visible()
                assert page.locator("#pager .pager-speed").is_hidden()
                assert page.locator("#pager-history").is_hidden()
                assert page.locator("#pager-topic-once").is_hidden()
                assert page.evaluate("document.querySelectorAll('#pager-topic-loop').length") == 1
                assert page.evaluate("document.querySelector('#pager-view').clientHeight") > 100
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.evaluate("pagerGo(-1)")
                assert page.evaluate("pagerState.idx === pagerState.cards.length - 1")
                page.evaluate("pagerGo(pagerState.cards.length)")
                assert page.evaluate("pagerState.idx === 0")
                assert not errors, errors
                context.close()
            browser.close()
        print("PASS compact controls and wraparound at 375x667, 390x844, 430x932")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
