#!/usr/bin/env python3
"""Browser regression: memory-palace fullscreen viewer, saved progress, keep-awake.

* tapping a blank part of the palace picture opens the viewer; only × closes it
  (backdrop, Escape, and history back leave it open)
* every portrait viewport, including iPad, CSS-rotates the stage 90° so the
  picture is landscape and fills the screen; a landscape viewport stays upright
* two-finger pinch zooms in from the fit size and cannot shrink below it
* the corner control bar (连读 / 循环 / 隐藏词卡) starts expanded and collapses
  to one small toggle in the same corner; tapping the toggle expands it again
* inside the viewer every card sits next to its dot inside the picture, cards
  and dots call playClip(id), clockwise read / loop / hide-cards work
* Android bridge: setPalaceViewer(true/false), setKeepScreenOn(true/false)
* 点读要保存: last word, unfinished route, hide-cards, loop survive a reload; the
  read-through resumes at the saved word; tapped words are marked visited
Optional argv[1]: directory for *_viewer screenshots."""
import json
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from chrome_path import CHROME_PATH

ROOT = Path(__file__).resolve().parents[1]
SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
raw = (ROOT / "assets/palace_scenes.js").read_text(encoding="utf-8")
DATA = json.loads(raw[raw.index("{"):raw.rstrip().rstrip(";").rindex("}") + 1])
TOPIC5 = next(n for n, t in DATA.items() if t.get("topicNo") == 5)
MULTI = next((n for n, t in DATA.items() if len(t["scenes"]) > 1), None)

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/"

BRIDGE = """window.__bridge = [];
window.EPAndroid = {
  setPalaceViewer: function (v) { window.__bridge.push(['viewer', !!v]); },
  setKeepScreenOn: function (v) { window.__bridge.push(['awake', !!v]); }
};"""
STUB = """() => {
  window.__clips = [];
  window.__origClip = playClip;
  playClip = function (id, el) { window.__clips.push(id); return window.__origClip(id, el); };
  /* silent, fast clip so chains run deterministically */
  playOne = function (id, done) { window.__clips.push('one:' + id); setTimeout(done, 30); };
}"""

def open_topic(page, name):
    page.evaluate("""(name) => openTopicCollection(TOPIC_RECORDS.find(t => t.group.name === name))""", name)
    page.wait_for_timeout(250)

def blank_point(page, sel):
    """screen point on a picture where nothing but the picture is hit"""
    return page.evaluate("""(sel) => {
      const b = document.querySelector(sel);
      if (!b.closest('#palace-viewer')) b.scrollIntoView({block: 'center', behavior: 'instant'});
      const r = b.getBoundingClientRect();
      for (let fy = .5; fy < .98; fy += .04) for (let fx = .5; fx < .98; fx += .03) {
        for (const sx of [1, -1]) {
          const x = r.left + r.width * (sx > 0 ? fx : 1 - fx), y = r.top + r.height * fy;
          if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) continue;
          const el = document.elementFromPoint(x, y);
          if (el === b || (el && el.classList.contains('palace-bg') && el.parentNode === b)) return [x, y];
        }
      }
      return null;
    }""", sel)

def viewer_geometry(page):
    return page.evaluate("""() => {
      const board = document.querySelector('#palace-viewer .palace:not([hidden])');
      const br = board.getBoundingClientRect();
      const out = {board: [br.left, br.top, br.width, br.height], far: [], outside: [], overlaps: 0,
                   rotated: document.getElementById('palace-viewer').classList.contains('pv-rotated'),
                   vw: innerWidth, vh: innerHeight, spots: 0};
      const rects = [], ids = [];
      board.querySelectorAll('.palace-spot').forEach(s => {
        out.spots++;
        const d = s.querySelector('.palace-dot').getBoundingClientRect();
        const c = s.querySelector('.palace-card').getBoundingClientRect();
        const cx = d.left + d.width / 2, cy = d.top + d.height / 2;
        const dx = Math.max(c.left - cx, 0, cx - c.right), dy = Math.max(c.top - cy, 0, cy - c.bottom);
        if (Math.hypot(dx, dy) > 18) out.far.push(s.dataset.a + ':' + Math.round(Math.hypot(dx, dy)));
        if (c.left < br.left - 1 || c.right > br.right + 1 || c.top < br.top - 1 || c.bottom > br.bottom + 1)
          out.outside.push(s.dataset.a);
        rects.push(c); ids.push(s.dataset.a);
      });
      for (let i = 0; i < rects.length; i++) for (let j = i + 1; j < rects.length; j++) {
        const a = rects[i], b = rects[j];
        if (a.left < b.right - 2 && a.right > b.left + 2 && a.top < b.bottom - 2 && a.bottom > b.top + 2) {
          out.overlaps++; out.pairs = (out.pairs || []).concat([ids[i] + '/' + ids[j]]); }
      }
      return out;
    }""")

def check_viewer_inside(page, label, expect_rotated):
    g = viewer_geometry(page)
    assert g["rotated"] == expect_rotated, (label, g)
    x, y, w, h = g["board"]
    long_side, short_side = max(w, h), min(w, h)
    assert abs(long_side / short_side - 16 / 9) < 0.03, (label, g["board"])
    # The 16:9 picture fills the viewport width or the viewport height
    # (letterboxed on the other axis). Portrait viewports, including iPad,
    # use CSS rotation, so the bounding box is tall. Landscape stays upright.
    assert w >= g["vw"] - 2 or h >= g["vh"] - 2, (label, g)
    assert not g["far"], (label, "cards away from dots", g["far"])
    assert not g["outside"], (label, "cards clipped", g["outside"])
    print(f"  {label}: board {round(w)}x{round(h)} rotated={g['rotated']} spots={g['spots']} overlapping pairs={g['overlaps']} {g.get('pairs') or ''}")
    return g

try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME_PATH, headless=True)

        # ---------- portrait phone, Android app (bridge present) ----------
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True)
        ctx.add_init_script(BRIDGE)
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto(url, wait_until="domcontentloaded")
        page.evaluate("() => localStorage.removeItem('english_palace_state_v1')")
        page.locator("#tab-words").click()
        page.evaluate(STUB)
        open_topic(page, TOPIC5)
        page.wait_for_function("() => [...document.querySelectorAll('#topic-palace .palace-bg')].every(i => i.complete)")
        assert page.evaluate("__keepAwake().on"), "keep-awake while palace on screen"
        assert ["awake", True] in page.evaluate("__bridge"), page.evaluate("__bridge")
        pt = blank_point(page, "#topic-palace .palace")
        assert pt, "no blank point on picture"
        page.mouse.click(*pt)
        page.wait_for_timeout(300)
        assert page.locator("#palace-viewer").is_visible(), "blank tap opens the viewer"
        assert ["viewer", True] in page.evaluate("__bridge"), "Android asked for landscape"
        g = check_viewer_inside(page, "390x844 portrait phone (CSS landscape)", True)
        # history back / browser back must not dismiss the locked viewer
        page.evaluate("() => history.back()")
        page.wait_for_timeout(200)
        assert page.locator("#palace-viewer").is_visible(), "back must not close the viewer"
        page.keyboard.press("Escape")
        page.wait_for_timeout(100)
        assert page.locator("#palace-viewer").is_visible(), "Escape must not close the viewer"
        # blank tap inside the viewer does not close it; only × does
        vpt = blank_point(page, "#palace-viewer .palace")
        page.mouse.click(*vpt)
        page.wait_for_timeout(150)
        assert page.locator("#palace-viewer").is_visible(), "blank tap must not close the viewer"
        # tap a card and a dot inside the rotated viewer
        first = DATA[TOPIC5]["scenes"][0]["hotspots"]
        page.evaluate("() => { __clips.length = 0; }")
        page.locator(f'#palace-viewer .palace-spot[data-a="{first[0]["id"]}"] .palace-card').click()
        page.locator(f'#palace-viewer .palace-spot[data-a="{first[1]["id"]}"] .palace-dot').click()
        clips = [c for c in page.evaluate("__clips") if not c.startswith("one:")]
        assert clips == [first[0]["id"], first[1]["id"]], clips
        assert page.evaluate("Object.keys(visitedWords).length") >= 1
        if SHOTS:
            SHOTS.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(SHOTS / "palace_05_mobile390_portrait_viewer.png"))
        # control bar: default expanded; collapse to one button; expand again
        assert page.evaluate("""() => {
          const bar = document.getElementById('pv-bar');
          const btn = document.getElementById('pv-bar-toggle');
          const tools = document.getElementById('pv-bar-tools');
          return !!bar && !bar.classList.contains('collapsed')
            && btn.getAttribute('aria-expanded') === 'true'
            && getComputedStyle(tools).display !== 'none'
            && document.getElementById('pv-once').offsetHeight > 0;
        }"""), "control bar should start expanded"
        page.locator("#pv-bar-toggle").click()
        page.wait_for_timeout(150)
        assert page.evaluate("""() => {
          const bar = document.getElementById('pv-bar');
          const btn = document.getElementById('pv-bar-toggle');
          const tools = document.getElementById('pv-bar-tools');
          return bar.classList.contains('collapsed')
            && btn.getAttribute('aria-expanded') === 'false'
            && getComputedStyle(tools).display === 'none'
            && document.getElementById('pv-once').offsetHeight === 0
            && btn.offsetHeight >= 30 && btn.offsetWidth >= 30;
        }"""), "collapsed bar should be a single small toggle"
        if SHOTS:
            page.screenshot(path=str(SHOTS / "palace_05_mobile390_portrait_viewer_collapsed.png"))
        # collapsing must not close the viewer or move cards off their dots
        assert page.locator("#palace-viewer").is_visible()
        check_viewer_inside(page, "390 portrait after collapse", True)
        page.locator("#pv-bar-toggle").click()
        page.wait_for_timeout(150)
        assert page.evaluate("""() => !document.getElementById('pv-bar').classList.contains('collapsed')
          && document.getElementById('pv-once').offsetHeight > 0"""), "toggle expands the bar again"
        # clockwise read-through in the viewer resumes at the saved word (first[1])
        page.evaluate("() => { __clips.length = 0; }")
        page.locator("#pv-once").click()
        page.wait_for_timeout(120 + 470 * 3)
        played = [c[4:] for c in page.evaluate("__clips") if c.startswith("one:")]
        ids = [h["id"] for h in first]
        assert played and played[0] == ids[1] and played == ids[1:1 + len(played)], played
        page.wait_for_function("() => !document.getElementById('pv-once').classList.contains('on')", timeout=45000)
        st = page.evaluate("() => JSON.parse(localStorage.getItem('english_palace_state_v1'))")[TOPIC5]
        assert st["resume"] is False and st["last"] == ids[-1] and st["loop"] is False, st
        # loop + hide-cards inside the viewer
        page.locator("#pv-loop").click()
        page.wait_for_timeout(200)
        assert page.locator("#pv-loop.on").count() == 1
        page.locator("#pv-hide").check()
        page.wait_for_timeout(350)
        assert page.evaluate("getComputedStyle(document.querySelector('#palace-viewer .palace-card')).opacity") == "0"
        page.locator("#pv-loop").click()  # stop
        page.locator("#pv-hide").uncheck()
        # Android after the native rotation: landscape viewport, no CSS rotation
        page.set_viewport_size({"width": 844, "height": 390})
        page.wait_for_timeout(300)
        check_viewer_inside(page, "844x390 Android after rotation", False)
        if SHOTS:
            page.screenshot(path=str(SHOTS / "palace_05_android_landscape_viewer.png"))
        # iPad portrait is CSS-rotated to landscape; iPad landscape stays upright.
        page.set_viewport_size({"width": 820, "height": 1180})
        page.wait_for_timeout(300)
        check_viewer_inside(page, "820x1180 iPad portrait (CSS landscape)", True)
        if SHOTS:
            page.screenshot(path=str(SHOTS / "palace_05_ipad_portrait_820x1180_viewer.png"))
        page.set_viewport_size({"width": 1180, "height": 820})
        page.wait_for_timeout(300)
        check_viewer_inside(page, "1180x820 iPad landscape (no CSS rotation)", False)
        # Pinch: cannot shrink past the fit size; pinch-out zooms in; pinch-in returns to 1.
        def pinch(start, end):
            page.evaluate("""([start, end]) => {
              const el = document.getElementById('palace-viewer');
              function touch(id, x, y) {
                return new Touch({identifier: id, target: el, clientX: x, clientY: y,
                  pageX: x, pageY: y, screenX: x, screenY: y});
              }
              function fire(type, points) {
                const touches = points.map(p => touch(p[0], p[1], p[2]));
                el.dispatchEvent(new TouchEvent(type, {bubbles: true, cancelable: true,
                  touches: type === 'touchend' ? [] : touches, targetTouches: type === 'touchend' ? [] : touches,
                  changedTouches: touches}));
              }
              fire('touchstart', start);
              fire('touchmove', end);
              fire('touchend', end);
            }""", [start, end])
        pinch([[1, 500, 400], [2, 680, 400]], [[1, 560, 400], [2, 620, 400]])
        shrunk = page.evaluate("() => __palaceZoom()")
        assert shrunk["scale"] == 1 and shrunk["panX"] == 0, shrunk
        pinch([[1, 560, 400], [2, 640, 400]], [[1, 200, 400], [2, 980, 400]])
        zoomed = page.evaluate("() => __palaceZoom()")
        assert zoomed["scale"] == 1.4, zoomed
        assert page.locator("#palace-viewer").is_visible(), "pinch must not close the viewer"
        pinch([[1, 200, 300], [2, 980, 300]], [[1, 560, 300], [2, 620, 300]])
        back = page.evaluate("() => __palaceZoom()")
        assert back["scale"] == 1, back
        if SHOTS:
            page.screenshot(path=str(SHOTS / "palace_05_ipad_landscape_1180x820_viewer.png"))
        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(200)
        page.locator("#pv-close").click()
        page.wait_for_timeout(200)
        assert not page.locator("#palace-viewer").is_visible()
        assert page.evaluate("__bridge").count(["viewer", False]) >= 1, "Android orientation restored"
        assert page.locator("#topic-palace").is_visible()
        # every palace topic: viewer geometry in portrait phone
        for name in DATA:
            open_topic(page, name)
            for si in range(len(DATA[name]["scenes"])):
                page.evaluate("(i) => openPalaceViewer(i)", si)
                page.wait_for_function("() => [...document.querySelectorAll('#palace-viewer .palace-bg')].every(i => i.complete)")
                page.evaluate("() => window.dispatchEvent(new Event('resize'))")
                page.wait_for_timeout(120)
                check_viewer_inside(page, f"{name} scene {si + 1} @390 portrait", True)
                page.evaluate("() => closePalaceViewer()")
        # 点读要保存: state survives a reload
        open_topic(page, TOPIC5)
        page.locator("#topic-palace-hide").check()
        third = first[2]["id"]
        page.locator("#topic-palace-hide").uncheck()
        page.locator(f'#topic-palace .palace-spot[data-a="{third}"] .palace-dot').dispatch_event("click")
        page.locator("#topic-palace-hide").check()
        page.reload(wait_until="domcontentloaded")
        page.locator("#tab-words").click()
        page.evaluate(STUB)
        open_topic(page, TOPIC5)
        assert page.locator("#topic-palace-hide").is_checked(), "hide-cards restored"
        assert page.locator("#topic-palace.hide-cards").count() == 1
        assert page.locator(f'#topic-palace .palace-spot.palace-last[data-a="{third}"]').count() == 1
        note = page.locator("#topic-palace-resume").inner_text()
        assert first[2]["word"] in note and "继续" in note, note
        assert page.evaluate("(k) => !!visitedWords[WORD_CARD_BY_ID[k]._resumeKey]", third)
        page.evaluate("() => { __clips.length = 0; }")
        page.locator("#topic-palace-once").click()
        page.wait_for_timeout(200)
        played = [c[4:] for c in page.evaluate("__clips") if c.startswith("one:")]
        assert played and played[0] == third, played
        page.evaluate("() => stopPlayback()")
        print("  saved state restored after reload:", note)
        # leaving the topic releases keep-awake
        page.evaluate("() => closeTopicCollection()")
        page.wait_for_timeout(100)
        assert not page.evaluate("__keepAwake().on")
        assert page.evaluate("__bridge")[-1] == ["awake", False], page.evaluate("__bridge")[-3:]
        assert not errors, errors
        ctx.close()

        # ---------- portrait phone browser / WeChat web-view (no bridge) ----------
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True,
                                  user_agent="Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120 Mobile MicroMessenger/8.0.50 miniProgram")
        page = ctx.new_page()
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto(url, wait_until="domcontentloaded")
        page.locator("#tab-words").click()
        page.evaluate(STUB)
        open_topic(page, TOPIC5)
        page.evaluate("() => openPalaceViewer(0)")
        page.wait_for_function("() => [...document.querySelectorAll('#palace-viewer .palace-bg')].every(i => i.complete)")
        page.wait_for_timeout(200)
        check_viewer_inside(page, "390x844 WeChat web-view (CSS landscape)", True)
        assert page.evaluate("!document.fullscreenElement"), "WeChat: no Fullscreen API call"
        if SHOTS:
            page.screenshot(path=str(SHOTS / "palace_05_wechat390_portrait_viewer.png"))
        page.locator("#pv-close").click()
        assert not errors, errors
        ctx.close()

        # ---------- desktop ----------
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto(url, wait_until="domcontentloaded")
        page.locator("#tab-words").click()
        page.evaluate(STUB)
        open_topic(page, TOPIC5)
        pt = blank_point(page, "#topic-palace .palace")
        page.mouse.click(*pt)
        page.wait_for_function("() => [...document.querySelectorAll('#palace-viewer .palace-bg')].every(i => i.complete)")
        page.wait_for_timeout(300)
        g = check_viewer_inside(page, "1280x800 desktop overlay", False)
        assert g["board"][2] >= 1270, g
        if SHOTS:
            page.screenshot(path=str(SHOTS / "palace_05_desktop_viewer.png"))
        if MULTI:
            page.evaluate("() => closePalaceViewer()")
            open_topic(page, MULTI)
            page.evaluate("() => openPalaceViewer(0)")
            page.wait_for_timeout(200)
            assert page.locator("#pv-scenes button").count() == len(DATA[MULTI]["scenes"])
            page.locator("#pv-scenes button").nth(1).click()
            page.wait_for_timeout(200)
            assert page.evaluate("document.querySelector('#palace-viewer .palace:not([hidden])').dataset.scene") == DATA[MULTI]["scenes"][1]["id"]
            page.evaluate("() => openPalaceViewer(0)")
            page.wait_for_function("() => document.querySelector('#palace-viewer .palace:not([hidden])')")
            second = DATA[MULTI]["scenes"][1]["hotspots"][0]["id"]
            page.evaluate("() => { __clips.length = 0; }")
            page.locator("#pv-once").click()
            page.wait_for_function(
                """(id) => (__clips || []).some(c => c === 'one:' + id)""",
                arg=second, timeout=60000)
            assert page.evaluate("document.querySelector('#palace-viewer .palace:not([hidden])').dataset.scene") == DATA[MULTI]["scenes"][1]["id"]
            page.evaluate("() => stopPlayback()")
        page.locator("#pv-close").click()
        assert not page.locator("#palace-viewer").is_visible()
        assert not errors, errors
        browser.close()
    print("PASS palace viewer: blank tap opens, only × closes (not back or Escape), "
          "CSS landscape on every portrait viewport including iPad, upright on landscape, "
          "pinch zoom stays between the fit size and 140%, collapse/expand control bar, "
          "native landscape via Android bridge, cards/dots/chain/loop/hide in viewer, "
          "saved progress + hide/loop restored after reload, keep-awake on/off")
finally:
    server.shutdown()
