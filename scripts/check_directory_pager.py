#!/usr/bin/env python3
"""Regression for minimal directory -> immersive learning on mobile/desktop."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from chrome_path import CHROME_PATH

HTML = Path(__file__).resolve().parents[1] / "index.html"

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, executable_path=CHROME_PATH)
    for width in (320, 390, 768):
        page = browser.new_page(
            viewport={"width": width, "height": 844},
            has_touch=width <= 390,
            is_mobile=width <= 390,
            color_scheme="dark",
        )
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(HTML.as_uri(), wait_until="domcontentloaded")
        page.locator("#tab-words").click()
        directory = page.locator("#topic-directory-list .topic-link")
        assert directory.count() == 74
        assert len(set(directory.all_inner_texts())) == 74
        assert directory.evaluate_all("""buttons => buttons.every((button, index) => {
            const prefix = String(index + 1).padStart(2, '0') + ' - ';
            const title = TOPIC_RECORDS[index]._shortTitle.replace(/^[0-9]+ +/, '');
            return button.firstChild.textContent === prefix + title &&
                button.getAttribute('aria-label').startsWith(prefix + title + '，') &&
                !/^[0-9]+ /.test(title);
        })""")
        assert page.locator("#word-groups").is_hidden()
        assert page.locator("#view-words .words-globals").is_hidden()
        assert page.locator(".tabs").evaluate(
            "(el) => getComputedStyle(el).position"
        ) == "fixed"
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        search = page.locator("#topic-search")
        search.fill("出行")
        assert 0 < page.locator("#topic-directory-list .topic-link:visible").count() < 74
        search.fill("")
        directory.nth(5).click()
        assert page.locator("#topic-detail").is_visible()
        assert not page.locator("#pager").is_visible()
        page.locator("#topic-detail-words .word-thumb").first.click()
        assert page.locator("#pager").is_visible()
        assert page.evaluate("pagerState.idx") == 0
        page.keyboard.press("ArrowRight")
        assert page.evaluate("pagerState.idx") == 1
        page.locator("#pager-close").click()
        assert page.locator("#view-words").is_visible()
        assert page.locator("#topic-detail").is_visible()
        page.locator("#topic-detail-words .word-thumb").nth(1).click()
        assert page.evaluate("pagerState.idx") == 1
        token = page.evaluate("playToken")
        page.locator("#pager").focus()
        page.keyboard.press("Space")
        assert page.evaluate("playToken") > token
        assert not errors, errors
        print("PASS", width, "directory, direct page, progress, audio")
        page.close()
    browser.close()
