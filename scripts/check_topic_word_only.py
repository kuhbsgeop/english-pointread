#!/usr/bin/env python3
"""Browser regression: topic-directory read buttons speak words only."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
server = ThreadingHTTPServer(("127.0.0.1", 0),
    partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True,
            channel=os.environ.get("PLAYWRIGHT_CHROME_CHANNEL") or None)
        page = browser.new_page(viewport={"width":390,"height":844})
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto(f"http://127.0.0.1:{server.server_port}/", wait_until="domcontentloaded")
        page.locator("#tab-words").click()
        page.locator("#topic-directory-list .topic-link").first.click()
        assert page.locator("#topic-detail").is_visible()
        assert page.locator("#topic-detail-scene .card-dlg").count() > 0
        page.evaluate("""() => {
            window.__originalChain = playChain;
            window.__lastChain = null;
            playChain = (ids, els, gap, opts) => {
                window.__lastChain = {ids:ids.slice(), els:els.slice(),
                    gap:gap, loop:opts.loop};
            };
        }""")
        page.locator("#topic-detail-once").click()
        result = page.evaluate("""() => {
            const t=TOPIC_RECORDS[0], c=window.__lastChain;
            return {
                count:TOPIC_RECORDS.length,
                idsMatch:JSON.stringify(c.ids) === JSON.stringify(t.group.words.map(w=>w[3])),
                marksMatch:c.els.every((el,i) => el===t.wordThumbnails[i]),
                gap:c.gap,loop:c.loop,
                fullCardRetained:t.cards[0]._fullIds.length>1,
                sceneRetained:document.querySelector('#topic-detail-scene .card-dlg')._ids.length>0
            };
        }""")
        assert result == {"count":74,"idsMatch":True,"marksMatch":True,
            "gap":1500,"loop":False,"fullCardRetained":True,"sceneRetained":True},result
        assert "停止" in page.locator("#topic-detail-once").inner_text()
        before=page.evaluate("playToken")
        page.locator("#topic-detail-once").click()
        assert page.evaluate("playToken")>before
        page.locator("#topic-detail-loop").click()
        assert page.evaluate("window.__lastChain.loop") is True
        assert "停止" in page.locator("#topic-detail-loop").inner_text()
        page.locator("#topic-detail-loop").click()
        assert page.locator("#topic-detail-loop").inner_text().find("循环读")>=0
        # Confirm word-only queues for every topic, not just the first.
        coverage=page.evaluate("""() => {
            const selected=activeCollectionTopic, good=[];
            for (const t of TOPIC_RECORDS) {
                activeCollectionTopic=t;
                readTopicCollection(false);
                const c=window.__lastChain;
                good.push(c.ids.length===t.group.words.length &&
                    c.ids.every((id,i)=>id===t.group.words[i][3]) &&
                    c.els.every((el,i)=>el===t.wordThumbnails[i]));
            }
            activeCollectionTopic=selected;
            return good;
        }""")
        assert len(coverage)==74 and all(coverage),coverage
        page.evaluate("() => { playChain = window.__originalChain; }")
        page.locator("#topic-detail-words .word-thumb").first.click()
        assert page.locator("#pager .word-card .card-dlg").count()>0
        page.locator("#pager-close").click()
        assert page.locator("#topic-detail").is_visible()
        page.locator("#topic-detail-back").click()
        assert page.locator("#topic-directory").is_visible()
        assert not errors, errors
        browser.close()
    print("PASS word-only topic directory: 74 topics, one-time/loop/stop, full card preserved")
finally:
    server.shutdown()
