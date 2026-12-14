#!/usr/bin/env python3
"""Previous/next theme on the word catalog: stay on the list, no wrap, every topic."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

from chrome_path import CHROME_PATH

ROOT = Path(__file__).resolve().parents[1]
SHOTS = Path(os.environ.get("TOPIC_STEP_SHOTS", "/tmp/topic-step-shots"))


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def layout_of(page):
    return page.evaluate("""() => {
        const title = document.getElementById('topic-detail-title');
        const progress = document.getElementById('topic-detail-progress');
        const prev = document.getElementById('topic-detail-prev');
        const next = document.getElementById('topic-detail-next');
        const broom = document.getElementById('clear-topic-visits');
        const back = document.getElementById('topic-detail-back');
        const rect = (el) => {
            const r = el.getBoundingClientRect();
            return {left:r.left, right:r.right, top:r.top, bottom:r.bottom, width:r.width, height:r.height};
        };
        const boxes = {
            title: rect(title), progress: rect(progress), prev: rect(prev),
            next: rect(next), broom: rect(broom), back: rect(back)
        };
        function overlaps(a, b) {
            return a.left < b.right - 0.5 && a.right > b.left + 0.5 &&
                   a.top < b.bottom - 0.5 && a.bottom > b.top + 0.5;
        }
        const vw = document.documentElement.clientWidth;
        const textClipped = (el) => el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1;
        const ps = getComputedStyle(prev);
        const bs = getComputedStyle(broom);
        return {
            boxes,
            order: boxes.prev.right <= boxes.next.left + 0.5 && boxes.next.right <= boxes.broom.left + 0.5,
            titleOverlap: overlaps(boxes.title, boxes.prev) || overlaps(boxes.title, boxes.next) ||
                overlaps(boxes.title, boxes.broom) || overlaps(boxes.progress, boxes.prev) ||
                overlaps(boxes.progress, boxes.next) || overlaps(boxes.progress, boxes.broom),
            backOverlap: overlaps(boxes.back, boxes.prev) || overlaps(boxes.back, boxes.next) ||
                overlaps(boxes.back, boxes.broom),
            inView: [boxes.prev, boxes.next, boxes.broom, boxes.title, boxes.back].every(r =>
                r.width > 0 && r.height > 0 && r.left >= -1 && r.right <= vw + 1 && r.top >= -1),
            pageOverflow: document.documentElement.scrollWidth > vw + 1,
            titleClipped: textClipped(title),
            progressClipped: textClipped(progress),
            prevSize: [boxes.prev.width, boxes.prev.height],
            nextSize: [boxes.next.width, boxes.next.height],
            sameChip: ps.backgroundColor === bs.backgroundColor && ps.borderTopColor === bs.borderTopColor &&
                ps.borderRadius === bs.borderRadius && ps.color === bs.color,
            title: title.textContent
        };
    }""")


def assert_layout(page, label):
    info = layout_of(page)
    assert info["order"], (label, "buttons are not prev, next, broom", info["boxes"])
    assert not info["titleOverlap"], (label, "controls cover the title", info["boxes"])
    assert not info["backOverlap"], (label, "controls cover 目录", info["boxes"])
    assert info["inView"], (label, "controls leave the viewport", info["boxes"])
    assert not info["pageOverflow"], (label, "page scrolls sideways")
    assert not info["titleClipped"], (label, "title text is clipped", info["title"])
    assert not info["progressClipped"], (label, "progress text is clipped")
    assert info["prevSize"][0] >= 44 and info["prevSize"][1] >= 44, (label, info["prevSize"])
    assert info["nextSize"][0] >= 44 and info["nextSize"][1] >= 44, (label, info["nextSize"])
    assert info["sameChip"], (label, "step buttons do not match the broom chip")
    return info


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=CHROME_PATH, headless=True)
            page = browser.new_page(
                viewport={"width": 390, "height": 844},
                color_scheme="dark",
                device_scale_factor=2,
            )
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.route("**/*.{jpg,jpeg,png,webp,gif,mp3,wav}", lambda route: route.abort())
            page.add_init_script("localStorage.setItem('english_ielts_color_mode_v1','dark');")
            page.goto(os.environ.get("TOPIC_STEP_TEST_URL", f"http://127.0.0.1:{server.server_port}/"), wait_until="domcontentloaded")
            page.locator("#tab-words").click()
            links = page.locator("#topic-directory-list .topic-link")
            count = links.count()
            assert count >= 2
            links.first.click()
            assert page.locator("#topic-detail").is_visible()
            assert page.locator("#topic-directory").is_hidden()
            assert page.locator("#topic-detail-prev").is_disabled()
            assert page.locator("#topic-detail-next").is_enabled()
            assert "已是第一个主题" in page.locator("#topic-detail-prev").get_attribute("aria-label")
            first_title = page.locator("#topic-detail-title").inner_text()
            page.evaluate("() => document.getElementById('topic-detail-prev').click()")
            assert page.locator("#topic-detail-title").inner_text() == first_title

            # The same topic arrows work from the palace heading, including on a narrow phone.
            for width in (320, 390, 1280):
                page.set_viewport_size({"width": width, "height": 844})
                assert page.locator("#topic-palace-prev").is_disabled()
                assert page.locator("#topic-palace-next").is_enabled()
                assert page.locator("#topic-palace-next").get_attribute("aria-label") == (
                    page.locator("#topic-detail-next").get_attribute("aria-label"))
                assert page.locator("#topic-palace-next").evaluate("""button => {
                    const rect = button.getBoundingClientRect();
                    return rect.width >= 44 && rect.height >= 44 && rect.left >= 0 && rect.right <= innerWidth;
                }""")
                page.locator("#topic-palace-next").click()
                assert page.evaluate("TOPIC_RECORDS.indexOf(activeCollectionTopic)") == 1
                assert page.locator("#topic-directory").is_hidden()
                assert page.locator("#pager").is_hidden()
                assert page.locator("#palace-viewer").is_hidden()
                assert page.locator("#topic-detail-title").inner_text() != first_title
                page.locator("#topic-palace-prev").click()
                assert page.locator("#topic-detail-title").inner_text() == first_title
            # Check the transition from the last illustrated theme to a theme without a picture.
            last_illustrated = page.evaluate("""() => {
                const i = TOPIC_RECORDS.findLastIndex(t => palaceDataFor(t)?.scenes.length);
                openTopicCollection(TOPIC_RECORDS[i]);
                return i;
            }""")
            page.locator("#topic-palace-next").click()
            assert page.evaluate("TOPIC_RECORDS.indexOf(activeCollectionTopic)") == last_illustrated + 1
            assert page.locator("#topic-palace").is_hidden()
            page.locator("#topic-detail-prev").click()
            assert page.locator("#topic-palace").is_visible()
            page.evaluate("() => openTopicCollection(TOPIC_RECORDS[0])")
            page.set_viewport_size({"width": 390, "height": 844})

            # Real tap moves to the next theme and keeps the catalog page.
            page.locator("#topic-detail-next").click()
            assert page.locator("#topic-detail").is_visible()
            assert page.locator("#topic-directory").is_hidden()
            assert page.locator("#pager").is_hidden()
            assert page.locator("#palace-viewer").is_hidden()
            assert page.locator("#view-words").is_visible()
            assert page.locator("#view-home").is_hidden()
            second = page.evaluate("""() => ({
                title: document.getElementById('topic-detail-title').textContent,
                expect: TOPIC_RECORDS[1]._shortTitle || TOPIC_RECORDS[1].group.name,
                words: document.querySelectorAll('#topic-detail-words .word-thumb').length,
                expectWords: TOPIC_RECORDS[1].group.words.length,
                progress: document.getElementById('topic-detail-progress').textContent,
                active: TOPIC_RECORDS[1].directoryButton.classList.contains('active'),
                prevOn: !document.getElementById('topic-detail-prev').disabled
            })""")
            assert second["title"] == second["expect"] and second["title"] != first_title
            assert second["words"] == second["expectWords"]
            assert second["progress"] == "已浏览 0 / %d 个词" % second["expectWords"]
            assert second["active"] and second["prevOn"]

            # Sequential and loop read follow the theme now on screen, words only.
            page.evaluate("""() => {
                window.__originalChain = playChain;
                window.__lastChain = null;
                playChain = (ids, els, gap, opts) => {
                    window.__lastChain = {ids: ids.slice(), gap: gap, loop: !!(opts && opts.loop)};
                };
            }""")
            page.locator("#topic-detail-once").click()
            spoken = page.evaluate("""() => {
                const t = TOPIC_RECORDS[1];
                const c = window.__lastChain;
                return {
                    match: JSON.stringify(c.ids) === JSON.stringify(t.group.words.map(w => w[3])),
                    gap: c.gap, loop: c.loop,
                    notScene: !c.ids.some(id => String(id).indexOf('dlg') === 0 || String(id).indexOf('tpl_') === 0)
                };
            }""")
            assert spoken == {"match": True, "gap": 1500, "loop": False, "notScene": True}, spoken
            assert "停止" in page.locator("#topic-detail-once").inner_text()
            page.locator("#topic-detail-next").click()
            assert "顺序读" in page.locator("#topic-detail-once").inner_text()
            assert "循环读" in page.locator("#topic-detail-loop").inner_text()
            assert page.evaluate("TOPIC_RECORDS.indexOf(activeCollectionTopic)") == 2
            page.locator("#topic-detail-loop").click()
            looped = page.evaluate("""() => {
                const t = TOPIC_RECORDS[2], c = window.__lastChain;
                return c.loop === true && c.gap === 1500 &&
                    JSON.stringify(c.ids) === JSON.stringify(t.group.words.map(w => w[3]));
            }""")
            assert looped
            page.locator("#topic-detail-prev").click()
            assert "循环读" in page.locator("#topic-detail-loop").inner_text()
            assert page.evaluate("TOPIC_RECORDS.indexOf(activeCollectionTopic)") == 1
            page.evaluate("() => { playChain = window.__originalChain; }")

            # Opening a card still marks that theme only; stepping does not carry the count.
            page.locator("#topic-detail-words .word-thumb").first.click()
            assert page.locator("#pager").is_visible()
            page.locator("#pager-close").click()
            assert page.locator("#topic-detail").is_visible()
            assert page.locator("#pager").is_hidden()
            marked = page.locator("#topic-detail-progress").inner_text()
            assert marked.startswith("已浏览 1 / ")
            page.locator("#topic-detail-next").click()
            assert page.locator("#topic-detail-progress").inner_text().startswith("已浏览 0 / ")
            page.locator("#topic-detail-prev").click()
            assert page.locator("#topic-detail-progress").inner_text() == marked

            # Stepping from inside the card pager or the palace viewer returns to the catalog.
            page.locator("#topic-detail-words .word-thumb").first.click()
            assert page.locator("#pager").is_visible()
            page.evaluate("() => document.getElementById('topic-detail-next').click()")
            assert page.locator("#pager").is_hidden()
            assert page.locator("#palace-viewer").is_hidden()
            assert page.locator("#topic-detail").is_visible()
            assert page.evaluate("TOPIC_RECORDS.indexOf(activeCollectionTopic)") == 2
            palace_at = page.evaluate("""() => {
                const i = TOPIC_RECORDS.findIndex(t => {
                    const data = window.PALACE_SCENES && PALACE_SCENES[t.group.name];
                    return data && data.scenes && data.scenes.length;
                });
                openTopicCollection(TOPIC_RECORDS[i]);
                openPalaceViewer(0);
                return {i, open: !document.getElementById('palace-viewer').hidden};
            }""")
            assert palace_at["open"]
            page.evaluate("() => document.getElementById('topic-detail-next').click()")
            assert page.locator("#palace-viewer").is_hidden()
            assert page.locator("#topic-detail").is_visible()
            assert page.locator("#topic-directory").is_hidden()
            assert page.evaluate("TOPIC_RECORDS.indexOf(activeCollectionTopic)") == palace_at["i"] + 1

            # The broom still clears only the theme on screen, and a cancelled clear stays put.
            page.evaluate("() => openTopicCollection(TOPIC_RECORDS[1])")
            seen_before = page.evaluate("() => TOPIC_RECORDS[1].group.words.filter(w => visitedWords[w[3]]).length")
            assert seen_before == 1
            messages = []
            page.once("dialog", lambda dialog: (messages.append(dialog.message), dialog.dismiss()))
            page.locator("#clear-topic-visits").click()
            topic_name = page.evaluate("TOPIC_RECORDS[1].group.name")
            assert messages and topic_name in messages[0], messages
            assert page.evaluate("() => TOPIC_RECORDS[1].group.words.filter(w => visitedWords[w[3]]).length") == 1
            assert page.evaluate("TOPIC_RECORDS.indexOf(activeCollectionTopic)") == 1
            assert page.locator("#clear-topic-visits svg").count() == 1

            # Search does not turn the step buttons into a filtered loop.
            page.evaluate("""() => {
                const input = document.getElementById('topic-search');
                input.value = TOPIC_RECORDS[0].group.words[0][0];
                input.dispatchEvent(new Event('input', {bubbles:true}));
                openTopicCollection(TOPIC_RECORDS[0]);
            }""")
            page.locator("#topic-detail-next").click()
            assert page.evaluate("TOPIC_RECORDS.indexOf(activeCollectionTopic)") == 1
            page.evaluate("() => { const input = document.getElementById('topic-search'); input.value = ''; input.dispatchEvent(new Event('input', {bubbles:true})); openTopicCollection(TOPIC_RECORDS[0]); }")

            walked = page.evaluate("""() => {
                function snap() {
                    const t = activeCollectionTopic;
                    const i = TOPIC_RECORDS.indexOf(t);
                    const shown = [...document.querySelectorAll('#topic-detail-words .t-word')].map(el => el.textContent);
                    const seen = t.group.words.filter(w => visitedWords[w[3]]).length;
                    const palaceData = palaceDataFor(t);
                    return {
                        i,
                        title: document.getElementById('topic-detail-title').textContent,
                        expectTitle: t._shortTitle || t.group.name,
                        progress: document.getElementById('topic-detail-progress').textContent,
                        expectProgress: '已浏览 ' + seen + ' / ' + t.group.words.length + ' 个词',
                        wordsMatch: JSON.stringify(shown) === JSON.stringify(t.group.words.map(w => w[0])),
                        prevDisabled: document.getElementById('topic-detail-prev').disabled,
                        nextDisabled: document.getElementById('topic-detail-next').disabled,
                        detail: !document.getElementById('topic-detail').hidden,
                        directoryHidden: document.getElementById('topic-directory').hidden,
                        pagerHidden: document.getElementById('pager').hidden,
                        viewerHidden: document.getElementById('palace-viewer').hidden,
                        wordsView: !document.getElementById('view-words').hidden,
                        palaceShown: !document.getElementById('topic-palace').hidden,
                        palaceExpected: !!(palaceData && palaceData.scenes && palaceData.scenes.length),
                        active: t.directoryButton.classList.contains('active'),
                        once: document.getElementById('topic-detail-once').textContent,
                        loop: document.getElementById('topic-detail-loop').textContent,
                        knowledge: document.getElementById('topic-detail-knowledge').textContent
                    };
                }
                const forward = [];
                let guard = 0;
                while (guard++ < TOPIC_RECORDS.length + 3) {
                    const row = snap();
                    forward.push(row);
                    const next = document.getElementById('topic-detail-next');
                    if (next.disabled) {
                        const before = row.title;
                        next.click();
                        row.stayed = document.getElementById('topic-detail-title').textContent === before;
                        break;
                    }
                    next.click();
                }
                const back = [];
                guard = 0;
                while (guard++ < TOPIC_RECORDS.length + 3) {
                    const prev = document.getElementById('topic-detail-prev');
                    if (prev.disabled) {
                        const before = document.getElementById('topic-detail-title').textContent;
                        prev.click();
                        back.push({
                            i: TOPIC_RECORDS.indexOf(activeCollectionTopic),
                            stayed: document.getElementById('topic-detail-title').textContent === before
                        });
                        break;
                    }
                    prev.click();
                    back.push(snap());
                }
                return {n: TOPIC_RECORDS.length, forward, back};
            }""")
            n = walked["n"]
            assert n == count
            forward = walked["forward"]
            assert len(forward) == n, len(forward)
            titles = []
            knowledge_changed = False
            for i, row in enumerate(forward):
                assert row["i"] == i, row
                assert row["title"] == row["expectTitle"]
                assert row["progress"] == row["expectProgress"], (i, row["progress"], row["expectProgress"])
                assert row["wordsMatch"]
                assert row["prevDisabled"] is (i == 0)
                assert row["nextDisabled"] is (i == n - 1)
                assert row["detail"] and row["directoryHidden"] and row["pagerHidden"] and row["viewerHidden"]
                assert row["wordsView"] and row["palaceShown"] is row["palaceExpected"]
                assert row["active"]
                assert "顺序读" in row["once"] and "停止" not in row["once"]
                assert "循环读" in row["loop"]
                titles.append(row["title"])
                if i and row["knowledge"] != forward[0]["knowledge"]:
                    knowledge_changed = True
            assert forward[-1]["stayed"] is True
            assert len(set(titles)) == n
            assert knowledge_changed
            assert any("形容词" in title and "日常用语" in title for title in titles), titles
            back = walked["back"]
            assert back[-1]["i"] == 0 and back[-1]["stayed"] is True
            assert [row["i"] for row in back[:-1]] == list(range(n - 2, -1, -1))

            # Phone and tablet, portrait and landscape: title stays readable, targets stay put.
            adjective = page.evaluate("""() => {
                const i = TOPIC_RECORDS.findIndex(t => {
                    const name = t._shortTitle || t.group.name;
                    return name.indexOf('形容词') !== -1 && name.indexOf('日常用语') !== -1;
                });
                const longest = TOPIC_RECORDS.reduce((best, t, idx) => {
                    const name = t._shortTitle || t.group.name;
                    return name.length > best.name.length ? {i: idx, name} : best;
                }, {i: 0, name: ''});
                return {i, longest};
            }""")
            assert adjective["i"] >= 0
            viewports = [
                ("phone-portrait", 390, 844),
                ("phone-landscape", 844, 390),
                ("phone-narrow", 320, 568),
                ("tablet-portrait", 768, 1024),
                ("tablet-landscape", 1024, 768),
            ]
            for label, width, height in viewports:
                page.set_viewport_size({"width": width, "height": height})
                page.evaluate("(i) => openTopicCollection(TOPIC_RECORDS[i])", adjective["i"])
                info = assert_layout(page, label + " 形容词")
                page.locator(".topic-detail-head").screenshot(path=str(SHOTS / f"{label}-adjective.png"))
                page.evaluate("(i) => openTopicCollection(TOPIC_RECORDS[i])", adjective["longest"]["i"])
                assert_layout(page, label + " long-title")
            page.locator(".topic-detail-head").screenshot(path=str(SHOTS / "tablet-landscape-long.png"))

            # Light theme keeps the same chip relationship and does not cover the title.
            page.evaluate("""() => {
                themeMode = 'light';
                localStorage.setItem('english_ielts_color_mode_v1','light');
                applyColorMode();
            }""")
            page.set_viewport_size({"width": 390, "height": 844})
            page.evaluate("(i) => openTopicCollection(TOPIC_RECORDS[i])", adjective["i"])
            assert_layout(page, "light phone")
            assert not errors, errors
            browser.close()
        print("PASS topic theme step: %d topics, no wrap, catalog only" % count)
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
