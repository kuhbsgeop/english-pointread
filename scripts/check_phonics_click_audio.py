#!/usr/bin/env python3
"""Regression: clicking isolated IPA sounds never invokes example-word playback."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
import hashlib
import json
import os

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
            width = int(os.environ.get("PHONICS_TEST_WIDTH", "390"))
            context = browser.new_context(viewport={"width": width, "height": 844},
                                          is_mobile=width < 500, has_touch=width < 500)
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
              window.__played = [];
              const one = window.playOne;
              window.playOne = function(id, finish) {
                window.__played.push(id);
                return one(id, finish);
              };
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

            # Check every card, both phoneme targets and the separate word row.
            cards = page.evaluate("PHONICS.flatMap(g => g.cards).map(c => ({snd:c.snd, ipa:c.ipa, word:c.w[2], sentence:c.s[2]}))")
            assert len(cards) == 22
            sources = json.loads((ROOT / "assets/audio/phonics-sources.json").read_text())["recordings"]
            sources = {s["id"]: s for s in sources}
            for i, card in enumerate(cards):
                if i:
                    page.locator("#pager").focus()
                    page.keyboard.press("ArrowRight")
                active = page.locator("#pager .pager-slide").nth(i)
                assert page.evaluate("pagerState.idx") == i
                assert card["snd"] in sources
                recording = ROOT / "assets/audio" / sources[card["snd"]]["file"]
                assert hashlib.sha256(recording.read_bytes()).hexdigest() == sources[card["snd"]]["sha256"]
                for selector in (".ph-plays", ".ph-sym"):
                    page.evaluate("__audioEvents = []; __played = []")
                    active.locator(selector).click()
                    assert page.evaluate("__audioEvents") == [["clip", card["snd"]]], (i, selector)
                    assert page.evaluate("__played") == [card["snd"]]
                    page.evaluate("stopPlayback()")
                active.locator(".ph-sym").focus()
                page.evaluate("__audioEvents = []")
                page.keyboard.press("Enter")
                assert page.evaluate("__audioEvents") == [["clip", card["snd"]]]
                page.evaluate("stopPlayback(); __audioEvents = []")
                active.locator(".ph-wordline").click()
                assert page.evaluate("__audioEvents") == [["chain", card["word"]]]
                page.evaluate("stopPlayback(); __audioEvents = []")
                active.locator(".act-all").click()
                assert page.evaluate("__audioEvents")[0] == ["chain", card["snd"]]
                assert page.evaluate("pagerState.cards[pagerState.idx]._fullIds.slice(0,7)") == [card["snd"]] * 3 + [card["word"]] * 3 + [card["sentence"]]
                page.evaluate("stopPlayback()")

            # Decode the real MP3s, rather than only checking filenames.
            decoded = page.evaluate("""async ids => {
              const ctx = new AudioContext(); const result = [];
              for (const id of ids) {
                const response = await fetch(audioUrl(id));
                if (!response.ok) throw new Error(id + ': ' + response.status);
                const buffer = await ctx.decodeAudioData(await response.arrayBuffer());
                const samples = buffer.getChannelData(0);
                const peak = samples.reduce((p,v) => Math.max(p, Math.abs(v)), 0);
                result.push([id, buffer.duration, peak]);
              }
              await ctx.close(); return result;
            }""", list(sources))
            assert len(decoded) == 19
            assert all(0.1 < duration < 5 and 0.005 < peak <= 1 for _, duration, peak in decoded), decoded
            assert not page.evaluate("document.documentElement.scrollWidth > innerWidth")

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
        print("PASS: all 22 phonics cards, 19 decoded recordings and SHA256s, separate sound/word/full-card playback, saved history resume")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    run()
