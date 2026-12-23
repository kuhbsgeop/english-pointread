"""Regression: locked startup, dialogue contrast and proportional resize."""
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from chrome_path import CHROME_PATH
from check_palace_module import Quiet

ROOT = Path(__file__).resolve().parents[1]
LAYOUT_KEY = "english_palace_dialogue_layout_v1"


def metrics(panel):
    return panel.evaluate("""p => {
      const en = getComputedStyle(p.querySelector('.palace-dialogue-en'));
      const zh = getComputedStyle(p.querySelector('.palace-dialogue-zh'));
      return {base:parseFloat(getComputedStyle(p).fontSize),
        en:parseFloat(en.fontSize), zh:parseFloat(zh.fontSize),
        color:zh.color, opacity:zh.opacity, weight:parseInt(zh.fontWeight),
        width:p.offsetWidth,height:p.offsetHeight};
    }""")


def assert_style(m):
    assert abs(m["en"]/m["base"] - 1.3) < .01, m
    assert m["color"] == "rgb(16, 28, 21)", m
    assert m["opacity"] == "1" and m["weight"] >= 650, m


def assert_fit(panel):
    m=panel.evaluate("""p => {
      const body=p.querySelector('.palace-dialogue-body'), s=getComputedStyle(p);
      return {overflow:getComputedStyle(body).overflowY,
        body:body.offsetHeight,
        room:p.clientHeight-parseFloat(s.paddingTop)-parseFloat(s.paddingBottom),
        scroll:p.scrollHeight, box:p.clientHeight,
        rows:body.querySelectorAll('.palace-dialogue-row').length};
    }""")
    assert m["rows"]>=2 and m["overflow"]=="visible" and m["body"]<=m["room"]+1 and m["scroll"]<=m["box"]+1,m

def open_gallery(page):
    page.click("#tab-palace")
    page.locator("#palace-directory-list button").first.click()
    return page.locator("#palace-board"), page.locator("#palace-images .palace-dialogue-lock")


def assert_frontmost(board, panel):
    # Force overlap in the test: automatic placement normally keeps cards apart.
    result = panel.evaluate("""p => {
      const b = p.closest('.palace'), rect = b.getBoundingClientRect();
      const s = getComputedStyle(p), original = p.style.cssText, parent = p.parentNode;
      const next = p.nextSibling;
      const result = {background:s.backgroundColor, blur:s.backdropFilter, covered:[]};
      try {
        if (p.parentNode !== b) b.appendChild(p);
        for (const selector of ['.palace-dot','.palace-dialogue-trigger']) {
          const target = Array.from(b.querySelectorAll(selector)).find(t => {
            const r=t.getBoundingClientRect();
            return r.width>0 && r.height>0 && r.x>=0 && r.y>=0 &&
              r.right<innerWidth && r.bottom<innerHeight;
          });
          if (!target) throw Error('Missing visible '+selector);
          // Offset coordinates are in the picture's local frame even when rotated.
          const x=target.offsetLeft + target.offsetWidth/2;
          const y=target.offsetTop + target.offsetHeight/2;
          p.style.left=Math.max(0,Math.min(b.clientWidth-p.offsetWidth,x-p.offsetWidth/2))+'px';
          p.style.top=Math.max(0,Math.min(b.clientHeight-p.offsetHeight,y-p.offsetHeight/2))+'px';
          const r=target.getBoundingClientRect();
          const top=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
          result.covered.push({selector,ok:p.contains(top)});
        }
      } finally {
        p.style.cssText=original;
        if (p.parentNode !== parent) parent.insertBefore(p,next);
      }
      return result;
    }""")
    assert result["background"] == "rgb(249, 250, 246)" and result["blur"] == "none", result
    assert all(x["ok"] for x in result["covered"]), result


def grow(page, board, panel, axis):
    before = metrics(panel)
    b, r = board.bounding_box(), panel.bounding_box()
    west = max(0, r["x"] - b["x"] - 6)
    east = max(0, b["x"] + b["width"] - r["x"] - r["width"] - 6)
    north = max(0, r["y"] - b["y"] - 6)
    south = max(0, b["y"] + b["height"] - r["y"] - r["height"] - 6)
    xsign = -1 if west > east else 1
    ysign = -1 if north > south else 1
    corner = ("n" if ysign < 0 else "s") + ("w" if xsign < 0 else "e")
    grip = panel.locator(f'.palace-dialogue-resize[data-corner="{corner}"]')
    g = grip.bounding_box()
    dx = xsign * min(110, max(west, east)) if axis == "width" else 0
    dy = ysign * min(110, max(north, south)) if axis == "height" else 0
    assert max(abs(dx), abs(dy)) >= 25, (axis,b,r,dx,dy)
    x,y = g["x"]+g["width"]/2,g["y"]+g["height"]/2
    page.mouse.move(x,y); page.mouse.down()
    page.mouse.move(x+dx,y+dy,steps=12); page.mouse.up()
    after = metrics(panel)
    assert after[axis] > before[axis]+20, (axis,before,after)
    assert_fit(panel)
    assert_style(after)
    return after


def main():
    with ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(ROOT))) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f"http://127.0.0.1:{server.server_port}"
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=CHROME_PATH,headless=True)
            page=browser.new_page(viewport={"width":1366,"height":768})
            page.route("https://fonts.googleapis.com/**",lambda route:route.abort())
            errors=[]
            page.on("pageerror",lambda err:errors.append(str(err)))
            page.goto(url,wait_until="domcontentloaded",timeout=60000)
            board,lock=open_gallery(page)
            expect(lock).to_have_attribute("aria-pressed","false")
            assert board.locator(".palace-dialogue:not([hidden])").count()==0
            lock.click()
            expect(lock).to_have_attribute("aria-pressed","true")
            panel=board.locator(":scope > .palace-dialogue:not([hidden])").first
            expect(panel).to_be_visible()
            panel_id=panel.get_attribute("id")
            panel=page.locator("#"+panel_id)
            # All expanded cards remain on the board, each near its associated word.
            placement=board.evaluate("""b => {
              const panels=[...b.querySelectorAll('.palace-dialogue:not([hidden])')];
              return panels.map(p=>({direct:p.parentNode===b,placement:p.dataset.placement,
                left:p.offsetLeft,top:p.offsetTop, width:p.offsetWidth,height:p.offsetHeight}));
            }""")
            assert len(placement)>1 and all(m["direct"] and m["placement"]=="near-word" for m in placement),placement
            assert len(set((m["left"],m["top"]) for m in placement))==len(placement),placement
            panel.get_by_role("button",name="整读").focus()
            before=metrics(panel);assert_style(before)
            assert_frontmost(board,panel)
            wide=grow(page,board,panel,"width")
            tall=grow(page,board,panel,"height")
            assert tall["base"] >= wide["base"] - .2
            # Shrink from each corner and verify content fits without scrolling.
            for corner in ("nw","ne","sw","se"):
                prior=metrics(panel)
                g=panel.locator(f'.palace-dialogue-resize[data-corner="{corner}"]').bounding_box()
                x,y=g["x"]+g["width"]/2,g["y"]+g["height"]/2
                dx=(1 if corner[1]=="w" else -1)*min(24,max(0,prior["width"]-136))
                dy=(1 if corner[0]=="n" else -1)*min(24,max(0,prior["height"]-65))
                page.mouse.move(x,y); page.mouse.down()
                page.mouse.move(x+dx,y+dy,steps=8); page.mouse.up()
                assert_fit(panel)
                assert metrics(panel)["base"] <= prior["base"]+.2
            tall=metrics(panel)
            play=panel.get_by_role("button",name="整读")
            play.click()
            expect(play).to_have_text("暂停")
            play.click()
            expect(play).to_have_text("整读")
            play.click()
            expect(play).to_have_text("暂停")
            play.click()
            expect(play).to_have_text("整读")
            assert_frontmost(board,panel)
            saved=page.evaluate("(k)=>JSON.parse(localStorage.getItem(k))",LAYOUT_KEY)
            assert saved["locked"] is False and any(v.get("fontRatio",0)>0 for group in saved["boards"].values() for v in group.values())
            page.reload(wait_until="domcontentloaded")
            board,lock=open_gallery(page)
            expect(lock).to_have_attribute("aria-pressed","false")
            assert board.locator(".palace-dialogue:not([hidden])").count()==0
            lock.click()
            restored=page.locator("#"+panel_id)
            expect(restored).to_be_visible()
            assert_fit(restored)
            m=metrics(restored)
            for key in ("base","en","zh","width","height"):
                assert abs(m[key]-tall[key])<2,(key,m,tall)
            lock.click()
            board.locator(f'.palace-dialogue-trigger[aria-controls="{panel_id}"]').click()
            expect(restored).to_be_visible()
            assert restored.locator(".palace-dialogue-resize:visible").count()==0
            assert_style(metrics(restored))
            assert_frontmost(board,restored)
            assert not errors,errors
            print("PASS desktop: locked startup/reload, English +30%, darker Chinese, content-fit font resize, four-corner shrink, play/pause, no scrolling, opaque panel above dots and dialogue triggers",flush=True)
            phone=browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            mobile=phone.new_page()
            mobile.route("https://fonts.googleapis.com/**",lambda route:route.abort())
            mobile.goto(url,wait_until="domcontentloaded",timeout=60000)
            board,lock=open_gallery(mobile)
            expect(lock).to_have_attribute("aria-pressed","false")
            board.locator(".palace-dialogue-trigger").first.click()
            panel=board.locator(".palace-dialogue:not([hidden])").first
            expect(panel).to_be_visible()
            assert_style(metrics(panel))
            assert panel.locator(".palace-dialogue-resize:visible").count()==0
            print("PASS mobile: locked startup and shared dialogue typography",flush=True)
            browser.close()


if __name__ == "__main__":
    main()
