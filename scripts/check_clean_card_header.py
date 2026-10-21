#!/usr/bin/env python3
"""Regression for simplified English cards, playback controls and history."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url=(Path(__file__).resolve().parents[1]/"index.html").as_uri()
with sync_playwright() as pw:
    try:
        browser=pw.chromium.launch(headless=True)
    except Exception:
        browser=pw.chromium.launch(headless=True,executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    for width in (320,390,768):
        page=browser.new_page(viewport={"width":width,"height":844},color_scheme="dark",has_touch=width<500,is_mobile=width<500)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(url,wait_until="domcontentloaded")
        assert page.locator(".intro").count()==0
        assert page.locator("nav.tabs .speed-toggle").count()==0
        page.locator("#tab-phonics").click()
        assert page.locator("#view-phonics .view-note").count()==0
        assert page.locator("#view-phonics .view-head h2").count()==0
        page.locator(".ph-thumb").nth(1).click()
        assert page.locator("#pager #spd-slow").is_visible()
        page.locator("#spd-slow").click()
        assert page.evaluate("slow") is True
        page.locator("#pager-history").click()
        assert page.locator("#pager-history-panel").is_visible()
        page.locator("#pager-history").click()
        page.locator("#pager-close").click()
        page.locator("#tab-words").click()
        assert page.locator("#view-words .view-head h2").count()==0
        page.locator("#topic-directory-list .topic-link").nth(2).click()
        assert page.locator("details.word-scene-extra").count()==0
        page.keyboard.press("ArrowRight")
        page.keyboard.press("ArrowRight")
        assert page.evaluate("pagerState.idx")==2
        page.locator("#pager-history").click()
        assert page.locator("#pager-history-items button").count()>=2
        page.locator("#pager-history-items button").nth(1).click()
        assert page.evaluate("pagerState.idx")==1
        assert page.locator("#pager-history-panel").is_hidden()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        print("PASS clean UI/history/speed/short dialogue",width)
        page.close()
    browser.close()
