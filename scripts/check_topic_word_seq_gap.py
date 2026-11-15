#!/usr/bin/env python3
"""Word-directory sequential play waits 1.5s between word clips.

The ▶ 顺序读 / ↻ 循环读 buttons on a topic collection share
readTopicCollection(). Sentence and dialogue playChain calls use their
own gaps and are not covered here.
"""
import os
import re
import shutil
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
EXPECTED_MS = 1500


def chrome_path():
    for cand in [
        os.environ.get("CHROME_PATH"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]:
        if cand and os.path.exists(cand):
            return cand
    raise SystemExit("No Chrome/Chromium found; set CHROME_PATH")


def static_check(page: str) -> None:
    match = re.search(r"var\s+TOPIC_COLLECTION_WORD_GAP_MS\s*=\s*(\d+)\s*;", page)
    assert match, "TOPIC_COLLECTION_WORD_GAP_MS is missing from index.html"
    assert int(match.group(1)) == EXPECTED_MS, (
        f"word-directory gap is {match.group(1)} ms, expected {EXPECTED_MS}"
    )
    fn = re.search(
        r"function\s+readTopicCollection\s*\([^)]*\)\s*\{.*?\n      \}",
        page,
        re.S,
    )
    assert fn, "readTopicCollection not found"
    body = fn.group(0)
    assert "playChain(ids, marks, TOPIC_COLLECTION_WORD_GAP_MS" in body, body
    assert re.search(r"playChain\([^)]*\b330\b", body) is None, body
    assert page.count("TOPIC_COLLECTION_WORD_GAP_MS") == 2, (
        "constant should be declared once and used once in readTopicCollection"
    )


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def browser_check() -> None:
    from playwright.sync_api import sync_playwright

    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
    Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                executable_path=chrome_path(),
                headless=True,
                args=["--no-sandbox"],
            )
            page = browser.new_page(
                viewport={"width": 390, "height": 844},
                is_mobile=True,
                has_touch=True,
            )
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.goto(
                "http://127.0.0.1:%s/" % srv.server_port,
                wait_until="domcontentloaded",
            )
            page.evaluate(
                """() => {
                  window._gapCalls = [];
                  playChain = function(ids, els, gap, opts) {
                    window._gapCalls.push({
                      ids: ids.slice(),
                      gap: gap,
                      loop: !!(opts && opts.loop)
                    });
                  };
                }"""
            )
            page.evaluate(
                """() => {
                  showView('words');
                  var topic = TOPIC_RECORDS.find(function (t) {
                    return t.group && t.group.name === '听读题目常用词';
                  }) || TOPIC_RECORDS[0];
                  openTopicCollection(topic);
                }"""
            )
            page.locator("#topic-detail-once").click()
            once = page.evaluate("window._gapCalls.at(-1)")
            assert once, "顺序读 did not call playChain"
            assert once["gap"] == EXPECTED_MS, once
            assert once["loop"] is False, once
            assert len(once["ids"]) >= 2, once
            page.locator("#topic-detail-loop").click()
            looped = page.evaluate("window._gapCalls.at(-1)")
            assert looped["gap"] == EXPECTED_MS and looped["loop"] is True, looped
            assert not errors, errors
            browser.close()
    finally:
        srv.shutdown()
    print(f"PASS browser: topic-directory 顺序读/循环读 use {EXPECTED_MS} ms gaps")


def main():
    page = INDEX.read_text(encoding="utf-8")
    static_check(page)
    print(f"PASS static: readTopicCollection waits {EXPECTED_MS} ms between words")
    browser_check()


if __name__ == "__main__":
    main()
