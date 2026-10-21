#!/usr/bin/env python3
"""iOS-style tabs, icon masks, responsive layout and topic-practice smoke test."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parents[1] / "index.html").as_uri()
with sync_playwright() as w:
    try:
        browser = w.chromium.launch(headless=True)
    except Exception:
        browser = w.chromium.launch(headless=True, executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    for width in (320, 375, 390, 430, 768):
        page = browser.new_page(viewport={"width":width,"height":844}, color_scheme="dark",
                                has_touch=width<=430, is_mobile=width<=430)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url, wait_until="domcontentloaded")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        rects = page.locator("nav.tabs button:visible").evaluate_all(
            """elements => elements.map(e => {
              const r=e.getBoundingClientRect();return [r.left,r.right];
            })""")
        assert all(0<=left and right<=width+1 for left,right in rects), (width,rects)
        words = page.locator("#tab-words")
        assert words.evaluate("(e)=>getComputedStyle(e).flexDirection")=="column"
        assert "data:image/svg+xml" in words.evaluate(
            '(e)=>getComputedStyle(e,"::before").webkitMaskImage')
        words.click()
        page.locator("#topic-directory-list .topic-link").nth(3).click()
        assert page.locator("#pager").is_visible()
        page.locator('[data-pager-mode="practice"]').click()
        practice = page.locator("#pager .pager-practice")
        assert practice.locator(".practice-controls button").count()==5
        assert practice.locator(".practice-turn.answer").is_visible()
        assert "data:image/svg+xml" in practice.locator(".practice-prev").evaluate(
            '(e)=>getComputedStyle(e,"::before").webkitMaskImage')
        page.locator("#pager-close").click()
        theme=page.locator("nav.tabs .theme-toggle")
        theme.click(); theme.click()
        assert page.evaluate("document.documentElement.dataset.theme")=="dark"
        assert not errors, errors
        print("PASS iOS icon nav",width)
        page.close()
    browser.close()
