#!/usr/bin/env python3
"""Check the isolated Episode 01 dialogue preview, including local playback."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from check_palace_module import blank, touch
from chrome_path import CHROME_PATH

ROOT = Path(__file__).resolve().parents[1]


class PreviewHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if urlsplit(self.path).path == "/palace-dialogue-preview.html":
            self.path = "/index.html"
        super().do_GET()

    def log_message(self, *args):
        pass


def check_frame(page, board, full=False, cdp=None):
    visible = board.locator(".palace-dialogue:visible")
    triggers = board.locator(".palace-dialogue-trigger")
    expect(triggers).to_have_count(14)
    expect(visible).to_have_count(0)
    for word in ("I", "we", "this"):
        trigger = board.get_by_role("button", name=f"{word} 的对话", exact=True)
        trigger.click()
        panel = board.get_by_role("region", name=f"{word} 对话", exact=True)
        expect(panel).to_be_visible()
        expect(panel.locator(".palace-dialogue-row")).to_have_count(4)
        assert panel.evaluate("""panel => {
          const board = panel.closest('.palace');
          const trigger = board.querySelector('[aria-controls="' + panel.id + '"]');
          const dx = Math.max(0, panel.offsetLeft - trigger.offsetLeft,
                              trigger.offsetLeft - panel.offsetLeft - panel.offsetWidth);
          const dy = Math.max(0, panel.offsetTop - trigger.offsetTop,
                              trigger.offsetTop - panel.offsetTop - panel.offsetHeight);
          return Math.hypot(dx, dy) < 63 && panel.parentElement === board &&
            +getComputedStyle(panel.querySelector('.palace-dialogue-zh')).opacity < .7 &&
            getComputedStyle(panel).backdropFilter.includes('blur');
        }"""), word
        if word == "we":
            page.evaluate("""() => {
              window.__heard = [];
              playOne = (id, done) => { window.__heard.push(id); setTimeout(done, 10); };
            }""")
            panel.get_by_role("button", name="播放对话").click()
            page.wait_for_function("window.__heard.length === 4")
            assert page.evaluate("""() => {
                const card = WORD_CARD_BY_ID.w_we;
                return JSON.stringify(window.__heard) === JSON.stringify(
                  card._dialogLines.concat(wordScenePartner(card)._dialogLines).map(line => line[2]));
            }""")
            expect(page.locator("#pager")).to_be_hidden()
            if full:
                expect(page.locator("#palace-viewer")).to_be_visible()
        panel.get_by_role("button", name="收起对话").click()
        expect(panel).to_be_hidden()

    board.get_by_role("button", name="全部展开").click()
    expect(visible).to_have_count(14)
    tray = board.locator(".palace-dialogue-tray")
    assert tray.evaluate("el => el.scrollHeight > el.clientHeight")
    if cdp:
        box = tray.bounding_box()
        x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        touch(cdp, [(x, y)], [(x + 65, y)] if full else [(x, y - 60)])
        tray.evaluate("el => new Promise(requestAnimationFrame)")
        assert tray.evaluate("el => el.scrollTop > 0")
    tray.get_by_role("region", name="I 对话", exact=True).get_by_role("button", name="收起对话").click()
    expect(visible).to_have_count(13)
    expect(board.get_by_role("button", name="I 的对话", exact=True)).to_have_attribute("aria-expanded", "false")
    tray.get_by_role("button", name="展开 I 对话", exact=True).click()
    expect(visible).to_have_count(14)
    board.get_by_role("button", name="全部收起").click()
    expect(visible).to_have_count(0)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(PreviewHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    url = os.environ.get("PALACE_DIALOGUE_PREVIEW_URL",
                         f"http://127.0.0.1:{server.server_port}/palace-dialogue-preview.html")
    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=CHROME_PATH, headless=True)
        desktop = browser.new_page(viewport={"width": 1366, "height": 768})
        desktop.on("pageerror", lambda err: errors.append(str(err)))
        desktop.goto(url, wait_until="domcontentloaded")
        inline = desktop.locator("#palace-board")
        check_frame(desktop, inline)
        shots = os.environ.get("PALACE_DIALOGUE_PREVIEW_SHOT")
        if shots:
            inline.get_by_role("button", name="we 的对话", exact=True).click()
            desktop.screenshot(path=shots)
        desktop.locator("#palace-next").click()
        expect(inline.locator(".palace-dialogue-trigger")).to_have_count(0)
        desktop.goto(url.rsplit("/", 1)[0] + "/", wait_until="domcontentloaded")
        desktop.locator("#tab-palace").click()
        desktop.locator("#palace-directory-list button").first.click()
        expect(inline.locator(".palace-dialogue-trigger")).to_have_count(0)
        desktop.close()

        context = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        phone = context.new_page()
        cdp = context.new_cdp_session(phone)
        phone.on("pageerror", lambda err: errors.append(str(err)))
        phone.add_init_script("window.EPAndroid={setPalaceViewer(){},setKeepScreenOn(){}};")
        phone.goto(url, wait_until="domcontentloaded")
        inline = phone.locator("#palace-board")
        check_frame(phone, inline, cdp=cdp)
        x, y = blank(inline)
        phone.touchscreen.tap(x, y)
        expect(phone.locator("#palace-viewer")).to_be_visible()
        check_frame(phone, phone.locator("#pv-board-wrap .palace:visible"), full=True, cdp=cdp)
        phone.locator("#pv-close").click()
        expect(inline.locator(".palace-dialogue:visible")).to_have_count(0)
    assert not errors, errors
    print("PASS isolated Episode 01, compact frosted overlay, both placements, mobile/fullscreen, four recorded clips without navigation")


if __name__ == "__main__":
    main()
