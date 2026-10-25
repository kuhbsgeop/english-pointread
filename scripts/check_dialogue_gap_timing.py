#!/usr/bin/env python3
"""Dialog audio gap regression: 1 second A/B turns; 1.5 seconds scene-to-mini."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def main():
    srv=ThreadingHTTPServer(("127.0.0.1",0),
        partial(Quiet,directory=str(Path(__file__).resolve().parents[1])))
    Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",headless=True)
            page=b.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            errors=[];page.on("pageerror",lambda err:errors.append(str(err)))
            page.goto("http://127.0.0.1:%s/"%srv.server_port,wait_until="domcontentloaded")
            page.evaluate("""() => {
              window._realPlayChain=playChain;
              window._gapCalls=[];
              playChain=function(ids,els,gap,opts) {
                blankCardPlayback=null;
                playToken++;
                window._gapCalls.push({
                  ids:ids.slice(),gap:gap,
                  gaps:ids.slice(0,-1).map((_,i)=>opts?.gapAfter?opts.gapAfter(i):gap),
                  loop:!!opts?.loop
                });
              };
            }""")
            page.evaluate("()=>{showView('words');openTopicPager(TOPIC_RECORDS[0],'words',7);}")
            card=page.locator('.pager-slide').nth(7).locator('.word-card')
            assert card.locator('.review-dialogue').count()==1
            assert card.locator('.card-dlg').count()==2
            # Word + example + scene A/B + mini A/B, in exactly the audio order
            # shown visually on the user-provided screenshot.
            page.evaluate("toggleBlankCardPlayback(pagerState.cards[7])")
            res=page.evaluate("window._gapCalls.at(-1)")
            assert len(res["ids"])==6,res
            assert res["gaps"]==[240,240,1000,1500,1000],res
            assert res["ids"]==page.evaluate("pagerState.cards[7]._fullIds")
            print("PASS full word card: word/example 240ms, scene A-B 1000ms, scene to mini 1500ms, mini A-B 1000ms")
            # Clicking either dialogue heading plays just that dialogue, with 1s between lines.
            card.locator('.review-dialogue .cd-title').click()
            scene=page.evaluate("window._gapCalls.at(-1)")
            assert len(scene["ids"])==2 and scene["gaps"]==[1000],scene
            card.locator('.card-dlg:not(.review-dialogue) .cd-title').click()
            mini=page.evaluate("window._gapCalls.at(-1)")
            assert len(mini["ids"])==2 and mini["gaps"]==[1000],mini
            print("PASS individual scene and mini-dialogue playbacks have 1s A/B pause")
            # Full-topic reading includes exactly the same intra-card pauses.
            page.evaluate('playEntireTopic(false)')
            whole=page.evaluate("window._gapCalls.at(-1)")
            origin=page.evaluate("""() => pagerState.cards.slice(0,7)
              .reduce((total,c)=>total+c._fullIds.length,0)""")
            assert whole["gaps"][origin+2]==1000,whole["gaps"][origin:origin+5]
            assert whole["gaps"][origin+3]==1500
            assert whole["gaps"][origin+4]==1000
            print("PASS full-topic playback preserves 1s/1.5s dialogue boundaries")
            # Key Space and card blank play are the same full-card gap profile.
            page.evaluate("pagerEl.focus()")
            page.keyboard.press("Space")
            space=page.evaluate("window._gapCalls.at(-1)")
            assert space["gaps"]==res["gaps"]
            page.evaluate("closePager()")
            page.evaluate("()=>{showView('phonics');openPager('自然拼读',ALL_PH_CARDS,0,'phonics');}")
            page.evaluate("toggleBlankCardPlayback(pagerState.cards[0])")
            ph=page.evaluate("window._gapCalls.at(-1)")
            assert 1000 in ph["gaps"],ph
            print("PASS phonics dialogue uses same 1s gap")
            page.evaluate("closePager()")
            page.evaluate("()=>{showView('patterns');openPager(PATTERN_TOPICS[0].group.name,PATTERN_TOPICS[0].cards,0,'patterns',PATTERN_TOPICS[0]);}")
            page.evaluate("toggleBlankCardPlayback(pagerState.cards[0])")
            patt=page.evaluate("window._gapCalls.at(-1)")
            assert patt["gaps"]==[2000,2000],patt
            print("PASS non-dialogue pattern variant pauses unchanged at 2s")
            assert not errors,errors
            b.close()
    finally:
        srv.shutdown();srv.server_close()

if __name__=="__main__": main()
