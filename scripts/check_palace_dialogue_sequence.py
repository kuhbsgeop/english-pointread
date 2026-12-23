"""Exercise the new sequence from the real gallery and fullscreen controls."""
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from chrome_path import CHROME_PATH
from check_palace_module import Quiet, blank

ROOT=Path(__file__).resolve().parents[1]

def install_mock(page):
    page.evaluate("""() => {
      window.seqClips=[];
      window.seqFinish=null;
      playOne=(id,done)=>{window.seqClips.push(id);window.seqFinish=done;};
    }""")

def advance(page):
    count=page.evaluate("seqClips.length")
    page.evaluate("seqFinish()")
    page.wait_for_function("n=>seqClips.length>n",arg=count,timeout=4000)

def test_sequence(page, board, button):
    install_mock(page)
    # route order is topic-directory order, not spatial hotspot order.
    route=board.evaluate("""b=>{
      const data=Array.from(palaceCatalog.values()).find(d=>d.scenes.some(s=>s.id===b.dataset.scene));
      const topic=data.topic;
      const spots=[...b.querySelectorAll('.palace-spot')];
      return sortPalaceRoute(spots.map(el=>({id:el.dataset.a,el})),topic).map(r=>r.id);
    }""")
    assert len(route)>1
    button.click()
    expect(button).to_have_text("Ⅱ 暂停")
    panel=board.locator(".palace-dialogue:not([hidden])")
    expect(panel).to_have_count(1)
    word=page.evaluate("seqClips[seqClips.length-1]")
    assert word==route[0],(word,route[:2])
    assert panel.get_attribute("id").endswith("-"+word)
    rows=panel.locator(".palace-dialogue-row").count()
    assert rows>=2
    for i in range(rows):
        advance(page)
        expect(panel).to_have_count(1)
        expect(panel.locator(".palace-dialogue-row").nth(i)).to_have_class("palace-dialogue-row playing" if i!=2 else "palace-dialogue-row section-start playing")
    count=page.evaluate("seqClips.length")
    page.evaluate("seqFinish()")
    expect(panel).to_have_count(0)
    page.wait_for_function("n=>seqClips.length>n",arg=count,timeout=4000)
    expect(panel).to_have_count(1)
    next_word=page.evaluate("seqClips[seqClips.length-1]")
    assert next_word==route[1] and panel.get_attribute("id").endswith("-"+next_word)
    button.click()
    expect(panel).to_have_count(0)
    expect(button).to_have_text("▶ 对话连读")
    button.click()
    expect(panel).to_have_count(1)
    assert page.evaluate("seqClips[seqClips.length-1]")==next_word
    button.click()
    expect(panel).to_have_count(0)

def main():
    with ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(ROOT))) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f"http://127.0.0.1:{server.server_port}"
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=CHROME_PATH,headless=True)
            page=browser.new_page(viewport={"width":1366,"height":768})
            page.route("https://fonts.googleapis.com/**",lambda r:r.abort())
            errors=[]
            page.on("pageerror",lambda err:errors.append(str(err)))
            page.goto(url,wait_until="domcontentloaded",timeout=60000)
            page.click("#tab-palace")
            page.locator("#palace-directory-list button").first.click()
            board=page.locator("#palace-board")
            test_sequence(page,board,page.locator("#palace-inline-dialogue"))
            page.mouse.click(*blank(board))
            expect(page.locator("#palace-viewer")).to_be_visible()
            page.locator("#pv-bar-toggle").click()
            test_sequence(page,page.locator("#pv-board-wrap .palace:visible"),page.locator("#pv-dialogue-once"))
            page.locator("#pv-close").click()
            page.click("#tab-words")
            page.evaluate("openTopicCollection(TOPIC_RECORDS[0])")
            test_sequence(page,page.locator("#topic-palace-scenes .palace:visible"),page.locator("#topic-palace-dialogue-once"))
            assert not errors,errors
            print("PASS gallery, fullscreen, high-frequency word palace: word then all dialogue lines, close before next word, pause and resume",flush=True)
            browser.close()

if __name__=="__main__":main()
