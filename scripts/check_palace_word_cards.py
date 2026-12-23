"""Check movable word cards in the shared memory-palace renderer."""
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import sys

from playwright.sync_api import sync_playwright
from chrome_path import CHROME_PATH
from check_palace_module import Quiet, blank, touch

ROOT = Path(__file__).resolve().parents[1]


def check_geometry(page):
    # Check the actual hit target as well as the visible label. Dialogue triggers
    # and dots are separate click targets even when a card is very small.
    page.route("**/assets/scenes/**", lambda route: route.abort())
    result = page.evaluate("""() => {
      let count = 0, images = new Set(), errors = [];
      for (const group of palaceCatalog.values()) for (const [i,scene] of group.scenes.entries()) {
        const board = buildPalaceBoard(scene,i,()=>{},[],group.topic,"check");
        images.add(scene.bgImage);
        if (!board.querySelector('img').src.includes(scene.bgImage)) throw Error(scene.id);
        board.style.cssText='position:fixed;left:0;top:0;z-index:11000';
        document.body.append(board);
        const cards = [...board.querySelectorAll('.palace-card')];
        count += cards.length;
        for(const width of [320,390,1280]){
          const height = width*9/16;
          board.style.width = width+'px';
          board.style.height = height+'px';
          sizePalaceBoard(board,width);
          board._positionDialogue();
          const rects = cards.map(c=>c.getBoundingClientRect());
          cards.forEach((c,j)=>{
            const r=rects[j], h=scene.hotspots[j];
            const fail=k=>errors.push([width,scene.id,h.word,k]);
            if(Math.abs(r.width-width*h.card.w*.013)>.1 || Math.abs(r.height-height*h.card.h*.013)>.1) fail("size");
            if(r.left<0 || r.top<0 || r.right>width+.1 || r.bottom>height+.1) fail("outside");
            if(rects.slice(0,j).some(q=>Math.min(q.right,r.right)>Math.max(q.left,r.left)+1 &&
                 Math.min(q.bottom,r.bottom)>Math.max(q.top,r.top)+1)) fail("overlap");
            for(const t of c.querySelectorAll('text')){
              const b=t.getBBox();
              if (b.x+b.width>t.ownerSVGElement.viewBox.baseVal.width || b.y+b.height>101 || b.y< -1) fail("text");
            }
            if(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)!==c) fail("card");
            if(!c.parentNode.contains(document.elementFromPoint(h.x*width/100,h.y*height/100))) fail("dot");
          });
        }
        board.remove();
      }
      return [count,images.size,errors.length,errors.slice(0,12)];
    }""")
    page.unroute("**/assets/scenes/**")
    assert result == [1675, 92, 0, []], result
    print("PASS 92 plates and 1675 word cards at 320, 390 and 1280px")


def open_board(page, url):
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    page.click("#tab-palace")
    page.locator("#palace-directory-list button").first.click()
    board = page.locator("#palace-board")
    board.locator("img").evaluate("img=>img.decode()")
    page.evaluate("() => {window.heard=[]; playClip=id=>heard.push(id)}")
    return board


def drag(page, card, dx, dy):
    box = card.bounding_box()
    x = box["x"] + box["width"]/2
    y = box["y"] + box["height"]/2
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x+dx, y+dy, steps=5)
    page.mouse.up()


def check_mouse(page, url):
    board = open_board(page, url)
    card = board.locator(".palace-card").first
    lock = page.locator("#palace-images .palace-card-lock")
    assert "卡片" in lock.inner_text() and lock.get_attribute("aria-pressed") == "false"
    old = card.bounding_box()
    drag(page, card, 20, -20)
    assert card.bounding_box() == old
    lock.click()
    assert board.locator(".palace-dialogue-lock").get_attribute("aria-pressed") == "false"
    page.evaluate("heard.length=0")
    trigger = board.locator(".palace-dialogue-trigger").first
    x = trigger.bounding_box()["x"]
    drag(page, card, 112, -42)
    moved = card.bounding_box()
    assert abs(moved["x"] - old["x"] - 112) < 1
    assert abs(trigger.bounding_box()["x"] - x - 112) < 1
    assert page.evaluate("heard") == []
    card.click()
    assert page.evaluate("heard") == ["w_i"]
    lock.click()
    drag(page, card, 15, 15)
    assert card.bounding_box() == moved
    page.reload(wait_until="domcontentloaded")
    page.click("#tab-palace")
    page.locator("#palace-directory-list button").first.click()
    assert abs(card.bounding_box()["x"] - moved["x"]) < 1
    lock.click()
    drag(page, card, -600, -600)
    r = card.bounding_box()
    bounds = board.bounding_box()
    assert r["x"] >= bounds["x"] and r["y"] >= bounds["y"]
    print("PASS lock, independent dialogue controls, move, click, reload and boundary")


def check_touch(browser, url):
    phone = browser.new_context(viewport={"width":390,"height":844}, is_mobile=True, has_touch=True)
    page = phone.new_page()
    board = open_board(page, url)
    page.locator("#palace-images .palace-card-lock").tap()
    page.touchscreen.tap(*blank(board))
    page.wait_for_selector("#palace-viewer.pv-rotated")
    assert page.locator("#pv-bar .palace-card-lock").get_attribute("aria-pressed")=="true"
    page.tap("#pv-zoom-in")
    item = page.locator("#pv-board-wrap .palace-card").first
    r = item.bounding_box()
    x, y = r["x"]+r["width"]/2, r["y"]+r["height"]/2
    touch(phone.new_cdp_session(page), [(x,y)], [(x+35,y+80)])
    moved = item.bounding_box()
    assert abs(moved["x"]-r["x"]-35)<2 and abs(moved["y"]-r["y"]-80)<2, (r,moved)
    assert page.evaluate("heard")==[]
    item_style = item.get_attribute("style")
    page.tap("#pv-close")
    assert board.locator(".palace-card").first.get_attribute("style")==item_style
    phone.close()
    print("PASS rotated touch drag while zoomed, no swipe or audio")


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1",0), partial(Quiet, directory=str(ROOT))) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        url = sys.argv[1] if len(sys.argv)>1 else f"http://127.0.0.1:{server.server_port}/"
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=CHROME_PATH,headless=True,
                args=["--host-resolver-rules=MAP fonts.googleapis.com ~NOTFOUND, MAP fonts.gstatic.com ~NOTFOUND"])
            page = browser.new_page(viewport={"width":1440,"height":940})
            if len(sys.argv)==1:
                page.goto(url,wait_until="domcontentloaded")
                check_geometry(page)
            check_mouse(page,url)
            check_touch(browser,url)
            browser.close()
        server.shutdown()
