#!/usr/bin/env python3
"""Dialog audio gap regression.

Full word card: word -> 1.5 s -> example sentence -> 2 s -> scene dialogue A/B
(1 s) -> 1.5 s -> mini dialogue A/B (1 s). Other card types unchanged.

Browser: CHROME_PATH env, else macOS Google Chrome, else Linux google-chrome /
chromium. Also runs a real-time check with stubbed (silent) audio clips.
"""
import os, shutil
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

def chrome_path():
    for cand in [os.environ.get("CHROME_PATH"),
                 "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                 shutil.which("google-chrome"), shutil.which("chromium"),
                 shutil.which("chromium-browser")]:
        if cand and os.path.exists(cand):
            return cand
    raise SystemExit("No Chrome/Chromium found; set CHROME_PATH")

FULL_CARD_GAPS=[1500,2000,1000,1500,1000]

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def main():
    srv=ThreadingHTTPServer(("127.0.0.1",0),
        partial(Quiet,directory=str(Path(__file__).resolve().parents[1])))
    Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=chrome_path(),headless=True,args=["--no-sandbox"])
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
            assert res["gaps"]==FULL_CARD_GAPS,res
            assert res["ids"]==page.evaluate("pagerState.cards[7]._fullIds")
            print("PASS full word card: word->example 1500ms, example->dialogue 2000ms, scene A-B 1000ms, scene to mini 1500ms, mini A-B 1000ms")
            # Every high-frequency word card with example + dialogues follows the same profile.
            bad=page.evaluate("""() => { var bad=[]; TOPIC_RECORDS.forEach(function(t){ t.cards.forEach(function(c){
                ensureWordScene(c); var els=c._fullEls; if(!els||els.length<3) return;
                var g=els.slice(0,-1).map(function(_,i){return wordCardGapAt(els,i,240);});
                if(g[0]!==1500||g[1]!==2000) bad.push(c._resumeKey+':'+g.join(','));
                for(var i=2;i<g.length;i++){ if(g[i]!==dialogueGapAt(els,i,240)) bad.push(c._resumeKey+'@'+i); }
              });}); return bad; }""")
            assert not bad,bad[:10]
            print("PASS all word cards: 1.5s word->example, 2s example->dialogue, dialogue gaps unchanged")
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
            assert whole["gaps"][origin:origin+5]==FULL_CARD_GAPS,whole["gaps"][origin:origin+5]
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
            real_timing(pw)
    finally:
        srv.shutdown();srv.server_close()

def real_timing(pw):
    """Play one full card with the real playChain; audio is stubbed by a
    silent 300 ms clip so measured pauses are the configured gaps."""
    srv=ThreadingHTTPServer(("127.0.0.1",0),
        partial(Quiet,directory=str(Path(__file__).resolve().parents[1])))
    Thread(target=srv.serve_forever,daemon=True).start()
    try:
        b=pw.chromium.launch(executable_path=chrome_path(),headless=True,args=["--no-sandbox"])
        page=b.new_page(viewport={"width":390,"height":844})
        page.goto("http://127.0.0.1:%s/"%srv.server_port,wait_until="domcontentloaded")
        page.evaluate("""() => {
          window._ev=[];
          playOne=function(id,done){ window._ev.push({id:id,start:performance.now()});
            setTimeout(function(){ window._ev[window._ev.length-1].end=performance.now(); done(); },300); };
          showView('words'); openTopicPager(TOPIC_RECORDS[0],'words',7);
          pagerState.cards[7]._playFull();
        }""")
        page.wait_for_timeout(9500)
        ev=page.evaluate("window._ev")
        gaps=[round(ev[i+1]["start"]-ev[i]["end"]) for i in range(len(ev)-1)]
        assert len(ev)==6,ev
        for got,want in zip(gaps,FULL_CARD_GAPS):
            assert abs(got-want)<=120,(gaps,FULL_CARD_GAPS)
        print("PASS real-time stubbed audio gaps (ms):",gaps)
        b.close()
    finally:
        srv.shutdown();srv.server_close()

if __name__=="__main__": main()
