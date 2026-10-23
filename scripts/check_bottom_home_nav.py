#!/usr/bin/env python3
"""Regression for bottom navigation and phonics attribution after footer cleanup."""
from pathlib import Path
from playwright.sync_api import sync_playwright
url=(Path(__file__).resolve().parents[1]/'index.html').as_uri()
with sync_playwright() as pw:
    try:
        browser=pw.chromium.launch(headless=True)
    except Exception:
        browser=pw.chromium.launch(headless=True,executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    for width in (320,375,390,768):
        page=browser.new_page(viewport={'width':width,'height':844},color_scheme='dark',has_touch=width<=390,is_mobile=width<=390)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url,wait_until='domcontentloaded')
        assert page.locator('nav.tabs button').all_text_contents()==['首页','自然拼读','高频词']
        assert 'on' in page.locator('#tab-flashcards').get_attribute('class').split()
        assert page.locator('nav.tabs .theme-toggle').count()==0
        assert page.locator('body > p').count()==0
        assert page.locator('#view-phonics [data-back]').count()==0
        assert page.locator('#view-words [data-back]').count()==0
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.locator('#tab-phonics').click()
        assert page.locator('#tab-phonics').get_attribute('aria-current')=='page'
        page.locator('.ph-thumb').nth(2).click()
        assert page.locator('#pager .theme-toggle').is_visible()
        license_info=page.locator('#pager .pager-slide').nth(2).locator('.phoneme-audio-credit')
        assert license_info.count()==1
        license_info.locator('summary').click()
        assert license_info.locator('a').count()==2
        assert license_info.locator('a').first.is_visible()
        page.locator('#pager-close').click()
        page.locator('#tab-words').click()
        assert page.locator('#topic-directory-list .topic-link').count()==57
        page.locator('#tab-flashcards').click()
        assert page.locator('#flashcards').is_visible()
        assert page.locator('#tab-flashcards').get_attribute('aria-current')=='page'
        assert not errors, errors
        print('PASS home-first, no extra footer/back/theme, retained license',width)
        page.close()
    browser.close()
