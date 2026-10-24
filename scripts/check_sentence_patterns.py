#!/usr/bin/env python3
"""Mobile smoke + semantic regression for English sentence patterns."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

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
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
            page.locator("#entry-patterns").click()
            assert page.locator("#view-patterns").is_visible()
            assert page.locator(".pattern-filter button").count() == 5
            assert page.locator(".pattern-card").count() == 10
            assert page.locator(".pattern-row").count() == 30
            first=page.locator(".pattern-row").first
            assert "Could you help me with this form?" in first.inner_text()
            assert first.locator(".focus-term").inner_text()=="this form"
            with page.expect_request(lambda request: request.url.endswith("/sp00_0.m4a"), timeout=10000):
                first.click()
            assert page.evaluate("audioUrl('sp00_0')").endswith("/sentence_patterns/sp00_0.m4a")
            page.locator(".pattern-review").first.click()
            assert "已练习 1" in page.locator("#pattern-progress").inner_text()
            due=page.evaluate("JSON.parse(localStorage.getItem('english-pointread:pattern-review:v1'))['sp00'].due")
            assert due > 0
            page.reload(wait_until="domcontentloaded")
            assert page.locator("#view-home").is_visible()
            page.locator("#tab-patterns").click()
            assert "已练习 1" in page.locator("#pattern-progress").inner_text()
            page.locator(".pattern-filter button").nth(4).click()
            assert page.locator(".pattern-card").count()==10
            assert "I'd like to talk about" in page.locator(".pattern-card h3").first.inner_text()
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
            print("PASS 50 patterns x 3; 5 mobile groups; TTS clip; review saved; spaced recap; no repeated friend samples")
            context.close();browser.close()
    finally:
        server.shutdown();server.server_close()

if __name__=="__main__":main()
