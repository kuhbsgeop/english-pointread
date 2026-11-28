#!/usr/bin/env python3
"""Per-word replacement dialogues: browser regression with original recordings."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from chrome_path import CHROME_PATH

ROOT = Path(__file__).resolve().parents[1]
CHROME = CHROME_PATH

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass

def main():
    srv=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(ROOT)))
    Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=CHROME,headless=True)
            ctx=browser.new_context(viewport={"width":375,"height":812},is_mobile=True,has_touch=True)
            page=ctx.new_page()
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{srv.server_port}/",wait_until="domcontentloaded")
            assert page.locator("#view-home").is_visible()
            all_topics=page.evaluate("""() => TOPIC_RECORDS.map(t=>({
                n:t.group.words.length,
                sub:!t.noSubstitution,
                p:t.practice ? t.practice.deck.length : null,
                ids:t.practice ? t.practice.deck.map(x=>x.wordId) : [],
                words:t.group.words.map(x=>x[3])
              }))""")
            assert len(all_topics)==74
            assert sum(t["n"] for t in all_topics)==1675
            assert all((t["sub"] and t["p"]==t["n"] and t["ids"]==t["words"]) or
                       (not t["sub"] and t["p"] is None) for t in all_topics)
            assert page.locator(".practice-auto-words,.practice-auto-qa").count()==0
            assert page.locator(".topic-section .practice-panel").count()==0

            page.locator("#tab-words").click()
            page.locator(".topic-link").first.click()
            page.locator(".topic-link").count()
            page.locator(".word-thumb").first.click()
            assert page.locator("#pager").is_visible()
            assert page.evaluate("pagerState.mode")=="words"
            page.locator('[data-pager-mode="practice"]').click()
            assert page.evaluate("pagerState.mode")=="practice"
            assert page.locator(".pager-slide").count()==1
            assert page.locator(".pager-slide").first.locator(".practice-speaking-line").count()>=2
            first=page.locator(".pager-slide").first
            assert first.locator(".word-practice-card").get_attribute("data-practice-word")==all_topics[0]["words"][0]
            assert page.evaluate("getComputedStyle(pagerTrack).transform") in ("matrix(1, 0, 0, 1, 0, 0)","none")
            assert not first.locator(".practice-auto-words,.practice-auto-qa").count()

            # Capture the real player call without waiting for sound to finish.
            page.evaluate("""() => {
                window._oldPlayChain=playChain;
                window._oldPlayClip=playClip;
                window._probe=[];
                playChain=(ids,els,gap,opts)=>window._probe.push({type:'chain',ids:[...ids],gap,loop:!!opts?.loop});
                playClip=(id,el)=>window._probe.push({type:'clip',id});
            }""")
            first.locator(".word-practice-card").click(position={"x":17,"y":34})
            probe=page.evaluate("window._probe.at(-1)")
            assert probe["type"]=="chain" and len(probe["ids"])>=2 and probe["gap"]==2000,probe

            # Sentence buttons replay only that sentence and don't bubble up.
            first.locator(".practice-speaking-line").first.click()
            probe=page.evaluate("window._probe.at(-1)")
            assert probe["type"]=="clip",probe

            page.locator('[data-pager-mode="words"]').click()
            page.evaluate("pagerGo(2)")
            page.locator('[data-pager-mode="practice"]').click()
            assert page.evaluate("pagerState.idx")==0
            assert page.evaluate("pagerState.cards.length")==1
            assert page.evaluate("pagerState.topic.practice.getIndex()")==2
            third=page.locator(".pager-slide").first
            assert third.locator(".word-practice-card").get_attribute("data-practice-word")==all_topics[0]["words"][2]
            page.evaluate("pagerState.topic.practice.select(3)")
            assert page.evaluate("pagerState.idx")==0
            assert page.evaluate("pagerState.topic.practice.getIndex()")==3
            assert page.locator(".pager-slide").first.locator(".word-practice-card").get_attribute("data-practice-word")==all_topics[0]["words"][3]
            # Real touch/pointer swipes must replace the WORD inside one fixed
            # card. The pager track must not translate to the next slide.
            page.evaluate("""() => {
              const v=document.querySelector('#pager-view'), x=220,y=360;
              v.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,pointerId:93,pointerType:'touch',clientX:x,clientY:y}));
              v.dispatchEvent(new PointerEvent('pointermove',{bubbles:true,pointerId:93,pointerType:'touch',clientX:x-135,clientY:y+2}));
              v.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,pointerId:93,pointerType:'touch',clientX:x-135,clientY:y+2}));
            }""")
            assert page.evaluate("pagerState.topic.practice.getIndex()")==4
            assert page.locator(".pager-slide").count()==1
            assert page.locator(".pager-slide").first.locator(".word-practice-card").get_attribute("data-practice-word")==all_topics[0]["words"][4]
            assert page.evaluate("pagerTrack.style.transform")=="translateX(0%)"
            page.keyboard.press("ArrowLeft")
            assert page.evaluate("pagerState.topic.practice.getIndex()")==3

            # Topic-wide player contains every recorded question and response,
            # with 2-second spacing, and no shared-panel state.
            page.evaluate("playEntireTopic(false)")
            probe=page.evaluate("window._probe.at(-1)")
            assert probe["type"]=="chain" and probe["gap"]==2000 and len(probe["ids"])>=2*all_topics[0]["n"],probe
            assert len(probe["ids"])>=2*all_topics[0]["n"]
            page.evaluate("playChain=window._oldPlayChain;playClip=window._oldPlayClip;")
            assert not errors, errors
            print("PASS 1675 distinct word expressions; ONE fixed card; horizontal swipe swaps words; blank reads all dialogue with 2s; single tap")
            ctx.close();browser.close()
    finally:
        srv.shutdown();srv.server_close()

if __name__=="__main__":main()
