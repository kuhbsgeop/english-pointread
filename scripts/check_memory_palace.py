#!/usr/bin/env python3
"""Browser regression: memory-palace tap-to-read under the topic word directory.

Checks every topic in window.PALACE_SCENES: at most two images, one spot per
hotspot positioned by percentage, every hotspot id is a word of that topic with
an audio file, tapping a card / red dot calls playClip(id), clockwise chain and
hide-cards toggle work, topics without data show nothing. Optional argv[1]:
directory for 390px / 1280px screenshots."""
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
for name, topic in DATA.items():
    assert 1 <= len(topic["scenes"]) <= 2, name
    for scene in topic["scenes"]:
        for image_key in ("bgImage", "reviewImage"):
            assert (ROOT / scene[image_key]).is_file(), scene[image_key]
        for h in scene["hotspots"]:
            assert 0 <= h["x"] <= 100 and 0 <= h["y"] <= 100, (scene["id"], h)
            box = h["card"]
            assert box["w"] > 0 and box["h"] > 0 and 0 <= box["x"] and box["x"] + box["w"] <= 100
            assert h["object"]["w"] > 0 and h["object"]["h"] > 0
            assert (ROOT / "assets/audio" / (h["id"] + ".mp3")).is_file(), h["id"]

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/"

def open_topic(page, name):
    page.evaluate("""(name) => {
        const t = TOPIC_RECORDS.find(t => t.group.name === name);
        openTopicCollection(t);
    }""", name)

try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME_PATH, headless=True)
        for width, height in ((390, 844), (1280, 900)):
            page = browser.new_page(viewport={"width": width, "height": height},
                                    device_scale_factor=2 if width < 600 else 1)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.goto(url, wait_until="domcontentloaded")
            page.locator("#tab-words").click()
            page.evaluate("""() => {
                window.__clips = [];
                window.__origClip = playClip;
                playClip = function (id, el) { window.__clips.push(id); return window.__origClip(id, el); };
                window.__origChain = playChain;
                playChain = function (ids, els, gap, opts) {
                    window.__chain = {ids: ids.slice(), n: els.length, gap: gap, loop: !!(opts && opts.loop)};
                    return window.__origChain(ids, els, gap, opts);
                };
            }""")
            for name, topic in DATA.items():
                open_topic(page, name)
                assert page.locator("#topic-palace").is_visible(), name
                spots = [h for s in topic["scenes"] for h in s["hotspots"]]
                assert page.locator("#topic-palace .palace-figure").count() == len(topic["scenes"]), name
                assert page.locator("#topic-palace .palace-spot").count() == len(spots), name
                words = page.evaluate("""(name) => TOPIC_RECORDS.find(t => t.group.name === name)
                    .group.words.map(w => w[3])""", name)
                assert all(h["id"] in words for h in spots), (name, [h["id"] for h in spots if h["id"] not in words])
                # palace sits below the word grid, above the scene dialogue
                order = page.evaluate("""() => {
                    const g = document.getElementById('topic-detail-words'),
                          p = document.getElementById('topic-palace'),
                          s = document.getElementById('topic-detail-scene');
                    return !!(g.compareDocumentPosition(p) & 4) && !!(p.compareDocumentPosition(s) & 4);
                }""")
                assert order, name
                # tap first card and last red dot
                first, last = spots[0], spots[-1]
                page.evaluate("window.__clips = []")
                card = page.locator(f'#topic-palace .palace-spot[data-a="{first["id"]}"] .palace-card')
                card.scroll_into_view_if_needed()
                card.click()
                dot = page.locator(f'#topic-palace .palace-spot[data-a="{last["id"]}"] .palace-dot')
                dot.scroll_into_view_if_needed()
                dot.click()
                clips = page.evaluate("window.__clips")
                assert clips == [first["id"], last["id"]], (name, clips)
                page.evaluate("window.__clips = []")
                # The 44px dot (or a sticky tab) can cover the anchor; the object
                # button's own click still has to play that word, and whatever is
                # on top at the anchor must belong to the same word.
                hit = page.evaluate("""(id) => {
                    const spot = document.querySelector('#topic-palace .palace-spot[data-a="' + id + '"]');
                    const btn = spot.querySelector('.palace-object');
                    btn.scrollIntoView({block:'center', inline:'center'});
                    btn.dispatchEvent(new MouseEvent('click', {bubbles:true}));
                    const r = btn.getBoundingClientRect();
                    const x = r.left + r.width / 2, y = r.top + r.height / 2;
                    const top = document.elementFromPoint(x, y);
                    const owner = top && top.closest ? top.closest('.palace-spot') : null;
                    return {played: owner ? owner.dataset.a : null,
                            inView: x >= 0 && y >= 0 && x <= innerWidth && y <= innerHeight};
                }""", first["id"])
                assert page.evaluate("window.__clips") == [first["id"]], (name, "object")
                if hit["played"] is not None:
                    assert hit["played"] == first["id"], (name, hit)
                assert page.locator("#topic-palace .p-word").count() == 0, name
                # percentage placement: red dot centre matches x/y of the image box
                pos = page.evaluate("""(id) => {
                    const spot = document.querySelector('#topic-palace .palace-spot[data-a="' + id + '"]');
                    const board = spot.closest('.palace').getBoundingClientRect();
                    const r = spot.querySelector('.palace-dot').getBoundingClientRect();
                    return [((r.left + r.width / 2) - board.left) / board.width * 100,
                            ((r.top + r.height / 2) - board.top) / board.height * 100];
                }""", first["id"])
                assert abs(pos[0] - first["x"]) < 0.6 and abs(pos[1] - first["y"]) < 0.8, (name, pos, first)
                box = page.evaluate("""(id) => {
                    const spot = document.querySelector('#topic-palace .palace-spot[data-a="' + id + '"]');
                    const board = spot.closest('.palace').getBoundingClientRect();
                    const r = spot.querySelector('.palace-card').getBoundingClientRect();
                    return [(r.left - board.left) / board.width * 100,
                            (r.top - board.top) / board.height * 100,
                            r.width / board.width * 100,
                            r.height / board.height * 100];
                }""", first["id"])
                want = first["card"]
                assert abs(box[0] - want["x"]) < 0.8 and abs(box[1] - want["y"]) < 0.8, (name, box, want)
                assert abs(box[2] - want["w"]) < 0.8 and abs(box[3] - want["h"]) < 0.8, (name, box, want)
                # every card hugs its dot (short connector) and stays inside the picture
                tight = page.evaluate("""() => [...document.querySelectorAll('#topic-palace .palace')].flatMap(board => {
                    const b = board.getBoundingClientRect();
                    return [...board.querySelectorAll('.palace-spot')].map(spot => {
                        const c = spot.querySelector('.palace-card').getBoundingClientRect();
                        const d = spot.querySelector('.palace-dot').getBoundingClientRect();
                        const cx = d.left + d.width / 2, cy = d.top + d.height / 2;
                        const cl = spot.classList;
                        const gap = cl.contains('flip') ? c.top - cy : cl.contains('side-r') ? c.left - cx :
                                    cl.contains('side-l') ? cx - c.right : cy - c.bottom;
                        const side = cl.contains('side-r') || cl.contains('side-l');
                        return {id: spot.dataset.a, gap: gap,
                                inside: c.left >= b.left + 1 && c.right <= b.right - 1 &&
                                        c.top >= b.top + 1 && c.bottom <= b.bottom + 1,
                                overDot: side ? (cy >= c.top - 1 && cy <= c.bottom + 1) : (cx >= c.left - 1 && cx <= c.right + 1)};
                    });
                })""")
                bad = [t for t in tight if not (0 < t["gap"] <= 18 and t["inside"] and t["overDot"])]
                assert not bad, (name, width, bad[:5])
                overlaps = page.evaluate("""() => [...document.querySelectorAll('#topic-palace .palace')].reduce((n, board) => {
                    const rs = [...board.querySelectorAll('.palace-card')].map(c => c.getBoundingClientRect());
                    for (let i = 0; i < rs.length; i++) for (let j = i + 1; j < rs.length; j++) {
                        const a = rs[i], b = rs[j];
                        if (a.left < b.right - 2 && a.right > b.left + 2 && a.top < b.bottom - 2 && a.bottom > b.top + 2) n++;
                    }
                    return n; }, 0)""")
                pairs = page.evaluate("""() => { const out = []; document.querySelectorAll('#topic-palace .palace').forEach(board => {
                    const cs = [...board.querySelectorAll('.palace-spot')].map(s => [s.dataset.a, s.querySelector('.palace-card').getBoundingClientRect()]);
                    for (let i = 0; i < cs.length; i++) for (let j = i + 1; j < cs.length; j++) { const a = cs[i][1], b = cs[j][1];
                        if (a.left < b.right - 2 && a.right > b.left + 2 && a.top < b.bottom - 2 && a.bottom > b.top + 2) out.push(cs[i][0] + '/' + cs[j][0]); } });
                    return out; }""")
                print(f"  {name} @{width}px: overlapping card pairs = {overlaps} {pairs}")
                # frozen picture carries the letters; hits stay transparent
                assert page.locator("#topic-palace .palace-card .p-word").count() == 0
                page.locator("#topic-palace-once").click()
                chain = page.evaluate("window.__chain")
                assert chain["ids"] == [h["id"] for h in spots] and chain["n"] == len(spots) and not chain["loop"], chain
                assert chain["gap"] == 1500, chain
                assert "停止" in page.locator("#topic-palace-once").inner_text()
                page.locator("#topic-palace-once").click()
                assert "顺序连读" in page.locator("#topic-palace-once").inner_text()
                page.locator("#topic-palace-loop").click()
                assert page.evaluate("window.__chain.loop") is True
                page.locator("#topic-palace-loop").click()
                # hide cards self-test keeps red dots tappable
                page.locator("#topic-palace-hide").check()
                page.wait_for_timeout(350)
                assert page.evaluate("document.getElementById('topic-palace').classList.contains('hide-cards')")
                assert page.locator("#topic-palace .palace-card").first.evaluate("e => getComputedStyle(e).opacity") == "0"
                assert "_bg.webp" in page.locator("#topic-palace .palace-bg").first.get_attribute("src")
                assert page.locator("#topic-palace .palace-dot").first.evaluate(
                    "e => getComputedStyle(e, '::before').opacity") == "1"
                page.locator("#topic-palace-hide").uncheck()
                assert "_review.webp" in page.locator("#topic-palace .palace-bg").first.get_attribute("src")
            # topics without palace data are unchanged
            no_palace = page.evaluate("""(names) => TOPIC_RECORDS.filter(t => names.indexOf(t.group.name) < 0)
                .map(t => t.group.name)""", list(DATA))
            for name in (no_palace[0], no_palace[-1]):
                open_topic(page, name)
                assert page.locator("#topic-palace").is_hidden(), name
            if SHOTS:
                SHOTS.mkdir(parents=True, exist_ok=True)
                tag = "mobile390" if width < 600 else "desktop1280"
                for name, fname in (("核心动词", "topic02_two_images"), ("功能词 · 的、和、去", "topic05")):
                    open_topic(page, name)
                    page.wait_for_function("""() => [...document.querySelectorAll('#topic-palace img')]
                        .every(i => i.complete && i.naturalWidth > 0)""", timeout=20000)
                    page.wait_for_timeout(300)
                    page.locator("#topic-palace").scroll_into_view_if_needed()
                    page.locator("#topic-palace").screenshot(path=str(SHOTS / f"palace_{fname}_{tag}.png"))
                    page.screenshot(path=str(SHOTS / f"palace_{fname}_{tag}_page.png"), full_page=True)
                    if width < 600:  # the 760px-wide picture scrolls sideways on phones
                        page.evaluate("document.querySelectorAll('#topic-palace .palace-scroll').forEach(s => s.scrollLeft = s.scrollWidth)")
                        page.wait_for_timeout(200)
                        page.locator("#topic-palace").screenshot(path=str(SHOTS / f"palace_{fname}_{tag}_right.png"))
                        page.evaluate("document.querySelectorAll('#topic-palace .palace-scroll').forEach(s => s.scrollLeft = 0)")
            page.evaluate("() => { playClip = window.__origClip; playChain = window.__origChain; }")
            assert not errors, errors
            page.close()
        browser.close()
finally:
    server.shutdown()
total = sum(len(s["hotspots"]) for t in DATA.values() for s in t["scenes"])
print(f"PASS memory palace: {len(DATA)} topics, "
      f"{sum(len(t['scenes']) for t in DATA.values())} images, {total} tappable words; "
      "card/dot tap -> playClip(id), clockwise chain, hide-cards, 390px + 1280px")
