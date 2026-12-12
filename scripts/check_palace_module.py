#!/usr/bin/env python3
"""Exercise the shared palace viewer through the bottom theme directory."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

from chrome_path import CHROME_PATH

ROOT = Path(__file__).resolve().parents[1]
MOBILE = {"viewport": {"width": 390, "height": 844}, "is_mobile": True, "has_touch": True}
ANDROID = """window.__orientation = [];
window.EPAndroid = {setPalaceViewer(on) { __orientation.push(on ? 'landscape' : 'portrait'); }};"""
WECHAT = """window.__orientation = [];
window.__wxjs_environment = 'miniprogram';
window.WeixinJSBridge = {invoke(api, data) {
  if (data.name === 'setPageOrientation') __orientation.push(data.arg.orientation);
}};"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def open_topic(page, url):
    page.set_default_timeout(8000)
    page.goto(url, wait_until="domcontentloaded")
    page.locator("#tab-palace").click()
    directory = page.locator("#palace-directory-list button")
    assert directory.count() >= 40
    directory.filter(has_text="16 · 2 张").click()
    expect(page.locator("#palace-module-count")).to_contain_text("16-1")
    expect(page.locator("#palace-viewer")).to_be_hidden()
    image = page.locator("#palace-board .palace-bg")
    assert image.evaluate("""img => {
      const scene = Object.values(PALACE_SCENES).find(topic => topic.topicNo === 16).scenes[0];
      return img.dataset.review === scene.reviewImage && img.closest('.palace').dataset.scene === scene.id;
    }""")
    page.wait_for_function("document.querySelector('#palace-board .palace-bg').naturalWidth > 0")
    page.evaluate("""() => {
      window.__heard = [];
      PALACE_WORD_GAP_MS = 10;
      playOne = (id, done) => { __heard.push(id); setTimeout(done, 5); };
    }""")


def blank(board):
    point = board.evaluate("""board => {
      const r = board.getBoundingClientRect();
      for (let y = .24; y < .78; y += .07) {
        for (let x = .28; x < .74; x += .07) {
          const px = r.left + x * r.width, py = r.top + y * r.height;
          const offsets = [-10, 0, 10];
          if (offsets.every(dx => offsets.every(dy => document.elementFromPoint(px + dx, py + dy) === board))) {
            return [px, py];
          }
        }
      }
      return null;
    }""")
    assert point, "no unoccupied point in the palace"
    return point


def check_word_sheet(page, fullscreen=False):
    heading = ("#pv-stage" if fullscreen else "#palace-images") + " #palace-sheet"
    expect(page.locator(heading)).to_have_class("palace-sheet open")
    assert page.locator("#palace-sheet-body button").evaluate_all("""buttons => {
      const words = TOPIC_RECORDS[15].group.words.map(word => word[3]);
      return buttons.map(button => button.dataset.wordId).join(',') === words.join(',');
    }""")
    page.evaluate("window.__heard = []")
    word = page.locator("#palace-sheet-body button").last
    word.click()
    ident = word.get_attribute("data-word-id")
    assert page.evaluate("window.__heard") == [ident]
    expect(page.locator("#pager")).to_be_hidden()
    page.locator("#palace-sheet-handle").click()
    expect(page.locator(heading)).to_have_class("palace-sheet")


def touch(cdp, start, end):
    def send(kind, points):
        cdp.send("Input.dispatchTouchEvent", {
            "type": kind,
            "touchPoints": [{"x": x, "y": y, "id": i} for i, (x, y) in enumerate(points)],
        })

    send("touchStart", start)
    for step in range(1, 7):
        fraction = step / 6
        send("touchMove", [(a + (b - a) * fraction, c + (d - c) * fraction)
                           for (a, c), (b, d) in zip(start, end)])
    send("touchEnd", [])


def swipe(board, cdp, dx, dy):
    x, y = blank(board)
    touch(cdp, [(x, y)], [(x + dx, y + dy)])


def check_point_read(page, board):
    page.evaluate("window.__heard = []")
    cards = board.locator(".palace-card")
    index = cards.evaluate_all("""cards => cards.findIndex(card => {
      const rect = card.getBoundingClientRect();
      return document.elementFromPoint(rect.x + rect.width / 2, rect.y + rect.height / 2) === card;
    })""")
    assert index >= 0, "no onscreen word-card target"
    card = cards.nth(index)
    word = card.evaluate("el => el.parentElement.dataset.a")
    card.click()
    assert page.evaluate("window.__heard") == [word]
    expect(page.locator("#pager")).to_be_hidden()
    assert page.evaluate("pagerState") is None


def check_catalog_paging(page, url, cdp=None):
    page.goto(url, wait_until="domcontentloaded")
    page.locator("#tab-palace").click()
    page.locator("#palace-directory-list button").first.click()
    count = page.locator("#palace-module-count")
    inline = page.locator("#palace-board")
    expect(count).to_contain_text("01 ·")
    if cdp:
        swipe(inline, cdp, -90, 0)
    else:
        page.keyboard.press("ArrowRight")
    expect(count).to_contain_text("02 ·", timeout=2000)
    if cdp:
        swipe(inline, cdp, 90, 0)
    else:
        x, y = blank(inline)
        page.mouse.move(x, y)
        page.mouse.wheel(-80, 0)
    expect(count).to_contain_text("01 ·", timeout=2000)
    x, y = blank(inline)
    (page.touchscreen.tap if cdp else page.mouse.click)(x, y)
    expect(page.locator("#palace-viewer")).to_be_visible()
    full = page.locator("#pv-board-wrap .palace:visible")
    if cdp:
        swipe(full, cdp, 0, -90)
    else:
        x, y = blank(full)
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x - 90, y, steps=7)
        page.mouse.up()
    expect(full).to_have_attribute("data-scene", "palace_02")
    expect(page.locator("#palace-module-title")).to_contain_text("核心动词")
    assert page.locator("#palace-sheet-body button").evaluate_all(
        "words => words.length === TOPIC_RECORDS[1].group.words.length")
    page.keyboard.press("ArrowLeft")
    expect(full).to_have_attribute("data-scene", "palace_01")
    page.locator("#pv-close").click()
    expect(count).to_contain_text("01 ·")
    expect(page.locator("#palace-prev")).to_be_disabled()


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    url = os.environ.get("ENGLISH_TEST_URL", f"http://127.0.0.1:{server.server_port}/")
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME_PATH, headless=True)
        desktop = browser.new_page(viewport={"width": 1280, "height": 800})
        desktop.on("pageerror", lambda err: errors.append(str(err)))
        check_catalog_paging(desktop, url)
        open_topic(desktop, url)
        inline = desktop.locator("#palace-board")
        expected = inline.locator(".palace-spot").evaluate_all("""spots => {
          const ids = new Set(spots.map(spot => spot.dataset.a));
          return TOPIC_RECORDS[15].group.words.map(word => word[3]).filter(id => ids.has(id));
        }""")
        inline.locator(".palace-seq-hit").click()
        desktop.wait_for_function("n => window.__heard.length === n", arg=len(expected))
        assert desktop.evaluate("window.__heard") == expected
        check_point_read(desktop, inline)
        desktop.locator("#palace-next").click()
        expect(desktop.locator("#palace-module-count")).to_contain_text("16-2")
        desktop.locator("#palace-prev").click()
        x, y = blank(inline)
        desktop.mouse.move(x, y)
        desktop.keyboard.down("Control")
        desktop.mouse.wheel(0, -80)
        desktop.keyboard.up("Control")
        desktop.wait_for_function("__palaceZoom().scale > 1")
        desktop.mouse.click(x, y)
        expect(desktop.locator("#palace-viewer")).to_be_visible()
        full = desktop.locator("#pv-board-wrap .palace:visible")
        check_point_read(desktop, full)
        desktop.locator("#pv-gallery-next").click()
        expect(full).to_have_attribute("data-scene", "palace_16b")
        desktop.locator("#pv-close").click()
        expect(desktop.locator("#palace-module-count")).to_contain_text("16-2")
        desktop.locator("#palace-back").click()
        desktop.locator("#palace-directory-list button").filter(has_text="47 · 1 张").click()
        expect(desktop.locator("#palace-module-count")).to_contain_text("47-2")
        check_point_read(desktop, inline)
        desktop.close()

        for name, bridge in [("Android", ANDROID), ("WeChat", WECHAT)]:
            context = browser.new_context(**MOBILE, user_agent=(
                "Mozilla/5.0 MicroMessenger miniProgram" if name == "WeChat" else None))
            context.add_init_script(bridge)
            page = context.new_page()
            page.on("pageerror", lambda err: errors.append(f"{name}: {err}"))
            cdp = context.new_cdp_session(page)
            check_catalog_paging(page, url, cdp)
            open_topic(page, url)
            inline = page.locator("#palace-board")
            swipe(inline, cdp, -95, 0)
            expect(page.locator("#palace-module-count")).to_contain_text("16-2")
            swipe(inline, cdp, 95, 0)
            expect(page.locator("#palace-module-count")).to_contain_text("16-1")
            swipe(inline, cdp, 0, -80)
            check_word_sheet(page)
            x, y = blank(inline)
            touch(cdp, [(x - 20, y), (x + 20, y)], [(x - 64, y), (x + 64, y)])
            assert page.evaluate("__palaceZoom().scale") > 2
            expect(page.locator("#palace-viewer")).to_be_hidden()
            x, y = blank(inline)
            page.touchscreen.tap(x, y)
            expect(page.locator("#palace-viewer")).to_be_visible()
            expect(page.locator("#palace-viewer")).to_have_class("palace-viewer pv-gallery pv-rotated")
            full = page.locator("#pv-board-wrap .palace:visible")
            # The fallback frame is rotated 90 degrees. Its left and up map to screen up and right.
            swipe(full, cdp, 0, -100)
            expect(full).to_have_attribute("data-scene", "palace_16b")
            assert not page.locator("#palace-sheet").evaluate("el => el.classList.contains('open')")
            swipe(full, cdp, 90, 0)
            check_word_sheet(page, fullscreen=True)
            swipe(full, cdp, 0, 100)
            expect(full).to_have_attribute("data-scene", "palace_16a")
            x, y = blank(full)
            touch(cdp, [(x, y - 20), (x, y + 20)], [(x, y - 30), (x, y + 30)])
            assert page.evaluate("__palaceZoom().scale") > 1.3
            check_point_read(page, full)
            page.locator("#pv-close").click()
            expect(page.locator("#palace-viewer")).to_be_hidden()
            expect(page.locator("#palace-images")).to_be_visible()
            assert page.evaluate("window.__orientation") == ["landscape", "portrait"]
            context.close()
    assert not errors, errors
    print("PASS cross-topic touch/trackpad/mouse/keyboard paging, shared palace boards, in-place audio, both gesture modes, complete glossary, Android and WeChat orientation")


if __name__ == "__main__":
    main()
