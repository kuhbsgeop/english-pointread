#!/usr/bin/env python3
"""Verify a second tap on the same card's blank space stops instead of restarting."""
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def main():
    root=Path(__file__).resolve().parents[1]
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
    Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True)
            page=b.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(f'http://127.0.0.1:{srv.server_port}/',wait_until='domcontentloaded')
            assert page.locator('#view-home').is_visible()
            # Use the actual player state/token while intercepting only the audio source.
            page.evaluate("""() => {
              window._originalPlayOne=playOne;
              window._audioProbe=[];
              playOne=(id,onDone)=>{window._audioProbe.push(id);};
            }""")
            def toggle_check(mode):
                if mode=='words':
                    page.evaluate("()=>{showView('words');openTopicPager(TOPIC_RECORDS[0],'words',0);}")
                    blank=page.locator('.pager-slide').first.locator('.word-card .word-top')
                elif mode=='phonics':
                    page.evaluate("()=>{showView('phonics');openPager('自然拼读',ALL_PH_CARDS,0,'phonics');}")
                    blank=page.locator('.pager-slide').first.locator('.ph-card .ph-tip')
                else:
                    page.evaluate("()=>{showView('patterns');openPager(PATTERN_TOPICS[0].group.name,PATTERN_TOPICS[0].cards,0,'patterns',PATTERN_TOPICS[0]);}")
                    blank=page.locator('.pager-slide').first.locator('.pattern-card')
                if mode=='patterns':
                    blank.click(position={'x':15,'y':18})
                else:
                    blank.click(position={'x':14,'y':14})
                start=page.evaluate("""() => ({token:playToken,playing:!!blankCardPlayback,
                     owned:blankCardPlayback?.card===pagerState.cards[pagerState.idx],
                     ids:window._audioProbe.slice()})""")
                assert start['playing'] and start['owned'] and len(start['ids'])>=1,(mode,start)
                # clicking again stops everything and doesn't enqueue any new audio.
                if mode=='patterns':blank.click(position={'x':15,'y':18})
                else:blank.click(position={'x':14,'y':14})
                stopped=page.evaluate("""() => ({token:playToken,playing:!!blankCardPlayback,
                         ids:window._audioProbe.slice()})""")
                assert stopped['token']==start['token']+1 and not stopped['playing'] and stopped['ids']==start['ids'],(mode,start,stopped)
                if mode=='patterns':blank.click(position={'x':15,'y':18})
                else:blank.click(position={'x':14,'y':14})
                restarted=page.evaluate("""() => ({token:playToken,playing:!!blankCardPlayback,
                         count:window._audioProbe.length})""")
                assert restarted['playing'] and restarted['count']==len(start['ids'])+1,(mode,restarted)
                # A single sentence/phoneme tap takes ownership away from blank playback.
                if mode=='patterns':page.locator('.pager-slide').first.locator('.pattern-row').first.click()
                elif mode=='phonics':page.locator('.pager-slide').first.locator('.ph-plays').click()
                else:page.locator('.pager-slide').first.locator('.word-line').click()
                assert not page.evaluate('!!blankCardPlayback'),mode
                # Tapping space after individual playback starts a NEW full-card read.
                if mode=='patterns':blank.click(position={'x':15,'y':18})
                else:blank.click(position={'x':14,'y':14})
                assert page.evaluate('!!blankCardPlayback'),mode
                # Tapping slide whitespace also stops the active card, without double events.
                page.locator('.pager-slide').first.click(position={'x':3,'y':4})
                assert not page.evaluate('!!blankCardPlayback'),mode
                page.evaluate('closePager()')
                print('PASS',mode,'blank tap plays, second stops, third restarts; single clip changes ownership; slide whitespace stops')
            for mode in ('words','phonics','patterns'):toggle_check(mode)
            assert not errors,errors
            page.evaluate('playOne=window._originalPlayOne')
            b.close()
    finally:
        srv.shutdown();srv.server_close()

if __name__=='__main__':main()
