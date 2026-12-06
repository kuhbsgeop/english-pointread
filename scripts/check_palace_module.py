#!/usr/bin/env python3
"""Bottom 记忆宫殿: directory, picture paging, fullscreen, solo card, sequence."""
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

from chrome_path import CHROME_PATH

ROOT = Path(__file__).resolve().parents[1]
raw = (ROOT / "assets" / "palace_gallery.js").read_text(encoding="utf-8")
GALLERY = json.loads(raw[raw.index("[") : raw.rindex("]") + 1])
assert len(GALLERY) == 49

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
SHOTS = Path("/opt/cursor/artifacts")


def fit(page, stage_sel, board_sel):
    return page.evaluate("""(sels) => {
      const stage = document.querySelector(sels[0]).getBoundingClientRect();
      const board = document.querySelector(sels[1]).getBoundingClientRect();
      const img = document.querySelector(sels[1] + ' .palace-bg');
      return {
        fit: getComputedStyle(img).objectFit,
        ratio: board.width / board.height,
        inside: board.left >= stage.left - 2 && board.right <= stage.right + 2 &&
                board.top >= stage.top - 2 && board.bottom <= stage.bottom + 2,
        fills: board.width >= stage.width - 2 || board.height >= stage.height - 2,
        stage: [stage.width, stage.height],
        board: [board.width, board.height]
      };
    }""", [stage_sel, board_sel])


def main():
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME_PATH, headless=True)

        # Desktop window: directory, pictures, fullscreen fits without a landscape lock.
        ctx = browser.new_context(viewport={"width": 1280, "height": 800})
        page = ctx.new_page()
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto(url, wait_until="domcontentloaded")
        page.locator("#tab-palace").click()
        assert page.locator("#palace-directory").is_visible()
        assert page.locator("#palace-directory-list button").count() >= 40
        page.locator("#palace-directory-list button").nth(15).click()  # topic 16, two pictures
        page.wait_for_selector("#palace-images", state="visible")
        assert page.locator("#palace-module-count").inner_text().startswith("16-1")
        page.locator("#palace-next").click()
        assert page.locator("#palace-module-count").inner_text().startswith("16-2")
        page.locator("#palace-back").click()
        assert page.locator("#palace-directory").is_visible()
        page.locator("#palace-directory-list button").first.click()
        page.wait_for_function("() => document.querySelector('#palace-board .palace-bg') && document.querySelector('#palace-board .palace-bg').complete")
        box = fit(page, "#palace-stage", "#palace-board")
        assert box["fit"] == "contain" and abs(box["ratio"] - 16 / 9) < 0.04 and box["inside"], box
        # Hidden zone is the same bottom-center hit as the topic viewer.
        seq = page.locator("#palace-board .palace-seq-hit").bounding_box()
        board_box = page.locator("#palace-board").bounding_box()
        assert seq["y"] > board_box["y"] + board_box["height"] * 0.7, (seq, board_box)
        page.evaluate("""() => {
          localStorage.removeItem('english_palace_state_v1');
          window.__read = [];
          playOne = function (id, done) { window.__read.push(id); setTimeout(done, 15); };
        }""")
        page.locator("#palace-board .palace-seq-hit").click()
        n = len(GALLERY[0]["wordIds"])
        page.wait_for_function("(n) => window.__read && window.__read.length >= n", arg=n)
        assert page.evaluate("window.__read") == GALLERY[0]["wordIds"]
        # Blink sits on the label dot, against the card, not as a stray second dot.
        near = page.evaluate("""() => {
          const spot = document.querySelector('#palace-board .palace-spot.playing');
          const card = spot.querySelector('.palace-card').getBoundingClientRect();
          const dot = spot.querySelector('.palace-dot').getBoundingClientRect();
          const cx = dot.left + dot.width / 2, cy = dot.top + dot.height / 2;
          return Math.hypot(cx - (card.left + card.width / 2), cy - card.bottom);
        }""")
        assert near < 36, near
        page.evaluate("() => document.getElementById('palace-read-once').click()")
        # A printed card point-reads in place. It must not open the word-card pager.
        page.evaluate("() => { window.__read = []; }")
        page.locator("#palace-board .palace-card").first.click()
        page.wait_for_timeout(50)
        assert page.locator("#pager").is_hidden()
        assert page.evaluate("pagerState") is None
        heard_one = page.evaluate("window.__read")
        assert heard_one == [GALLERY[0]["wordIds"][0]], heard_one
        # Blank tap opens fullscreen fitted to the computer window, not rotated.
        blank = page.evaluate("""() => {
          const b = document.getElementById('palace-board').getBoundingClientRect();
          for (let fy = 0.2; fy <= 0.75; fy += 0.05) {
            for (let fx = 0.15; fx <= 0.85; fx += 0.05) {
              const x = b.left + b.width * fx, y = b.top + b.height * fy;
              const el = document.elementFromPoint(x, y);
              if (el && (el.id === 'palace-board' || el.classList.contains('palace-bg'))) return [x, y];
            }
          }
          return null;
        }""")
        assert blank, "desktop blank point"
        page.mouse.click(blank[0], blank[1])
        page.wait_for_selector("#palace-read", state="visible")
        page.wait_for_function("() => document.getElementById('palace-read-board').getBoundingClientRect().width > 100")
        read_box = fit(page, "#palace-read-stage", "#palace-read-board")
        assert read_box["fit"] == "contain" and abs(read_box["ratio"] - 16 / 9) < 0.04, read_box
        assert page.evaluate("() => !document.getElementById('palace-read-stage').style.transform.includes('rotate')")
        page.screenshot(path=str(SHOTS / "palace-read-desktop.png"))
        page.locator("#palace-read-loop").click()
        page.wait_for_timeout(80)
        assert "停止" in page.locator("#palace-read-loop").inner_text()
        page.locator("#palace-read-exit").click()
        page.locator("#palace-back").click()
        page.locator("#palace-directory-list button").nth(15).click()
        page.wait_for_function("() => document.querySelector('#palace-board .palace-bg').complete")
        blank16 = page.evaluate("""() => {
          const b = document.getElementById('palace-board').getBoundingClientRect();
          for (let fy = 0.2; fy <= 0.75; fy += 0.05) {
            for (let fx = 0.15; fx <= 0.85; fx += 0.05) {
              const x = b.left + b.width * fx, y = b.top + b.height * fy;
              const el = document.elementFromPoint(x, y);
              if (el && (el.id === 'palace-board' || el.classList.contains('palace-bg'))) return [x, y];
            }
          }
          return null;
        }""")
        assert blank16, "topic 16 blank"
        page.mouse.click(blank16[0], blank16[1])
        page.wait_for_selector("#palace-read", state="visible")
        page.locator("#palace-read-next").click()
        assert page.locator("#palace-read").is_visible()
        assert page.locator("#pager").is_hidden()
        assert page.evaluate("pagerState") is None
        assert page.locator("#palace-module-count").inner_text().startswith("16-2")
        page.locator("#palace-read-board .palace-card").first.click()
        page.wait_for_timeout(40)
        assert page.locator("#pager").is_hidden()
        page.locator("#palace-read-close").click()
        page.locator("#palace-directory-list button").first.click()
        page.wait_for_function("() => document.querySelector('#palace-board .palace-bg').complete")
        page.mouse.click(blank[0], blank[1])
        page.wait_for_selector("#palace-read", state="visible")
        page.locator("#palace-read-exit").click()
        assert page.locator("#palace-read").is_hidden()
        assert page.locator("#palace-images").is_visible()
        page.mouse.click(blank[0], blank[1])
        page.wait_for_selector("#palace-read", state="visible")
        page.locator("#palace-read-close").click()
        assert page.locator("#palace-directory").is_visible()
        assert page.locator("#palace-read").is_hidden()
        ctx.close()
        print(f"  desktop: directory, 16-1/16-2, contain {read_box['board'][0]:.0f}x{read_box['board'][1]:.0f}, solo card, sequence {n}")

        # Phone WebView: portrait frame rotates to landscape and asks Android to lock.
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        ctx.add_init_script(BRIDGE)
        page = ctx.new_page()
        page.on("pageerror", lambda err: errors.append("phone " + str(err)))
        page.goto(url, wait_until="domcontentloaded")
        page.locator("#tab-palace").click()
        page.locator("#palace-directory-list button").first.click()
        page.wait_for_function("() => document.querySelector('#palace-board .palace-bg').complete")
        page.locator("#palace-board .palace-seq-hit").click()
        page.evaluate("""() => {
          const b = document.getElementById('palace-board').getBoundingClientRect();
          const x = b.left + b.width * 0.5, y = b.top + b.height * 0.45;
          const el = document.elementFromPoint(x, y);
          if (el && el.classList.contains('palace-bg')) el.parentNode.dispatchEvent(new PointerEvent('pointerup', {bubbles:true, clientX:x, clientY:y, pointerId:1}));
        }""")
        # pointerup without matching pointerdown may not open; click the background via evaluate calling open through a real mouse click
        blank = page.evaluate("""() => {
          const b = document.getElementById('palace-board').getBoundingClientRect();
          for (let fy = 0.2; fy <= 0.75; fy += 0.07) {
            for (let fx = 0.15; fx <= 0.85; fx += 0.1) {
              const x = b.left + b.width * fx, y = b.top + b.height * fy;
              const el = document.elementFromPoint(x, y);
              if (el && (el.id === 'palace-board' || el.classList.contains('palace-bg'))) return [x, y];
            }
          }
          return null;
        }""")
        assert blank, "phone blank"
        page.mouse.click(blank[0], blank[1])
        page.wait_for_selector("#palace-read", state="visible")
        page.wait_for_timeout(100)
        phone = page.evaluate("""() => ({
          rotated: document.getElementById('palace-read-stage').style.transform.includes('rotate(90deg)'),
          bridge: window.__bridge.filter(x => x[0] === 'viewer')
        })""")
        assert phone["rotated"], phone
        assert ["viewer", True] in phone["bridge"], phone
        page.screenshot(path=str(SHOTS / "palace-read-phone-landscape.png"))
        # Pinch zooms the board and the card stays on that board.
        zoomed = page.evaluate("""() => {
          const el = document.getElementById('palace-read');
          const r = el.getBoundingClientRect();
          function fire(type, points) {
            const touches = points.map(p => new Touch({identifier: p.id, target: el, clientX: p.x, clientY: p.y}));
            el.dispatchEvent(new TouchEvent(type, {bubbles: true, cancelable: true, touches, targetTouches: touches, changedTouches: touches}));
          }
          const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
          fire('touchstart', [{id:1,x:cx-30,y:cy},{id:2,x:cx+30,y:cy}]);
          fire('touchmove', [{id:1,x:cx-90,y:cy},{id:2,x:cx+90,y:cy}]);
          fire('touchend', []);
          const board = document.getElementById('palace-read-board');
          const card = board.querySelector('.palace-card');
          return {transform: board.style.transform, card: !!card};
        }""")
        assert "scale(" in zoomed["transform"] and zoomed["card"], zoomed
        # After zoom, the card still opens the single dialogue.
        page.wait_for_timeout(500)
        page.evaluate("""() => {
          window.__read = [];
          playOne = function (id, done) { window.__read.push(id); setTimeout(done, 15); };
          document.querySelector('#palace-read-board .palace-card').click();
        }""")
        page.wait_for_timeout(40)
        assert page.locator("#pager").is_hidden()
        assert page.evaluate("pagerState") is None
        assert page.evaluate("window.__read.length") == 1
        assert page.locator("#palace-read").is_visible()
        page.locator("#palace-read-close").click()
        assert page.locator("#palace-directory").is_visible()
        assert ["viewer", False] in page.evaluate("window.__bridge")
        ctx.close()
        print("  phone webview: landscape rotate, pinch, solo card, close returns to directory")

        # WeChat web-view asks the mini program to go landscape.
        ctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True,
            user_agent="Mozilla/5.0 MicroMessenger miniProgram")
        page = ctx.new_page()
        page.on("pageerror", lambda err: errors.append("wx " + str(err)))
        page.add_init_script("""window.__wxOrient = [];
          window.WeixinJSBridge = { invoke: function (name, arg) {
            if (arg && arg.name === 'setPageOrientation') window.__wxOrient.push(arg.arg.orientation);
          }};""")
        page.goto(url, wait_until="domcontentloaded")
        page.locator("#tab-palace").click()
        page.locator("#palace-directory-list button").first.click()
        page.wait_for_function("() => document.querySelector('#palace-board .palace-bg').complete")
        blank = page.evaluate("""() => {
          const b = document.getElementById('palace-board').getBoundingClientRect();
          for (let fy = 0.2; fy <= 0.75; fy += 0.07) {
            for (let fx = 0.15; fx <= 0.85; fx += 0.1) {
              const x = b.left + b.width * fx, y = b.top + b.height * fy;
              const el = document.elementFromPoint(x, y);
              if (el && (el.id === 'palace-board' || el.classList.contains('palace-bg'))) return [x, y];
            }
          }
          return null;
        }""")
        assert blank, "wechat blank"
        page.mouse.click(blank[0], blank[1])
        page.wait_for_selector("#palace-read", state="visible")
        orient = page.evaluate("window.__wxOrient")
        assert "landscape" in orient, orient
        page.locator("#palace-read-exit").click()
        assert "portrait" in page.evaluate("window.__wxOrient")
        assert page.locator("#palace-images").is_visible()
        ctx.close()
        print("  wechat web-view: setPageOrientation landscape, 退出全屏 restores portrait")

        browser.close()
    assert not errors, errors
    print("PASS palace module")


if __name__ == "__main__":
    raise SystemExit(main() or 0)
