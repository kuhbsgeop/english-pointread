#!/usr/bin/env python3
"""Verify palace dialogue interactions, bounded zoom, and fullscreen Space."""
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

from check_palace_dialogue_preview import PreviewHandler
from check_palace_module import blank, touch
from chrome_path import CHROME_PATH

ROOT = Path(__file__).resolve().parents[1]


def install_audio_probe(page):
    page.evaluate("""() => {
      window.__heard = [];
      PALACE_WORD_GAP_MS = 5;
      playOne = (id, done) => { __heard.push([id, pvSceneIndex]); setTimeout(done, 5); };
    }""")


def check_dialogue(page, url):
    page.goto(url + "/palace-dialogue-preview.html", wait_until="domcontentloaded")
    install_audio_probe(page)
    board = page.locator("#palace-board")
    dialog = board.get_by_role("region", name="I 对话", exact=True)
    board.get_by_role("button", name="I 的对话", exact=True).click()
    expect(dialog).to_be_visible()
    ids = page.evaluate("""() => {
      const card = WORD_CARD_BY_ID.w_i;
      return card._dialogLines.slice(0,2).concat(wordScenePartner(card)._dialogLines.slice(0,2))
        .map(line => line[2]);
    }""")
    dialog.locator(".palace-dialogue-en").first.click()
    assert page.evaluate("__heard.map(item => item[0])") == ids[:1]
    dialog.locator(".palace-dialogue-zh").nth(2).click()
    assert page.evaluate("__heard.map(item => item[0])") == [ids[0], ids[2]]
    page.evaluate("__heard.length = 0")
    dialog.click(position={"x": 3, "y": dialog.bounding_box()["height"] / 2})
    page.wait_for_function("n => __heard.length === n", arg=len(ids))
    assert page.evaluate("__heard.map(item => item[0])") == ids
    board.evaluate("""board => {
      const key = board.dataset.dialogueLayoutKey;
      palaceDialogueLayout.boards[key] = {w_i:{x:.42,y:.36}};
      board._positionDialogue();
      __heard.length = 0;
    }""")

    original_font = float(dialog.evaluate("el => parseFloat(getComputedStyle(el).fontSize)"))
    for corner, dx, dy in (("nw", -28, -20), ("ne", 28, -20), ("sw", -28, 20), ("se", 28, 20)):
        before = dialog.bounding_box()
        grip = dialog.locator(f'[data-corner="{corner}"]').bounding_box()
        x, y = grip["x"] + grip["width"] / 2, grip["y"] + grip["height"] / 2
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x + dx, y + dy, steps=5)
        page.mouse.up()
        after = dialog.bounding_box()
        assert after["width"] > before["width"] + 20 and after["height"] > before["height"] + 13, (corner, before, after)
        assert abs(after["x"] - before["x"] - (dx if dx < 0 else 0)) <= 2, corner
        assert abs(after["y"] - before["y"] - (dy if dy < 0 else 0)) <= 2, corner
    assert float(dialog.evaluate("el => parseFloat(getComputedStyle(el).fontSize)")) > original_font
    assert page.evaluate("__heard") == []
    resized = dialog.bounding_box()
    page.reload(wait_until="domcontentloaded")
    board.get_by_role("button", name="I 的对话", exact=True).click()
    restored = dialog.bounding_box()
    assert abs(restored["width"] - resized["width"]) <= 2
    assert abs(restored["height"] - resized["height"]) <= 2

    board.get_by_role("button", name="全部展开").click()
    tray = board.locator(".palace-dialogue-tray")
    docked = tray.locator(".palace-dialogue:visible").first
    panel_id = docked.get_attribute("id")
    panel = board.locator(f'[id="{panel_id}"]')
    grip = panel.locator('[data-corner="se"]')
    grip.scroll_into_view_if_needed()
    before = panel.bounding_box()
    corner = grip.bounding_box()
    x, y = corner["x"] + corner["width"] / 2, corner["y"] + corner["height"] / 2
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + 44, y + 25, steps=6)
    page.mouse.up()
    expect(panel).to_have_attribute("data-placement", "manual")
    after = panel.bounding_box()
    assert after["width"] > before["width"] + 30 and after["height"] > before["height"] + 15


def check_zoom_and_space(page, url):
    page.goto(url, wait_until="domcontentloaded")
    install_audio_probe(page)
    page.locator("#tab-palace").click()
    page.locator("#palace-directory-list button").filter(has_text="16 - ").click()
    board = page.locator("#palace-board")

    for prefix, host in (("palace", board), ("pv", page.locator("#pv-board-wrap .palace:visible"))):
        if prefix == "pv":
            page.mouse.click(*blank(board))
        plus = page.locator(f"#{prefix}-zoom-in")
        minus = page.locator(f"#{prefix}-zoom-out")
        expect(minus).to_be_disabled()
        plus.click()
        assert page.evaluate("__palaceZoom().scale") == 1.2
        plus.click()
        expect(plus).to_be_disabled()
        assert page.evaluate("__palaceZoom().scale") == 1.4
        x, y = blank(host)
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x + 85, y + 65, steps=5)
        page.mouse.up()
        state = page.evaluate("__palaceZoom()")
        assert state["panX"] > 0 or state["panY"] > 0, (prefix, state)
        assert page.evaluate("__heard") == []
        minus.click()
        assert page.evaluate("__palaceZoom().scale") == 1.2
        minus.click()
        expect(minus).to_be_disabled()
        assert page.evaluate("__palaceZoom()") == {"scale": 1, "panX": 0, "panY": 0}

    page.locator("#pv-gallery-next").click()
    expect(page.locator("#pv-board-wrap .palace:visible")).to_have_attribute("data-scene", "palace_16b")
    expected = page.evaluate("""() => {
      const topic = TOPIC_RECORDS[15];
      const words = topic.group.words.map(word => word[3]);
      notePalaceWord(topic, words[22], 1);
      return words;
    }""")
    page.locator("#pv-zoom-in").focus()
    page.keyboard.press("Space")
    page.wait_for_function("n => __heard.length === n && !palaceState(TOPIC_RECORDS[15]).resume", arg=len(expected))
    heard = page.evaluate("__heard")
    assert [audio_id for audio_id, _ in heard] == expected
    assert {scene for _, scene in heard} == {0, 1} and heard[0][1] == 0
    assert page.evaluate("__palaceZoom().scale") == 1
    expect(page.locator("#pager")).to_be_hidden()
    page.locator("#pv-close").click()
    expect(board).to_have_attribute("data-scene", "palace_16b")

    page.locator("#tab-words").click()
    page.locator("#topic-directory-list .topic-link").nth(58).click()
    page.evaluate("""() => {
      __heard.length = 0;
      openPalaceViewer(1);
      const topic = TOPIC_RECORDS[58];
      notePalaceWord(topic, topic.group.words[15][3], 1);
    }""")
    other_topic = page.evaluate("TOPIC_RECORDS[58].group.words.map(word => word[3])")
    page.keyboard.press("Space")
    page.wait_for_function("n => __heard.length === n", arg=len(other_topic))
    assert page.evaluate("__heard.map(item => item[0])") == other_topic
    assert page.evaluate("__heard[0][1]") == 0
    expect(page.locator("#pager")).to_be_hidden()


def check_rotated_resize(browser, url):
    context = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    page = context.new_page()
    page.goto(url + "/palace-dialogue-preview.html", wait_until="domcontentloaded")
    page.touchscreen.tap(*blank(page.locator("#palace-board")))
    expect(page.locator("#palace-viewer")).to_have_class("palace-viewer pv-gallery pv-rotated")
    board = page.locator("#pv-board-wrap .palace:visible")
    board.get_by_role("button", name="I 的对话", exact=True).tap()
    dialog = board.get_by_role("region", name="I 对话", exact=True)
    board.evaluate("""b => {
      palaceDialogueLayout.boards[b.dataset.dialogueLayoutKey] = {w_i:{x:.5,y:.5}};
      b._positionDialogue();
    }""")
    before = dialog.bounding_box()
    grip = dialog.locator('[data-corner="se"]').bounding_box()
    x, y = grip["x"] + grip["width"] / 2, grip["y"] + grip["height"] / 2
    touch(context.new_cdp_session(page), [(x, y)], [(x - 24, y + 35)])
    after = dialog.bounding_box()
    assert after["height"] > before["height"] + 25 and after["width"] > before["width"] + 15
    context.close()


def main():
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(PreviewHandler, directory=ROOT)) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}"
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=CHROME_PATH, headless=True)
            page = browser.new_page(viewport={"width": 1366, "height": 900})
            check_dialogue(page, url)
            check_zoom_and_space(page, url)
            check_rotated_resize(browser, url)
            browser.close()
        server.shutdown()
    print("PASS dialogue line and blank playback, four-corner resize, zoom/pan and current-topic-only Space")


if __name__ == "__main__":
    main()
