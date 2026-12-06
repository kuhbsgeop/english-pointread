#!/usr/bin/env python3
"""Browser check for the bottom 记忆宫殿 module.

Confirms 49 confirmed pictures swipe in official order, unconfirmed ids are
absent, the picture uses object-fit contain in both orientations, pulling up
the sheet lists that picture's official words, and tapping a word opens the
existing word-card dialogue. The module does not lock the Android landscape
viewer.
"""
import json
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

from chrome_path import CHROME_PATH

ROOT = Path(__file__).resolve().parents[1]
SKIP = {"43-1", "43-2", "45-1", "45-2", "46-2", "47-1"}
raw = (ROOT / "assets" / "palace_gallery.js").read_text(encoding="utf-8")
GALLERY = json.loads(raw[raw.index("[") : raw.rindex("]") + 1])
assert len(GALLERY) == 49, len(GALLERY)
ids = [item["id"] for item in GALLERY]
assert SKIP.isdisjoint(ids)
for item in GALLERY:
    path = ROOT / item["image"]
    assert path.is_file(), path
    assert "review.webp" in path.name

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


def fit_box(page):
    return page.evaluate("""() => {
      const stage = document.getElementById('palace-stage').getBoundingClientRect();
      const hits = document.getElementById('palace-hit-layer').getBoundingClientRect();
      const img = document.getElementById('palace-module-img');
      return {
        fit: getComputedStyle(img).objectFit,
        ratio: hits.width / hits.height,
        fills: hits.width >= stage.width - 2 || hits.height >= stage.height - 2,
        inside: hits.left >= stage.left - 1 && hits.right <= stage.right + 1 &&
                hits.top >= stage.top - 1 && hits.bottom <= stage.bottom + 1,
        stage: [stage.width, stage.height],
        hits: [hits.width, hits.height]
      };
    }""")


def main():
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME_PATH, headless=True)
        for label, size in (("portrait", (390, 844)), ("landscape", (844, 390))):
            ctx = browser.new_context(viewport={"width": size[0], "height": size[1]},
                                      is_mobile=size[0] < 500, has_touch=True)
            ctx.add_init_script(BRIDGE)
            page = ctx.new_page()
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.goto(url, wait_until="domcontentloaded")
            page.evaluate("() => localStorage.removeItem('english-pointread:palace-gallery-index:v1')")
            page.reload(wait_until="domcontentloaded")
            labels = page.locator("nav.tabs .tab-btn").all_text_contents()
            assert labels == ["首页", "自然拼读", "高频词", "记忆宫殿", "高频句型"], labels
            page.locator("#tab-palace").click()
            page.wait_for_function("() => document.getElementById('palace-module-img').complete && document.getElementById('palace-module-img').naturalWidth === 2560")
            seen = page.evaluate("""() => {
              const out = [];
              const next = document.getElementById('palace-next');
              const count = document.getElementById('palace-module-count');
              const read = () => count.textContent.split(' · ')[0];
              out.push(read());
              while (!next.disabled) {
                next.click();
                out.push(read());
                if (out.length > 60) break;
              }
              return out;
            }""")
            assert seen == ids, (label, seen)
            # back to the first picture
            page.evaluate("""() => { document.getElementById('palace-prev').disabled || null;
              const prev = document.getElementById('palace-prev');
              while (!prev.disabled) prev.click(); }""")
            box = fit_box(page)
            assert box["fit"] == "contain", (label, box)
            assert abs(box["ratio"] - 16 / 9) < 0.04, (label, box)
            assert box["fills"] and box["inside"], (label, box)
            # horizontal swipe advances one picture
            stage = page.locator("#palace-stage")
            box_s = stage.bounding_box()
            page.mouse.move(box_s["x"] + box_s["width"] * 0.7, box_s["y"] + box_s["height"] * 0.5)
            page.mouse.down()
            page.mouse.move(box_s["x"] + box_s["width"] * 0.2, box_s["y"] + box_s["height"] * 0.5, steps=8)
            page.mouse.up()
            page.wait_for_timeout(80)
            assert page.locator("#palace-module-count").inner_text().startswith("02"), label
            # pull the sheet up and read the official words for picture 02
            page.locator("#palace-sheet-handle").click()
            page.wait_for_timeout(250)
            assert page.locator("#palace-sheet").evaluate("el => el.classList.contains('open')")
            height = page.locator("#palace-sheet").evaluate("el => el.getBoundingClientRect().height")
            assert height > 120, (label, height)
            listed = page.locator("#palace-sheet-body .t-word").all_text_contents()
            official = page.evaluate("""(ids) => {
              const topic = TOPIC_RECORDS[1];
              const map = {};
              topic.group.words.forEach(w => { map[w[3]] = w[0]; });
              return ids.map(id => map[id]);
            }""", GALLERY[1]["wordIds"])
            assert listed == official, (label, listed, official)
            # American IPA is the topic card's IPA, shown between slashes
            ipa = page.locator("#palace-sheet-body .t-ipa").first.inner_text()
            assert ipa.startswith("/") and ipa.endswith("/"), ipa
            page.locator("#palace-sheet-body .word-thumb").first.click()
            page.wait_for_selector("#pager", state="visible")
            assert page.locator("#pager .card-dlg, #pager .cd-title").count() > 0, label
            assert "小对话" in page.locator("#pager").inner_text()
            page.locator("#pager-close").click()
            page.wait_for_selector("#pager", state="hidden")
            assert page.locator("#view-palace").is_visible()
            assert page.locator("#tab-palace").evaluate("el => el.classList.contains('on')")
            # close the word sheet so a printed card is not covered, then tap it
            page.locator("#palace-sheet-handle").click()
            page.wait_for_timeout(250)
            page.locator(".palace-module-hit").first.click()
            page.wait_for_selector("#pager", state="visible")
            page.locator("#pager-close").click()
            assert page.locator("#palace-viewer").is_hidden()
            bridge = page.evaluate("window.__bridge")
            assert ["viewer", True] not in bridge, bridge
            ctx.close()
            print(f"  {label}: {len(seen)} pictures, contain {box['hits'][0]:.0f}x{box['hits'][1]:.0f} in stage {box['stage'][0]:.0f}x{box['stage'][1]:.0f}")
        browser.close()
    assert not errors, errors
    print("PASS palace module")


if __name__ == "__main__":
    sys.exit(main() or 0)
