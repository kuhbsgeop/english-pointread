"""Test a built preview URL with real audio decoding, playback and gap measurements."""
import sys
from playwright.sync_api import sync_playwright
from chrome_path import CHROME_PATH

TRACE = """
window.samplesPlayed = [];
const original = AudioBufferSourceNode.prototype.start;
AudioBufferSourceNode.prototype.start = function(...args){
  const row = {part:document.querySelector('.playing')?.textContent,start:performance.now()};
  samplesPlayed.push(row);
  this.addEventListener('ended',()=>row.end=performance.now());
  return original.apply(this,args);
};
"""

def check(page, url, number, seconds):
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.add_init_script(TRACE)
    page.goto(url, wait_until='domcontentloaded',timeout=45000)
    page.locator('#phrase').wait_for()
    assert page.locator('#list button').count()==100
    assert page.locator('#list svg').count()==3
    if number == 1:
        assert page.locator('#gaps [aria-pressed=true]').inner_text()=='2 秒'
        page.click('#browse')
        assert page.is_visible('#list')
        page.locator('#list button').nth(1).click()
        assert not page.is_visible('#play')
        page.click('#translate')
        assert not page.is_visible('#meaning')
        page.click('#translate')
        for i in range(1,11):
            page.select_option('#filter',index=i)
            assert page.locator('#list button').count()==10
        page.select_option('#filter',index=0)
        assert page.evaluate("""() => Array.from(document.querySelectorAll('#list button')).every(b=>{
            b.click();
            return document.body.scrollWidth<=innerWidth && document.querySelectorAll('#example strong').length===1
              && document.querySelectorAll('#review button').length>=1;
        })""")
    page.click(f'[data-card="{number}"]')
    page.get_by_text(f'{seconds} 秒',exact=True).click()
    assert page.evaluate("localStorage.getItem('phrases.gap')")==str(seconds)
    phrase=page.inner_text('#phrase')
    lines=page.locator('.en').all_inner_texts()
    expected=[phrase,phrase,*lines,*lines,phrase]
    page.click('#play')
    page.wait_for_function("n=>samplesPlayed.length===n && samplesPlayed[n-1].end && !document.querySelector('.active')",arg=len(expected),timeout=55000)
    rows=page.evaluate('samplesPlayed')
    assert [r['part'] for r in rows]==expected,rows
    assert min(r['end']-r['start'] for r in rows)>250
    gaps=[round(b['start']-a['end']) for a,b in zip(rows,rows[1:])]
    for i,g in enumerate(gaps):
        target=320 if len(lines)==2 and i in (2,4) else seconds*1000
        assert target-40<=g<=target+300, gaps
    page.click('#play')
    page.wait_for_selector('.playing')
    page.click('#next')
    assert not page.is_visible('.playing')
    page.wait_for_timeout(100)
    assert page.locator('#controls').is_hidden()
    page.locator('#review button').first.click()
    page.wait_for_selector('#review .playing')
    assert not errors,errors
    print('PASS',number,seconds,gaps,flush=True)

def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=CHROME_PATH)
        for n,s,w in [(1,1.5,320),(34,2,390),(99,3,1200),(1,4,430)]:
            page=browser.new_page(viewport={'width':w,'height':844})
            check(page,sys.argv[1],n,s)
            page.close()
        browser.close()

if __name__=='__main__':
    main()
