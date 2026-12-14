#!/usr/bin/env python3
"""Mobile smoke + semantic regression for English sentence patterns."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from chrome_path import CHROME_PATH

ROOT = Path(__file__).resolve().parents[1]
CHROME = CHROME_PATH

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass

def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=CHROME, headless=True)
            context = browser.new_context(viewport={"width":375,"height":812},is_mobile=True,has_touch=True)
            page = context.new_page()
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{server.server_port}/",wait_until="domcontentloaded")
            assert page.locator("#view-home").is_visible()
            assert page.locator("#entry-patterns").is_visible()
            assert page.evaluate("window.SENTENCE_PATTERNS.groups.reduce((n,g)=>n+g.patterns.length,0)") == 50
            assert page.evaluate("window.SENTENCE_PATTERNS.groups.every(g=>g.patterns.every(p=>p.choices.length===3))")
            focus_counts = page.evaluate("""() => {
              const items=window.SENTENCE_PATTERNS.groups.flatMap(g=>g.patterns);
              const phrases=items.flatMap((p,i)=>p.choices.map(c=>({index:i,term:c[0].toLowerCase()})));
              const close=[];
              for(let a=0;a<phrases.length;a++) for(let b=a+1;b<phrases.length;b++){
                if(phrases[a].term===phrases[b].term && Math.abs(phrases[a].index-phrases[b].index)<6)
                  close.push(phrases[a].term);
              }
              return {total:phrases.length,unique:new Set(phrases.map(x=>x.term)).size,close};
            }""")
            assert focus_counts["total"] == 150
            assert not focus_counts["close"], focus_counts
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
            page.locator("#entry-patterns").click()
            assert page.locator("#view-patterns").is_visible()
            icon = page.locator("#tab-patterns").evaluate(
                "(el) => getComputedStyle(el,'::before').webkitMaskImage"
            )
            assert icon not in ("none", "", None), "bottom nav must show chat-line icon, not solid square"
            assert page.locator("#pattern-directory,.pattern-topic-entry").count()==0
            assert page.is_visible("#phrase-cards") and not page.is_visible("#pager")
            # Legacy cards remain usable via existing favorites, not a new directory.
            page.evaluate("() => {const t=PATTERN_TOPICS[0];openPager(t.group.name,t.cards,0,'patterns',t)}")
            assert page.locator("#pager").is_visible()
            assert page.locator(".pager-slide").count() == 10
            assert page.locator(".pager-slide .pattern-row").count() == 30
            first = page.locator(".pager-slide").first
            assert first.locator(".pattern-row").count() == 3
            assert "Could you help me with my visa application?" in first.locator(".pattern-row").first.inner_text()
            assert first.locator(".focus-term").first.inner_text() == "my visa application"
            assert first.locator("h3").count() == 0
            assert first.locator(".pattern-grammar").count() == 0
            assert first.locator(".favorite-star").is_visible()
            assert first.locator("#pager-topic-loop").is_visible()
            assert page.locator(".pattern-review").count() == 0
            assert page.locator("#pattern-progress").count() == 0
            with page.expect_request(lambda request: request.url.split("?", 1)[0].endswith("/sp00_0.m4a"), timeout=10000):
                first.locator(".pattern-row").first.click()
            assert page.evaluate("audioUrl('sp00_0')").split("?", 1)[0].endswith("/sentence_patterns_v2/sp00_0.m4a")
            first.locator(".favorite-star").click()
            assert page.evaluate("JSON.parse(localStorage.getItem('english-pointread:favorites:v1'))['pattern:sp00']") is True

            # Verify the production player is called with exactly 2s between
            # every replacement and every card in a looping topic.
            page.evaluate("""() => {
              window._originalPatternPlayChain = playChain;
              playChain = function(ids, els, gap, options) {
                window._patternAudioProbe = {ids:ids.slice(),gap:gap,
                  nextGap:options.gapAfter ? options.gapAfter(0) : gap,
                  loop:!!options.loop};
              };
            }""")
            first.locator(".pattern-card").click(position={"x":18,"y":32})
            probe=page.evaluate("window._patternAudioProbe")
            assert probe["gap"]==2000 and len(probe["ids"])==3, probe
            first.locator("#pager-topic-loop").click()
            probe=page.evaluate("window._patternAudioProbe")
            assert probe["loop"] and probe["gap"]==2000 and probe["nextGap"]==2000 and len(probe["ids"])==30,probe
            page.evaluate("playChain = window._originalPatternPlayChain; stopPlayback();")
            page.evaluate("markPatternStudied('sp00')")
            assert page.evaluate("JSON.parse(localStorage.getItem('english-pointread:pattern-review:v1')).sp00.stage") == 1
            page.evaluate("markPatternStudied('sp00')")
            assert page.evaluate("JSON.parse(localStorage.getItem('english-pointread:pattern-review:v1')).sp00.stage") == 1
            page.evaluate("pagerGo(1)")
            assert page.locator(".pager-slide").nth(1).locator("#pager-topic-loop").is_visible()
            page.locator("#pager-close").click()
            assert page.locator("#view-patterns").is_visible()
            page.reload(wait_until="domcontentloaded")
            assert page.locator("#view-home").is_visible()
            page.locator("#tab-patterns").click()
            assert page.inner_text("#tab-patterns")=="高频短语"
            page.click("#tab-flashcards")
            page.click("#entry-favorites")
            page.locator("#favorites-list button").first.click()
            assert page.locator(".pager-slide").count()==1
            assert "my visa application" in page.locator(".pager-slide .pattern-row").first.inner_text()
            page.click("#pager-close")
            page.evaluate("() => {const t=PATTERN_TOPICS[4];openPager(t.group.name,t.cards,0,'patterns',t)}")
            assert page.locator(".pager-slide").count()==10
            assert "I'd like to talk about" in page.locator(".pager-slide .pattern-card .pattern-row").first.inner_text()
            result=page.evaluate("""() => {
               const topic=TOPIC_RECORDS[0];
               const occurrences=topic.cards.map((c,i)=>c.querySelector('.review-dialogue')?i:null).filter(i=>i!==null);
               const friendExamples=['he','she','man','woman'].map(k=>WORD_DIALOGUES[k][1][0]);
               return {pages:topic.cards.length,positions:occurrences,friendExamples};
            }""")
            assert all(n % 5 == 0 for n in result["positions"]),result
            assert len(result["positions"]) <= (result["pages"]+4)//5,result
            assert len(set(result["friendExamples"])) == 4,result
            assert all('friend' not in x.lower() for x in result["friendExamples"]),result
            assert not errors,errors
            print("PASS phrase tab and legacy favorites; 50 x 3 swipe cards; star; whole-topic loop; 2s intervals; memory spacing; no nearby friend")
            context.close();browser.close()
    finally:
        server.shutdown();server.server_close()

if __name__=="__main__":main()
