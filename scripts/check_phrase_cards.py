"""Exercise real phrase audio, pauses, and single-sentence selection in Chrome."""
import sys
from playwright.sync_api import sync_playwright
from chrome_path import CHROME_PATH

TRACE = """
window.spoken = [];
const mediaPlay = HTMLMediaElement.prototype.play;
HTMLMediaElement.prototype.play = function(...args) {
  if (this.src.includes('/phrase_cards/')) {
    window.clip = this;
    const row = {file:this.src.split('/').pop().split('?')[0], start:performance.now(),
                 rate:this.playbackRate, position:this.currentTime};
    spoken.push(row);
    this.onplaying = () => {row.activeRate=this.playbackRate};
    this.addEventListener('ended',()=>row.end=performance.now(),{once:true});
  }
  return mediaPlay.apply(this,args);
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
        assert page.inner_text('#tab-patterns.on')=='高频短语'
        assert not page.locator('#pattern-directory,#pc-zh,#pc-all,.pc-bar,#pc-body u,#phrase-cards>p').count()
        assert page.input_value('#pc-gap')=='2000'
        blank = lambda: root.tap(position={'x':7,'y':76})
        for i,(size,count) in enumerate([(320,3),(375,4),(390,4),(1280,4)],1):
            page.set_viewport_size({'width':size,'height':844})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert root.locator('.pc-turn').count()==2
            assert root.locator('.pc-clip').count()==count
            assert root.locator('b').count()==1 and root.locator('small:visible').count()==count
            assert root.locator('.pc-clip [lang=en]').evaluate_all(
                "els=>els.every(el=>el.textContent.split(/ +/).length<=10)")
            for j in range(count):
                page.evaluate('spoken.length=0')
                root.locator('.pc-clip').nth(j).locator('[lang=en]').tap()
                page.wait_for_function('spoken.length===1 && spoken[0].activeRate',timeout=12000)
                row=page.evaluate('spoken[0]')
                assert row['file']==f'pc{i}_{j}.mp3' and row['activeRate']==(0.8 if j else 1),row
            if i!=4:
                page.tap('#pc-next')
                assert not page.is_visible('#pc-body .playing')
        page.tap('#pc-prev')
        page.set_viewport_size({'width':390,'height':844})
        for gap in (2000,3000,4000,1500):
            page.select_option('#pc-gap',value=str(gap))
            assert page.evaluate('Number(localStorage.getItem("phrases.gap"))*1000')==gap

        # Interrupt a pass with the second B sentence, including its translation target.
        page.evaluate('spoken.length=0')
        blank()
        page.wait_for_function('spoken.length===1 && clip.currentTime>0.15')
        page.locator('.pc-clip').last.locator('small').tap()
        page.wait_for_function('spoken.length===2 && spoken[1].end')
        page.wait_for_timeout(1600)
        assert page.evaluate('spoken.map(r=>r.file)')==['pc3_0.mp3','pc3_3.mp3']

        # Pause within a clip and again partway through the following delay.
        page.evaluate('spoken.length=0')
        blank()
        page.wait_for_function('clip.currentTime>0.25 && !clip.paused')
        blank()
        assert root.get_attribute('data-playback')=='paused'
        t=page.evaluate('clip.currentTime')
        page.wait_for_timeout(520)
        assert page.evaluate('clip.paused') and abs(page.evaluate('clip.currentTime')-t)<.035
        blank()
        page.wait_for_function('spoken[1]?.end')
        assert abs(page.evaluate('spoken[1].position')-t)<.05
        page.wait_for_timeout(420)
        blank()
        page.wait_for_timeout(1700)
        assert root.get_attribute('data-playback')=='paused' and page.evaluate('spoken.length')==2
        resume=page.evaluate('performance.now()')
        blank()
        page.wait_for_function('spoken.length>=3')
        remaining=page.evaluate('spoken[2].start')-resume
        assert 740<remaining<1340,remaining
        page.wait_for_function("spoken.length===10 && spoken[9].end",timeout=45000)
        trace=page.evaluate('spoken.slice(1)')
        order=[0,0,1,2,3,1,2,3,0]
        assert [r['file'] for r in trace]==[f'pc3_{n}.mp3' for n in order]
        assert [r['activeRate'] for r in trace]==[0.8 if n else 1 for n in order]
        gaps=[round(b['start']-a['end']) for a,b in zip(trace,trace[1:])]
        for actual,target in zip(gaps[1:],[1500,380,260,1500,380,260,1500]):
            assert target-55<=actual<=target+300,gaps
        assert root.get_attribute('data-playback') is None
        blank()
        page.tap('#tab-flashcards')
        assert page.is_visible('#view-home') and page.evaluate('clip.paused')
        page.tap('#entry-patterns')
        assert root.is_visible() and root.get_attribute('data-playback') is None
        assert not errors,errors
        print('PASS 4 cards, 15 targets, native speeds, interruption, pause/resume, five passes',round(remaining),gaps)
        browser.close()

if __name__=='__main__':
    main(sys.argv[1])
