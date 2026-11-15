#!/usr/bin/env python3
"""Regression: playback heals itself instead of staying silent until a restart.

Real Chromium audio (autoplay allowed so a context can run headless), real taps
on memory-palace cards. "Audible" = a WebAudio source on a running context
whose clock advances, or a playing <audio> element whose time advances.

  A  baseline tap plays
  B  app back from background with a dead context (reports "running", clock
     frozen) -> the next tap rebuilds the context and plays
  B2 the same dead context without any visibility event -> the first tap
     notices the frozen clock and retries on a fresh <audio>; the next tap is
     back on a new WebAudio context
  C  context "interrupted" with a resume() that never settles -> tap plays
  D  25 rapid taps across cards -> the last one plays, one highlight only
  E  tapping a card while the clockwise read-through runs -> the tap plays,
     the read-through stops
  F  a missing (404) clip -> notice shown, the next tap plays on a fresh element
Env SELF_HEAL_INDEX=<html> serves another index.html (e.g. the pre-fix page)
and REPORT_ONLY=1 prints results without failing (used for the before/after)."""
import json
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from chrome_path import CHROME_PATH

ROOT = Path(__file__).resolve().parents[1]
ALT = os.environ.get("SELF_HEAL_INDEX")
REPORT = os.environ.get("REPORT_ONLY") == "1"
raw = (ROOT / "assets/palace_scenes.js").read_text(encoding="utf-8")
DATA = json.loads(raw[raw.index("{"):raw.rstrip().rstrip(";").rindex("}") + 1])
TOPIC5 = next(n for n, t in DATA.items() if t.get("topicNo") == 5)
SPOTS = [h["id"] for h in DATA[TOPIC5]["scenes"][0]["hotspots"]]

class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass
    def do_GET(self):
        if ALT and self.path.split("?")[0] in ("/", "/index.html"):
            body = Path(ALT).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        return super().do_GET()

server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/"

AUDIBLE = """(wait) => new Promise(res => {
  const c = actx, t0 = c ? c.currentTime : 0, src = curSource, m = player, mt0 = m.currentTime;
  setTimeout(() => {
    const web = !!(src && actx === c && c && c.state === 'running' && c.currentTime - t0 > 0.08);
    const el = !player.paused && player.currentTime > 0.05 && (player !== m || player.currentTime > mt0);
    res({web: web, el: el, audible: web || el, state: actx ? actx.state : null,
         health: window.__audioHealth ? Object.assign({}, window.__audioHealth) : null});
  }, wait || 450);
})"""
FREEZE = """async () => {
  const c = actx;
  await c.suspend();
  Object.defineProperty(c, 'state', {configurable: true, get: () => 'running'});
  c.resume = () => Promise.resolve();
}"""
BACKGROUND = """async () => {
  Object.defineProperty(document, 'hidden', {configurable: true, get: () => !!window.__hidden});
  Object.defineProperty(document, 'visibilityState', {configurable: true, get: () => window.__hidden ? 'hidden' : 'visible'});
  window.__hidden = true; document.dispatchEvent(new Event('visibilitychange'));
  await new Promise(r => setTimeout(r, 300));
  window.__hidden = false; document.dispatchEvent(new Event('visibilitychange'));
}"""
results = []

def record(name, res, want=True):
    ok = bool(res["audible"]) == want
    results.append((name, ok, res))
    print(("PASS " if ok else "FAIL ") + name, json.dumps(res, ensure_ascii=False))
    if not ok and not REPORT:
        raise AssertionError(name)

try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME_PATH, headless=True,
                                     args=["--autoplay-policy=no-user-gesture-required"])
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto(url, wait_until="domcontentloaded")
        page.locator("#tab-words").click()
        page.evaluate("(n) => openTopicCollection(TOPIC_RECORDS.find(t => t.group.name === n))", TOPIC5)
        page.wait_for_timeout(400)
        page.evaluate("(ids) => ids.forEach(id => loadBuffer(id, () => {}))", SPOTS)
        page.wait_for_timeout(1200)

        def card(i):
            return page.locator(f'#topic-palace .palace-spot[data-a="{SPOTS[i % len(SPOTS)]}"] .palace-card')

        def tap(i, wait=450):
            card(i).click()
            return page.evaluate(AUDIBLE, wait)

        def settle():
            page.evaluate("() => stopPlayback()")
            page.wait_for_timeout(150)

        record("A baseline tap plays", tap(0)); settle()

        page.evaluate(FREEZE)
        page.evaluate(BACKGROUND)
        page.wait_for_timeout(900)
        record("B tap after background with a dead (frozen) context", tap(1)); settle()
        record("B tap again", tap(2)); settle()

        page.evaluate(FREEZE)
        r = tap(3, 800)  # frozen clock detected ~450 ms after start -> fresh <audio>
        record("B2 first tap on a silently dead context (no visibility event)", r); settle()
        record("B2 next tap", tap(4)); settle()

        page.evaluate("""() => { const c = actx;
          Object.defineProperty(c, 'state', {configurable: true, get: () => 'interrupted'});
          c.resume = () => new Promise(() => {}); }""")
        record("C tap with an interrupted context whose resume never settles", tap(5, 1300)); settle()

        for k in range(25):
            card(k).click(delay=0)
        r = page.evaluate(AUDIBLE, 300)
        r["playing_marks"] = page.evaluate("document.querySelectorAll('.playing').length")
        record("D last of 25 rapid taps plays", r)
        if not REPORT:
            assert r["playing_marks"] == 1, r
        settle()

        page.locator("#topic-palace-once").click()
        page.wait_for_timeout(1500)
        r = tap(6)
        r["chain_on"] = page.evaluate("document.getElementById('topic-palace-once').classList.contains('on')")
        record("E tap during clockwise read-through plays", r)
        if not REPORT:
            assert not r["chain_on"], r
        settle()

        page.evaluate("() => { actx && (actx.__x = 1); playClip('no_such_clip_zz', null); }")
        page.wait_for_timeout(2500)
        notice = page.evaluate("(() => { const n = document.getElementById('audio-playback-notice'); return !!(n && !n.hidden); })()")
        print(("PASS " if notice else "FAIL ") + "F missing clip shows the notice")
        if not notice and not REPORT:
            raise AssertionError("notice")
        record("F next tap after a failed clip plays", tap(7)); settle()
        if not REPORT:
            assert not errors, errors
        browser.close()
    bad = [n for n, ok, _ in results if not ok]
    print(("REPORT " if REPORT else "PASS ") + f"audio self-heal: {len(results) - len(bad)}/{len(results)} audible" +
          (f"; silent: {bad}" if bad else ""))
finally:
    server.shutdown()
