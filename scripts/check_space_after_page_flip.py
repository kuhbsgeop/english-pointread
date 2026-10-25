#!/usr/bin/env python3
"""Regression: Space after arrow/swipe must always play the visible card."""
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def main():
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(Path(__file__).resolve().parents[1])))
    Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",headless=True)
            page=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(f'http://127.0.0.1:{srv.server_port}/',wait_until='domcontentloaded')
            assert page.locator('#view-home').is_visible()
            page.evaluate("""() => {
                window._oldPlayOne=playOne;
                window._heard=[];
                playOne=(id,done)=>window._heard.push(id);
            }""")
            def open_mode(mode):
                page.evaluate("""mode => {
                    if(mode==='words'){showView('words');openTopicPager(TOPIC_RECORDS[0],'words',0);}
                    else if(mode==='phonics'){showView('phonics');openPager('自然拼读',ALL_PH_CARDS,0,'phonics');}
                    else {showView('patterns');openPager(PATTERN_TOPICS[0].group.name,
                        PATTERN_TOPICS[0].cards,0,'patterns',PATTERN_TOPICS[0]);}
                }""",mode)
            def expected_first():return page.evaluate('pagerState.cards[pagerState.idx]._fullIds[0]')
            def press_and_assert(mode,label):
                expected=expected_first()
                prior=page.evaluate("window._heard.length")
                page.keyboard.press('Space')
                heard=page.evaluate("window._heard.slice(%d)"%prior)
                assert heard==[expected],(mode,label,expected,heard)
                assert page.evaluate("blankCardPlayback?.card === pagerState.cards[pagerState.idx]"),(mode,label)
                after=page.evaluate('playToken')
                page.keyboard.press('Space')
                assert page.evaluate('playToken')==after+1,(mode,label)
                assert page.evaluate('!blankCardPlayback'),(mode,label)
            for mode in ('words','phonics','patterns'):
                open_mode(mode)
                # Focus first card deliberately, then turn page. The previously
                # focused offscreen card must not swallow the next Space key.
                page.evaluate('pagerState.cards[0].focus()')
                page.keyboard.press('ArrowRight')
                assert page.evaluate('pagerState.idx')==1
                assert page.evaluate('document.activeElement===pagerEl')
                press_and_assert(mode,'ArrowRight from focused old card')
                page.evaluate('pagerState.cards[1].focus()')
                page.keyboard.press('ArrowRight')
                assert page.evaluate('pagerState.idx')==2
                press_and_assert(mode,'second arrow')
                # Even an old focused inner word/phonetic element must not stay
                # focused after navigation to another slide.
                page.evaluate("""() => {
                  const c=pagerState.cards[pagerState.idx];
                  const inner=c.querySelector('[tabindex="0"]');
                  (inner||c).focus();
                }""")
                page.evaluate('pagerGo(3)')
                assert page.evaluate('document.activeElement===pagerEl'),mode
                press_and_assert(mode,'programmatic flip from inner focus')
                # Swipe via pointer events and play without touching new card.
                page.evaluate("""() => {
                  const v=pagerView;
                  v.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,pointerId:89,pointerType:'touch',clientX:275,clientY:350}));
                  v.dispatchEvent(new PointerEvent('pointermove',{bubbles:true,pointerId:89,pointerType:'touch',clientX:100,clientY:350}));
                  v.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,pointerId:89,pointerType:'touch',clientX:100,clientY:350}));
                }""")
                assert page.evaluate('pagerState.idx')==4
                press_and_assert(mode,'swipe flip')
                page.evaluate('closePager()')
                print('PASS',mode,'arrows, inner focused element, swipe; Space uses CURRENT card and toggles')
            # Native input typing cannot start audio, even while pager open.
            open_mode('words')
            page.evaluate("""() => {
              const i=document.createElement('input');i.id='space-input';
              document.body.appendChild(i);i.focus();
            }""")
            count=page.evaluate('_heard.length')
            page.keyboard.press('Space')
            assert page.locator('#space-input').input_value()==' '
            assert page.evaluate('_heard.length')==count
            page.locator('#space-input').evaluate('(e)=>e.remove()')
            page.evaluate('playOne=window._oldPlayOne')
            assert not errors,errors
            print('PASS native text input Space remains text input')
            browser.close()
    finally:
        srv.shutdown();srv.server_close()
if __name__=='__main__':main()
