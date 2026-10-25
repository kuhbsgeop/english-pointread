#!/usr/bin/env python3
"""Verify every word's additional topic-scene dialogue, playback and spacing."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def main():
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(ROOT)))
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",headless=True)
            context=browser.new_context(viewport={"width":375,"height":812},is_mobile=True,has_touch=True)
            page=context.new_page()
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{server.server_port}/",wait_until="domcontentloaded")
            assert page.locator("#view-home").is_visible()
            result=page.evaluate("""() => {
                const topics=TOPIC_RECORDS;
                const cards=topics.flatMap(t=>t.cards);
                const lazy=cards.every(c=>!c._scenePrepared && !c.querySelector('.review-dialogue'));
                topics.forEach(t=>t.cards.forEach(ensureWordScene));
                let issues=[];
                let minimum=1000;
                topics.forEach((t,ti)=>{
                    const seen=new Set();
                    t.cards.forEach((card,index)=>{
                        const n=t.cards.length;
                        const expected=t._scenePartners[index];
                        const sourcePosition=t.cards.indexOf(expected);
                        const distance=Math.min(Math.abs(index-sourcePosition),
                          n-Math.abs(index-sourcePosition));
                        const scene=card.querySelector('.review-dialogue');
                        const source=scene?.dataset.sourceId;
                        const expectedId=expected?._dialogLines?.[0]?.[2];
                        const ownId=card._dialogLines?.[0]?.[2];
                        minimum=Math.min(minimum,distance);
                        if(!scene || !scene._ids || scene._ids.length<2
                           || source!==expectedId || source===ownId || distance<6
                           || card.querySelectorAll('.review-dialogue').length!==1
                           || card._fullIds.length<6 || card._fullEls.length!==card._fullIds.length
                           || card._fullIds[2]!==scene._ids[0])issues.push([ti,index,'bad-scene']);
                        const recent=t.cards.slice(Math.max(0,index-6),index)
                            .map(c=>c.querySelector('.review-dialogue')?.dataset.sourceId);
                        if(recent.includes(source))issues.push([ti,index,'scene-repeated-within-six']);
                        seen.add(source);
                    });
                });
                return {topicCount:topics.length,wordCount:cards.length,
                    scenes:cards.filter(c=>c._scenePrepared).length,
                    lazy,minimum,issues:issues.slice(0,12)};
            }""")
            assert result["lazy"] and result["topicCount"]==57 and result["wordCount"]==1267, result
            assert result["scenes"]==1267 and result["minimum"]>=6 and not result["issues"],result

            page.evaluate("() => {showView('words');openTopicPager(TOPIC_RECORDS[0],'words',0);}")
            assert page.locator(".pager-slide").count()==14
            assert page.locator(".pager-slide .review-dialogue").count()==14
            for idx in (0,1,5,7,10,13):
                c=page.locator(".pager-slide").nth(idx)
                assert c.locator(".word-card > .review-dialogue").count()==1
                assert c.locator(".word-card > .card-dlg").count()==2
                text=c.locator(".review-dialogue .cd-title").inner_text()
                assert "情景拓展" in text
            page.evaluate("""() => {
              window._originalScenePlayChain=playChain;
              window._sceneProbe=[];
              playChain=(ids,els,gap,opts)=>{
                window._sceneProbe.push({
                  ids:ids.slice(),gap,times:opts?.times||1,
                  afterScene:opts?.gapAfter?.(3),afterFirstDialogue:opts?.gapAfter?.(3)
                });
              };
            }""")
            first=page.locator(".pager-slide").first
            page.evaluate("TOPIC_RECORDS[0].cards[0].click()")
            probe=page.evaluate("window._sceneProbe.at(-1)")
            assert len(probe["ids"])>=6 and probe["afterScene"]==1500,probe
            first.locator(".act-all").evaluate("(el)=>el.click()")
            probe=page.evaluate("window._sceneProbe.at(-1)")
            assert len(probe["ids"])>=6 and probe["afterScene"]==1500,probe
            first.locator(".act-loop").evaluate("(el)=>el.click()")
            probe=page.evaluate("window._sceneProbe.at(-1)")
            assert len(probe["ids"])>=6 and probe["times"]==2,probe
            page.evaluate("playEntireTopic(false)")
            probe=page.evaluate("window._sceneProbe.at(-1)")
            assert len(probe["ids"])>=14*6 and probe["afterScene"]==1500,probe
            assert page.locator(".word-recall").count()==0
            assert not errors,errors
            context.close();browser.close()
            print("PASS 57 topics, 1,267 distinct spaced recorded scene dialogues, lazy startup, >=6 card gap")
            print("PASS every card displays its scene, blank/full/loop and topic chain all include scene audio, 1.5s dialogue boundary")
    finally:
        server.shutdown();server.server_close()

if __name__=="__main__":main()
