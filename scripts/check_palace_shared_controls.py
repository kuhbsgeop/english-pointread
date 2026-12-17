from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright, expect
from chrome_path import CHROME_PATH
from check_palace_module import Quiet, blank, touch

ROOT=Path(__file__).resolve().parents[1]
def swipe(page,board,dx,dy):
    x,y=blank(board); page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+dx,y+dy,steps=8);page.mouse.up()
def lock_and_drag(page):
    page.click('#tab-palace')
    item=page.locator('#palace-directory-list button').first
    title=item.locator('span').inner_text();item.click()
    expect(page.locator('#palace-module-title')).to_have_text(title)
    assert page.locator('#palace-module-count').count()==0
    bd=page.locator('#palace-board'); lock=page.locator('#palace-images .palace-dialogue-lock')
    expect(lock).to_have_attribute('aria-pressed','false')
    assert bd.locator('.palace-dialogue:not([hidden])').count()==0
    lock.click();expect(lock).to_have_attribute('aria-pressed','true')
    assert bd.locator('.palace-dialogue:not([hidden])').count()>0
    assert bd.evaluate("b=>b.classList.contains('palace-dialogues-unlocked')")
    lock.click();assert bd.locator('.palace-dialogue:not([hidden])').count()==0
    card=bd.locator('.palace-card').first; dot=bd.locator('.palace-dot').first
    page.locator('#palace-images .palace-card-lock').click()
    c0=card.bounding_box(); d0=dot.bounding_box()
    x,y=c0['x']+c0['width']/2,c0['y']+c0['height']/2
    page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+40,y+20,steps=8);page.mouse.up()
    c1=card.bounding_box();d1=dot.bounding_box()
    assert abs(c1['x']-c0['x'])>10,(c0,c1)
    assert abs((c1['x']-c0['x'])-(d1['x']-d0['x']))<2,(c0,c1,d0,d1)
    assert abs((c1['y']-c0['y'])-(d1['y']-d0['y']))<2
    page.locator('#palace-images .palace-card-lock').click()
    page.mouse.click(*blank(bd));expect(page.locator('#palace-viewer')).to_be_visible()
    expect(page.locator('#pv-bar-toggle')).to_have_attribute('aria-expanded','false')
    assert page.locator('#pv-gallery-prev,#pv-gallery-next').count()==0
    full=page.locator('#pv-board-wrap .palace:visible');sid=full.get_attribute('data-scene')
    swipe(page,full,-100,0);expect(full).not_to_have_attribute('data-scene',sid)
    page.locator('#pv-close').click()
    print('PASS gallery title, dialogue lock/unlock, dot drag, collapsed fullscreen and swipe',flush=True)
def shared_words(page):
    page.click('#tab-words')
    page.evaluate('openTopicCollection(TOPIC_RECORDS[15])')
    b=page.locator('#topic-palace-scenes .palace:visible')
    expect(b).to_have_count(1)
    sid=b.get_attribute('data-scene')
    page.locator('#topic-palace-next').click()
    expect(b).not_to_have_attribute('data-scene',sid)
    b.scroll_into_view_if_needed()
    page.mouse.click(*blank(b));expect(page.locator('#palace-viewer')).to_be_visible()
    expect(page.locator('#pv-bar-toggle')).to_have_attribute('aria-expanded','false')
    fs=page.locator('#pv-board-wrap .palace:visible');sid=fs.get_attribute('data-scene')
    swipe(page,fs,-100,0);expect(fs).not_to_have_attribute('data-scene',sid)
    page.locator('#pv-close').click()
    print('PASS word palace same fullscreen and scene navigation',flush=True)
def main():
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT))) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}'
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=CHROME_PATH,headless=True)
            page=browser.new_page(viewport={'width':1366,'height':768})
            page.route('https://fonts.googleapis.com/**',lambda route:route.abort())
            errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
            page.goto(url,wait_until='domcontentloaded',timeout=60000)
            lock_and_drag(page);shared_words(page)
            assert not errors,errors
            phone=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
            mobile=phone.new_page()
            mobile.route('https://fonts.googleapis.com/**',lambda route:route.abort())
            mobile.goto(url,wait_until='domcontentloaded',timeout=60000);mobile.click('#tab-palace')
            mobile.locator('#palace-directory-list button').first.click()
            bd=mobile.locator('#palace-board')
            mobile.touchscreen.tap(*blank(bd))
            expect(mobile.locator('#palace-viewer')).to_be_visible()
            expect(mobile.locator('#pv-bar-toggle')).to_have_attribute('aria-expanded','false')
            full=mobile.locator('#pv-board-wrap .palace:visible');before=full.get_attribute('data-scene')
            x,y=blank(full);touch(phone.new_cdp_session(mobile),[(x,y)],[(x,y-100)])
            expect(full).not_to_have_attribute('data-scene',before)
            print('PASS mobile rotated touch swipe',flush=True)
            browser.close()
if __name__=='__main__':main()
