"""Browser checks for phrase cards on the sentence-pattern tab. Pass a local or public site URL."""
import sys
from playwright.sync_api import sync_playwright
from chrome_path import CHROME_PATH

TRACE = """
window.spoken = [];
const startAudio = AudioBufferSourceNode.prototype.start;
AudioBufferSourceNode.prototype.start = function(...args) {
  const button = document.querySelector('#pc-body .playing');
  if (button && this.buffer.length > 1) { // Ignore single-sample audio unlocks.
    const entry = {id:Object.keys(buffers).find(id=>buffers[id]===this.buffer),begin:performance.now()};
    spoken.push(entry);
    this.addEventListener('ended',()=>entry.end=performance.now());
  }
  return startAudio.apply(this,args);
};
"""

def main(url):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME_PATH, args=[
            '--host-resolver-rules=MAP fonts.googleapis.com ~NOTFOUND, MAP fonts.gstatic.com ~NOTFOUND'])
        page = browser.new_page(viewport={'width':390,'height':844},has_touch=True,color_scheme='dark')
        page.add_init_script(TRACE)
        errors=[]
        page.on('pageerror',lambda err: errors.append(str(err)))
        page.goto(url.split('#')[0]+'#phrases',wait_until='domcontentloaded',timeout=60000)
        root = page.locator('#phrase-cards')
        root.wait_for()
        assert page.locator('#tab-patterns.on').count()==1
        assert page.locator('#pattern-directory .pattern-topic-entry').count()==5
        assert '复习词' not in root.inner_text() and not root.locator('aside,nav').count()
        assert page.input_value('#pc-gap')=='2000'
        page.tap('#pc-zh')
        assert not page.is_visible('#pc-body small')
        page.tap('#pc-zh')
        assert page.is_visible('#pc-body small')
        for i,(size,count) in enumerate([(320,3),(375,4),(390,4),(1280,4)],1):
            page.set_viewport_size({'width':size,'height':844})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert root.locator('.pc-turn').count()==2
            assert root.locator('.pc-clip').count()==count
            assert root.locator('b').count()==1 and root.locator('u').count()==1
            assert root.locator('.pc-clip [lang=en]').evaluate_all(
                "els=>els.every(el=>el.textContent.split(/ +/).length<=10)")
            for j in range(count):
                page.evaluate('spoken.length=0')
                root.locator('.pc-clip').nth(j).locator('[lang=en]').tap()
                page.wait_for_function('spoken.length>0',timeout=12000)
                assert page.evaluate('spoken.map(r=>r.id)')==[f'phrase_cards/pc{i}_{j}'], (i,j,page.evaluate("spoken"))
            if i!=4:
                page.tap('#pc-next')
                assert not page.is_visible('#pc-body .playing')
        page.tap('#pc-prev')
        page.set_viewport_size({'width':390,'height':844})
        for gap in (2000,3000,4000,1500):
            page.select_option('#pc-gap',value=str(gap))
            assert page.evaluate('Number(localStorage.getItem("phrases.gap"))*1000')==gap
        # Tap card padding, then interrupt with only the second sentence of B.
        page.evaluate('spoken.length=0')
        root.tap(position={'x':6,'y':84})
        page.wait_for_function('spoken.length===1')
        page.locator('.pc-clip').last.locator('small').tap()
        page.wait_for_function("spoken.length===2 && spoken[1].end")
        page.wait_for_timeout(1700)
        assert page.evaluate('spoken.map(r=>r.id)')==['phrase_cards/pc3_0','phrase_cards/pc3_3']
        page.evaluate('spoken.length=0')
        root.tap(position={'x':6,'y':110})
        page.wait_for_function("spoken.length===9 && spoken[8].end && !document.querySelector('#pc-all.on')",timeout=42000)
        trace=page.evaluate('spoken')
        assert [r['id'] for r in trace]==[f'phrase_cards/pc3_{n}' for n in (0,0,1,2,3,1,2,3,0)]
        gaps=[round(b['begin']-a['end']) for a,b in zip(trace,trace[1:])]
        for actual,target in zip(gaps,[1500,1500,380,260,1500,380,260,1500]):
            assert target-55<=actual<=target+300,gaps
        page.tap('#pc-all')
        page.wait_for_selector('#pc-all.on')
        page.tap('#tab-flashcards')
        assert page.is_visible('#view-home') and not page.locator('#pc-all.on').count()
        page.tap('#tab-patterns')
        page.locator('.pattern-topic-entry').first.tap()
        assert page.locator('.pager-slide .pattern-row').count()==30
        assert not errors,errors
        print('PASS four phrase cards, 15 audio targets, B2 interruption, five passes, existing patterns',gaps)
        browser.close()

if __name__=='__main__':
    main(sys.argv[1])
