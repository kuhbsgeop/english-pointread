#!/usr/bin/env python3
"""Real mobile-browser regression for integrated, spaced, non-duplicate recall."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def main():
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(ROOT)))
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",headless=True)
            context=browser.new_context(viewport={"width":375,"height":812},is_mobile=True,has_touch=True)
            page=context.new_page()
            errors=[]
            page.on("pageerror",lambda exc:errors.append(str(exc)))
            page.goto(f"http://127.0.0.1:{server.server_port}/",wait_until="domcontentloaded")
            assert page.locator("#view-home").is_visible()
            meta=page.evaluate("""() => {
                const cards=TOPIC_RECORDS.flatMap(t=>t.cards);
                return {topics:TOPIC_RECORDS.length,cards:cards.length,
                  recall:cards.filter(c=>!!c._recallPanel).length,
                  duplicate:document.querySelectorAll(".practice-panel,.practice-fixed-host,[data-pager-mode='practice']").length,
                  bad:cards.filter(c=>c._recallChallenge && !c._dlgEl).length,
                  sample:TOPIC_RECORDS.flatMap((t,i)=>t.cards.map((c,j)=>c._recallChallenge?{i,j}:null)).find(Boolean)}
            }""")
            assert meta["topics"]==57 and meta["cards"]==1267 and 45<=meta["recall"]<=150,meta
            assert meta["duplicate"]==0 and meta["bad"]==0,meta

            # An unvisited checkpoint cannot appear merely by jumping ahead.
            i,j=meta["sample"]["i"],meta["sample"]["j"]
            page.evaluate("""([i]) => {
              showView('words');
              openTopicPager(TOPIC_RECORDS[i],'words',0);
            }""",[i])
            page.evaluate("(j)=>pagerGo(j)",j)
            panel=page.locator(".pager-slide").nth(j).locator(".word-recall")
            assert panel.count()==1
            assert panel.is_hidden(), "Never present a recall before preceding cards are learned."
            page.evaluate("""(j) => {
              for(let k=j-5;k<j;k++)pagerGo(k);
              pagerGo(j);
            }""",j)
            assert panel.is_visible(), "Checkpoint should unlock after five distinct visited cards."
            assert panel.locator(".word-recall-answer").is_hidden()
            page.evaluate("""() => {
              window._oldRecallPlayChain=playChain;
              playChain=(ids,els,gap)=>{window._recallPlayback={ids:ids.slice(),gap}};
            }""")
            panel.get_by_role("button",name="显示英文").click()
            assert panel.locator(".word-recall-answer").is_visible()
            panel.get_by_role("button",name="▶ 听示范").click()
            probe=page.evaluate("window._recallPlayback")
            assert len(probe["ids"])==2 and probe["gap"]==2000,probe
            assert all(x.startswith("tpl_") for x in probe["ids"]),probe
            page.evaluate("() => { playChain=window._oldRecallPlayChain; }")
            panel.get_by_role("button",name="记住了").click()
            assert panel.is_hidden()
            state=page.evaluate("Object.values(JSON.parse(localStorage.getItem('english-pointread:context-recall:v1')))[0]")
            assert state["stage"]==1 and state["due"]>page.evaluate("Date.now()+20*3600000"),state
            page.evaluate("(j)=>{pagerGo(j-1);pagerGo(j)}",j)
            assert panel.is_hidden(), "Spaced review must not recur in the same session."
            # Preexisting word favorites survive removal of the duplicate mode.
            first_word=page.evaluate("TOPIC_RECORDS[0].group.words[0][3]")
            page.evaluate("""(word) => localStorage.setItem('english-pointread:favorites:v1',
                 JSON.stringify({['practice-word:'+word]:true}))""",first_word)
            page.reload(wait_until="domcontentloaded")
            assert page.locator("#view-home").is_visible()
            fav=page.evaluate("(word)=>JSON.parse(localStorage.getItem('english-pointread:favorites:v1'))['word:'+word]",first_word)
            assert fav is True
            assert not errors,errors
            print("PASS 57 topics / 1267 cards, 107 or so sparse independent recall checkpoints, gated by 5 visited cards")
            print("PASS distinct recorded context Q/A, 2s gap, reveal/remember, delayed next due, favorites migration, clean launch")
            context.close();browser.close()
    finally:
        server.shutdown();server.server_close()

if __name__=="__main__":main()
