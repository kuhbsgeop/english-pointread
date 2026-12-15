#!/usr/bin/env python3
"""Check the palace dialogue catalogue, controls, and in-place playback."""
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
    bulk = board.locator(".palace-dialogue-bulk")
    assert bulk.evaluate("""el => el.offsetLeft >= 0 && el.offsetLeft + el.offsetWidth <= el.parentNode.clientWidth &&
      el.offsetTop <= 64 &&
      el.querySelectorAll('button').length === 3""")
    expect(bulk.get_by_role("button", name="全部收起")).to_be_disabled()
    expect(bulk.locator(".palace-dialogue-lock")).to_have_attribute("aria-label", "解锁对话卡片位置")
    before = board.bounding_box()
    for word in ("I", "we", "this"):
        trigger = board.get_by_role("button", name=f"{word} 的对话", exact=True)
        trigger.click()
        panel = board.get_by_role("region", name=f"{word} 对话", exact=True)
        expect(panel).to_be_visible()
        expect(panel.locator(".palace-dialogue-row")).to_have_count(4)
        assert panel.locator(".palace-dialogue-focus").evaluate_all(
            "(parts, word) => parts.length > 0 && parts.every(el => el.textContent.toLowerCase() === word)",
            word.lower()), word
        if word == "we":
            assert panel.locator(".palace-dialogue-en").first.inner_text() == "Where do we go today?"
            expect(panel.locator(".palace-dialogue-en").first.locator(".palace-dialogue-focus")).to_have_text("we")
        assert panel.evaluate("""panel => {
          const board = panel.closest('.palace');
          // Measure the gap to the enlarged word card, not to its far corner.
          const trigger = board.querySelector('[aria-controls="' + panel.id + '"]');
          const index = [...board.querySelectorAll('.palace-dialogue-trigger')].indexOf(trigger);
          const card = board.querySelectorAll('.palace-card')[index].getBoundingClientRect();
          const r = panel.getBoundingClientRect();
          const dx = Math.max(0, r.left - card.right, card.left - r.right);
          const dy = Math.max(0, r.top - card.bottom, card.top - r.bottom);
          return Math.hypot(dx, dy) < 12 && panel.parentElement === board &&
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
    assert board.bounding_box() == before
    if not cdp:
        positions = visible.evaluate_all("panels => panels.map(panel => panel.dataset.placement)")
        assert "above" in positions and "below" in positions, positions
    tray = board.locator(".palace-dialogue-tray")
    assert tray.evaluate("""el => el.offsetWidth <= 342 &&
      el.offsetHeight <= el.closest('.palace').offsetHeight * .47 &&
      el.scrollHeight > el.clientHeight""")
    if cdp:
        box = tray.bounding_box()
        x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        touch(cdp, [(x, y)], [(x + 65, y)] if full else [(x, y - 60)])
        tray.evaluate("el => new Promise(requestAnimationFrame)")
        assert tray.evaluate("el => el.scrollTop > 0")
    overflow = tray.get_by_role("region").first
    word = overflow.get_attribute("aria-label").removesuffix(" 对话")
    overflow.get_by_role("button", name="收起对话").click()
    expect(visible).to_have_count(13)
    expect(board.get_by_role("button", name=f"{word} 的对话", exact=True)).to_have_attribute("aria-expanded", "false")
    tray.get_by_role("button", name=f"展开 {word} 对话", exact=True).click()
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
        inline.get_by_role("button", name="全部展开").click()
        desktop.locator("#tab-flashcards").click()
        desktop.locator("#tab-palace").click()
        expect(inline.locator(".palace-dialogue:visible")).to_have_count(0)
        desktop.locator("#palace-next").click()
        expect(inline.locator(".palace-dialogue-trigger")).not_to_have_count(0)
        expect(inline.locator(".palace-dialogue:visible")).to_have_count(0)
        desktop.set_viewport_size({"width": 2545, "height": 1480})
        expect(inline).to_have_attribute("data-scene", "palace_02")
        inline.get_by_role("button", name="全部展开").click()
        expect(inline.locator(".palace-dialogue:visible")).to_have_count(20)
        expect(inline.locator(".palace-dialogue-tray")).to_be_hidden()
        assert inline.evaluate("""board => {
          const bounds = board.getBoundingClientRect();
          const cards = [...board.querySelectorAll('.palace-card')].map(el => el.getBoundingClientRect());
          const panels = [...board.querySelectorAll('.palace-dialogue:not([hidden])')];
          const rects = panels.map(el => el.getBoundingClientRect());
          const overlaps = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > 2 &&
            Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 2;
          return rects.every((r, i) => r.left >= bounds.left && r.right <= bounds.right &&
            r.top >= bounds.top && r.bottom <= bounds.bottom &&
            !cards.some(c => overlaps(c, r)) && !rects.slice(i + 1).some(c => overlaps(c, r)));
        }""")
        for word in ("see", "say"):
            panel = inline.get_by_role("region", name=f"{word} 对话", exact=True)
            trigger = inline.get_by_role("button", name=f"{word} 的对话", exact=True)
            region, anchor = panel.bounding_box(), trigger.bounding_box()
            distance = max(0, region["x"] - anchor["x"] - anchor["width"],
                           anchor["x"] - region["x"] - region["width"])
            distance += max(0, region["y"] - anchor["y"] - anchor["height"],
                            anchor["y"] - region["y"] - region["height"])
            assert distance <= 155, (word, distance)
        layout_shot = os.environ.get("PALACE_DIALOGUE_LAYOUT_SHOT")
        if layout_shot:
            inline.locator(".palace-bg").evaluate("image => image.decode()")
            inline.screenshot(path=layout_shot)
        desktop.locator("#palace-next").click()
        desktop.set_viewport_size({"width":1440,"height":920})
        inline.get_by_role("button", name="全部展开").click()
        expect(inline).to_have_attribute("data-scene", "palace_03")
        expect(inline.locator(".palace-dialogue:visible")).to_have_count(12)
        for word in ("car", "job", "money"):
            expect(inline.get_by_role("region", name=f"{word} 对话", exact=True)).to_be_visible()
        desktop.goto(url.rsplit("/", 1)[0] + "/", wait_until="domcontentloaded")
        desktop.locator("#tab-palace").click()
        directory = desktop.locator("#palace-directory-list button")
        for number, count in [(58, 30), (59, 22), (62, 25)] + [(i, 18) for i in range(69, 75)]:
            topic = directory.filter(has_text=f"{number} - ")
            expect(topic.locator("small")).to_have_text(f"{count} 词 · 1 张")
            topic.click()
            expect(desktop.locator("#palace-module-count")).to_have_text(f"{number} · 1 / 1")
            bg = inline.locator(".palace-bg")
            expect(bg).to_have_attribute("data-review", f"assets/scenes/palace_{number}_review.webp")
            bg.evaluate("image => image.decode()")
            for width in (320, 390, 768, 1440):
                desktop.set_viewport_size({"width": width, "height": 920})
                desktop.wait_for_function("() => document.querySelector('#palace-board').clientWidth <= innerWidth")
                inline.evaluate("() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
                assert inline.evaluate("""(board, number) => {
                  const ids = TOPIC_RECORDS[number - 1].group.words.map(word => word[3]);
                  const spots = Array.from(board.querySelectorAll('.palace-spot'));
                  return spots.length === ids.length && spots.every((spot, i) => {
                    const r = spot.querySelector('.palace-dot').getBoundingClientRect();
                    const hit = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
                    return spot.dataset.a === ids[i] && spot.querySelector('.palace-card') && spot.contains(hit);
                  });
                }""", number), (number, width)
            if desktop.locator("#palace-next").is_enabled():
                desktop.locator("#palace-next").click()
                expect(desktop.locator("#palace-module-count")).to_contain_text(str(number + 1))
            else:
                assert number == directory.count()
            desktop.locator("#palace-back").click()
        desktop.locator("#palace-directory-list button").first.click()
        expect(inline.locator(".palace-dialogue-trigger")).to_have_count(14)
        coverage = desktop.evaluate("""() => {
          const catalogue = Array.from(palaceCatalog.values());
          const counts = catalogue.flatMap(entry => entry.scenes.map(scene => ({
            id: scene.id, spots: scene.hotspots.length
          })));
          let buttons = 0;
          for (const scene of counts) {
            const board = document.getElementById('palace-board');
            if (board.dataset.scene !== scene.id ||
                board.querySelectorAll('.palace-dialogue-trigger').length !== scene.spots ||
                board.querySelector('.palace-dialogue .palace-dialogue-row')) {
              throw new Error('Gallery mismatch: ' + scene.id);
            }
            buttons += scene.spots;
            document.getElementById('palace-next').click();
          }
          if (!document.getElementById('palace-next').disabled) throw new Error('Unexpected final image');
          return {images: counts.length, buttons};
        }""")
        assert coverage == {"images": 92, "buttons": 1675}, coverage
        desktop.locator("#tab-words").click()
        assert desktop.evaluate("""() => {
          const ids = new Set();
          for (const entry of palaceCatalog.values()) {
            openTopicCollection(entry.topic);
            const boards = document.querySelectorAll('#topic-palace-scenes .palace');
            if (boards.length !== entry.scenes.length) return false;
            for (let i = 0; i < boards.length; i++) {
              const triggers = boards[i].querySelectorAll('.palace-dialogue-trigger');
              if (triggers.length !== entry.scenes[i].hotspots.length) return false;
              for (const trigger of triggers) {
                const id = trigger.getAttribute('aria-controls');
                if (ids.has(id) || !boards[i].querySelector('#' + CSS.escape(id))) return false;
                ids.add(id);
              }
            }
            ids.clear();
          }
          return true;
        }""")
        last = desktop.locator("#topic-palace-scenes .palace")
        last.locator(".palace-dialogue-trigger").first.click()
        panel = last.locator(".palace-dialogue:visible")
        expect(panel.locator(".palace-dialogue-row")).to_have_count(4)
        expect(desktop.locator("#palace-viewer")).to_be_hidden()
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
    print("PASS 92 scenes / 1675 hotspots, both entries, lazy frosted panels, batch/touch scroll, four recorded clips without navigation")


if __name__ == "__main__":
    main()
