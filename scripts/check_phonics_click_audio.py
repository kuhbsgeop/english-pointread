#!/usr/bin/env python3
"""Regression: clicking isolated IPA sounds never invokes example-word playback."""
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
    server = ThreadingHTTPServer(("127.0.0.1", 0),
        partial(Handler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            launch_options = {"headless": True}
            if Path(CHROME).exists():
                launch_options["executable_path"] = CHROME
            browser = pw.chromium.launch(**launch_options)
            context = browser.new_context()
            page = context.new_page()
            errors = []
            requests = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("request", lambda r: requests.append(r.url))
            page.goto("http://127.0.0.1:%s/" % server.server_port,
                      wait_until="domcontentloaded")
            assert page.locator("#view-home").is_visible()
            assert not page.locator("#pager").is_visible()
            assert page.evaluate("""() => PHONICS.flatMap(g => g.cards).every(c =>
                (c.snd.startsWith('ipa_') || c.snd === 'ph_short_i_verified') &&
                c.ipa && c.snd !== c.w[2])"""), "Phoneme mapping must not point to any word audio"
            page.locator("#entry-phonics").click()
            page.locator(".ph-thumb").first.click()
            assert page.locator("#pager").is_visible()
            first_id = page.evaluate("PHONICS[0].cards[0].snd")
            first_word = page.evaluate("PHONICS[0].cards[0].w[2]")
            active = page.locator("#pager .pager-slide").nth(0)
            # Instrument the calls instead of HTTP requests: the warm-up may
            # have already fetched the file before the click.
            page.evaluate("""() => {
              window.__audioEvents = [];
              const clip = window.playClip, chain = window.playChain;
              window.playClip = function(id, el) {
                window.__audioEvents.push(["clip", id]);
                return clip(id, el);
              };
              window.playChain = function(ids, els, delay, opts) {
                window.__audioEvents.push(["chain", ids[0]]);
                return chain(ids, els, delay, opts);
              };
            }""")
            active.locator(".ph-plays").click()
            assert page.evaluate("__audioEvents").pop() == ["clip", first_id]
            active.locator(".ph-wordline").click()
            assert page.evaluate("__audioEvents").pop() == ["chain", first_word]

            # Existing saved position still resumes after reload.
            previous = page.evaluate("JSON.stringify(lastPlace)")
            assert previous
            page.reload(wait_until="domcontentloaded")
            assert page.evaluate("JSON.stringify(lastPlace)") == previous
            assert page.locator("#pager").is_visible()
            page.locator("#pager-history").click()
            assert page.locator("#pager-history-panel").is_visible()
            assert page.locator("#pager-history-items button").count() >= 1
            assert not errors, errors
            context.close()
            browser.close()
        print("PASS: isolated IPA audio, distinct word audio, saved history resume")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    run()
