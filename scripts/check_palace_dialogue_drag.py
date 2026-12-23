#!/usr/bin/env python3
"""Regression coverage for device-local dialogue-card drag/lock behavior."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
from chrome_path import CHROME_PATH

ROOT = Path(__file__).resolve().parents[1]
LAYOUT_KEY = "english_palace_dialogue_layout_v1"


class PreviewHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if urlsplit(self.path).path == "/palace-dialogue-preview.html":
            self.path = "/index.html"
        super().do_GET()

    def log_message(self, *args):
        pass


def first_direct_panel(board):
    return board.evaluate("""b => {
      const panel = b.querySelector(':scope > .palace-dialogue:not([hidden])');
      return panel ? panel.id : null;
    }""")


def mouse_drag(page, panel, dx, dy):
    box = panel.bounding_box()
    x, y = box["x"] + box["width"] * .5, box["y"] + box["height"] * .55
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + dx, y + dy, steps=8)
    page.mouse.up()
    page.wait_for_timeout(80)


def touch_drag(cdp, box, dx, dy):
    x, y = box["x"] + box["width"] * .5, box["y"] + box["height"] * .55
    cdp.send("Input.dispatchTouchEvent", {
        "type": "touchStart", "touchPoints": [{"x": x, "y": y, "id": 1}]
    })
    cdp.send("Input.dispatchTouchEvent", {
        "type": "touchMove", "touchPoints": [{"x": x + dx, "y": y + dy, "id": 1}]
    })
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(PreviewHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/palace-dialogue-preview.html"
    errors = []
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=CHROME_PATH, headless=True)

            # Desktop mouse: locked by default, unlock permits movement, and the
            # normalized position + lock state survive reload and relayout.
            page = browser.new_page(viewport={"width": 1366, "height": 768})
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.goto(url, wait_until="domcontentloaded")
            page.evaluate("(key) => localStorage.removeItem(key)", LAYOUT_KEY)
            page.reload(wait_until="domcontentloaded")
            board = page.locator("#palace-board")
            board.get_by_role("button", name="全部展开").click()
            panel_id = first_direct_panel(board)
            assert panel_id, "at least one expanded dialogue should be on the picture"
            panel = page.locator("#" + panel_id)
            lock = board.locator(".palace-dialogue-lock")
            assert lock.get_attribute("aria-label") == "解锁对话卡片位置"
            before = panel.bounding_box()
            mouse_drag(page, panel, 34, 22)
            still_locked = panel.bounding_box()
            assert abs(still_locked["x"] - before["x"]) < 2 and abs(still_locked["y"] - before["y"]) < 2, (
                "locked dialogue moved", before, still_locked
            )

            lock.click()
            assert lock.get_attribute("aria-label") == "锁定对话卡片位置"
            assert lock.get_attribute("aria-pressed") == "true"
            mouse_drag(page, panel, 34, -22)
            moved = panel.bounding_box()
            assert abs(moved["x"] - before["x"]) > 15 and abs(moved["y"] - before["y"]) > 8, (
                "unlocked dialogue did not move", before, moved
            )
            saved = page.evaluate("(key) => JSON.parse(localStorage.getItem(key))", LAYOUT_KEY)
            board_key = board.get_attribute("data-dialogue-layout-key")
            assert saved["locked"] is False and saved["boards"].get(board_key), saved

            lock.click()
            assert lock.get_attribute("aria-label") == "解锁对话卡片位置"
            page.reload(wait_until="domcontentloaded")
            board = page.locator("#palace-board")
            board.get_by_role("button", name="全部展开").click()
            restored = page.locator("#" + panel_id)
            restored_box = restored.bounding_box()
            assert abs(restored_box["x"] - moved["x"]) < 2 and abs(restored_box["y"] - moved["y"]) < 2, (
                "manual position did not survive reload", moved, restored_box
            )
            lock = board.locator(".palace-dialogue-lock")
            assert lock.get_attribute("aria-label") == "解锁对话卡片位置"
            saved_position = page.evaluate("""args => {
              const state = JSON.parse(localStorage.getItem(args.key));
              return Object.values(state.boards[args.boardKey])[0];
            }""", {"key": LAYOUT_KEY, "boardKey": board_key})
            page.set_viewport_size({"width": 1440, "height": 900})
            page.wait_for_timeout(250)
            resized_position = page.evaluate("""id => {
              const panel = document.getElementById(id), board = panel.closest('.palace');
              const r = panel.getBoundingClientRect(), b = board.getBoundingClientRect();
              const maxX = Math.max(0, b.width - r.width - 8), maxY = Math.max(0, b.height - r.height - 8);
              return {x: maxX ? (r.left - b.left - 4) / maxX : 0,
                      y: maxY ? (r.top - b.top - 4) / maxY : 0};
            }""", panel_id)
            assert abs(resized_position["x"] - saved_position["x"]) < .04 and abs(resized_position["y"] - saved_position["y"]) < .04, (
                "manual position did not scale with viewport", saved_position, resized_position
            )
            resized_box = restored.bounding_box()
            mouse_drag(page, restored, -28, 18)
            locked_again = restored.bounding_box()
            assert abs(locked_again["x"] - resized_box["x"]) < 2 and abs(locked_again["y"] - resized_box["y"]) < 2, (
                "locked position moved after reload", resized_box, locked_again
            )
            page.close()

            # Touch pointer path used by Android/iOS/WeChat WebViews.
            context = browser.new_context(
                viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True
            )
            phone = context.new_page()
            phone.on("pageerror", lambda err: errors.append(str(err)))
            phone.goto(url, wait_until="domcontentloaded")
            phone.evaluate("(key) => localStorage.removeItem(key)", LAYOUT_KEY)
            phone.reload(wait_until="domcontentloaded")
            board = phone.locator("#palace-board")
            board.locator(".palace-dialogue-trigger").first.click()
            panel_id = first_direct_panel(board)
            assert panel_id, "touch test dialogue should be visible on the picture"
            panel = phone.locator("#" + panel_id)
            board.locator(".palace-dialogue-lock").click()
            phone.wait_for_timeout(80)
            before_touch = panel.bounding_box()
            cdp = context.new_cdp_session(phone)
            touch_drag(cdp, before_touch, 28, -20)
            phone.wait_for_timeout(100)
            after_touch = panel.bounding_box()
            assert abs(after_touch["x"] - before_touch["x"]) > 10 and abs(after_touch["y"] - before_touch["y"]) > 5, (
                "touch drag did not move dialogue", before_touch, after_touch
            )
            assert phone.evaluate("(key) => !!JSON.parse(localStorage.getItem(key)).boards", LAYOUT_KEY)
            assert not errors, errors
            context.close()
            browser.close()
        print("PASS dialogue-card lock, desktop drag, touch drag, per-scene device-local position persistence, reload and resize-safe coordinates")
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
