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
    directory.filter(has_text="16 - ").click()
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


def check_history_and_catalog(page, url):
    page.goto(url, wait_until="domcontentloaded")
    page.locator("#tab-palace").click()
    assert page.locator("#palace-directory-list button").evaluate_all("""buttons => {
      const topics = TOPIC_RECORDS.filter(topic => palaceDataFor(topic));
      return buttons.length === 68 && buttons.length === topics.length &&
        buttons.every((button, index) => {
          const record = topics[index], entry = palaceDataFor(record);
          return button.firstElementChild.textContent ===
            String(entry.topicNo).padStart(2, '0') + ' - ' + record._shortTitle.replace(/^[0-9]+ +/, '') &&
            button.lastElementChild.textContent === record.group.words.length + ' 词 · ' + entry.scenes.length + ' 张';
        }) &&
        TOPIC_RECORDS.every((topic, index) => Boolean(palaceDataFor(topic)) === (index < 68)) &&
        [42, 43, 45, 46, 47, 54, 57, 59].every(no =>
          palaceDataFor(TOPIC_RECORDS[no - 1]).scenes.length === 2
        );
    }""")
    extra = page.evaluate("""() => {
      const topic = TOPIC_RECORDS[34];
      const extraImage = PALACE_GALLERY.find(scene => scene.topicNo === 35);
      return { image: extraImage.image, name: topic.group.name };
    }""")
    page.locator("#tab-words").click()
    page.locator("#topic-directory-list button").nth(34).click()
    expect(page.locator("#topic-palace")).to_be_visible()
    expect(page.locator("#topic-palace .palace-bg").first).to_have_attribute("data-review", extra["image"])
    page.locator("#tab-palace").click()
    page.locator("#palace-directory-list button").filter(has_text="16 - ").click()
    page.locator("#palace-next").click()
    page.evaluate("playOne = (id, done) => setTimeout(done, 5)")
    picture = page.locator("#palace-board")
    word = picture.locator(".palace-spot").first.get_attribute("data-a")
    picture.locator(".palace-card").first.click()
    page.reload(wait_until="domcontentloaded")
    page.locator("#tab-palace").click()
    page.locator("#palace-history-toggle").click()
    record = page.locator("#palace-history-items button").first
    expect(record).to_contain_text("图 16-2 · 已读 1/")
    record.click()
    expect(page.locator("#palace-module-count")).to_contain_text("16-2")
    page.locator("#palace-sheet-handle").click()
    expect(page.locator(f'#palace-sheet-body [data-word-id="{word}"]')).to_have_class(
        "thumb word-thumb tap word-visited")
    page.locator("#palace-back").click()
    page.locator("#palace-history-toggle").click()
    page.once("dialog", lambda dialog: dialog.dismiss())
    page.locator("#clear-palace-history").click()
    expect(record).to_contain_text("图 16-2")
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator("#clear-palace-history").click()
    expect(page.locator("#palace-history-items")).to_contain_text("还没有学习记录")
    assert page.evaluate("(word) => !!visitedWords[word]", word)
    page.reload(wait_until="domcontentloaded")
    page.locator("#tab-palace").click()
    page.locator("#palace-history-toggle").click()
    expect(page.locator("#palace-history-items")).to_contain_text("还没有学习记录")


def check_fullscreen_fit(page):
    expect(page.locator("#pv-stage #palace-sheet")).to_be_hidden()
    expect(page.locator("#pv-gallery-close")).to_have_count(0)
    expect(page.locator("#pv-close")).to_be_visible()
    assert page.evaluate("""() => {
      const wrap = document.getElementById('pv-board-wrap');
      const stage = document.getElementById('pv-stage');
      const board = wrap.querySelector('.palace:not([hidden])');
      const bounds = wrap.getBoundingClientRect();
      const image = board.getBoundingClientRect();
      const close = document.getElementById('pv-close').getBoundingClientRect();
      return wrap.clientHeight === stage.clientHeight && wrap.clientWidth === stage.clientWidth &&
        image.left >= bounds.left - 1 && image.right <= bounds.right + 1 &&
        image.top >= bounds.top - 1 && image.bottom <= bounds.bottom + 1 &&
        close.left >= 0 && close.top >= 0 && close.right <= innerWidth && close.bottom <= innerHeight;
    }""")


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    url = os.environ.get("ENGLISH_TEST_URL", f"http://127.0.0.1:{server.server_port}/")
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME_PATH, headless=True)
        desktop = browser.new_page(viewport={"width": 1280, "height": 800})
        desktop.on("pageerror", lambda err: errors.append(str(err)))
        check_history_and_catalog(desktop, url)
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
        check_fullscreen_fit(desktop)
        check_point_read(desktop, full)
        desktop.locator("#pv-gallery-next").click()
        expect(full).to_have_attribute("data-scene", "palace_16b")
        desktop.locator("#pv-close").click()
        expect(desktop.locator("#palace-module-count")).to_contain_text("16-2")
        desktop.locator("#palace-back").click()
        desktop.locator("#palace-directory-list button").filter(has_text="62 - ").click()
        expect(desktop.locator("#palace-module-count")).to_contain_text("62 · 1 / 1")
        check_point_read(desktop, inline)
        desktop.locator("#palace-next").click()
        expect(desktop.locator("#palace-module-count")).to_contain_text("63 · 1 / 1")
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
            assert page.evaluate("__palaceZoom().scale") == 1.4
            expect(page.locator("#palace-viewer")).to_be_hidden()
            x, y = blank(inline)
            page.touchscreen.tap(x, y)
            expect(page.locator("#palace-viewer")).to_be_visible()
            expect(page.locator("#palace-viewer")).to_have_class("palace-viewer pv-gallery pv-rotated")
            full = page.locator("#pv-board-wrap .palace:visible")
            check_fullscreen_fit(page)
            # The fallback frame is rotated 90 degrees. Its left and up map to screen up and right.
            swipe(full, cdp, 0, -100)
            expect(full).to_have_attribute("data-scene", "palace_16b")
            assert not page.locator("#palace-sheet").evaluate("el => el.classList.contains('open')")
            swipe(full, cdp, 90, 0)
            check_word_sheet(page, fullscreen=True)
            check_fullscreen_fit(page)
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
    print("PASS shared catalog and learning history, full-fit hidden sheet, touch/trackpad/mouse/keyboard paging, audio and mobile orientation")


if __name__ == "__main__":
    main()
