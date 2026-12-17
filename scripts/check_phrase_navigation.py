"""Run against the local static server or the deployed site, without changing user storage."""
import sys
from playwright.sync_api import sync_playwright
from chrome_path import CHROME_PATH

def main(url):
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(executable_path=CHROME_PATH, args=[
            '--host-resolver-rules=MAP fonts.googleapis.com ~NOTFOUND, MAP fonts.gstatic.com ~NOTFOUND'])
        page=browser.new_page(viewport={'width':320,'height':760},has_touch=True,color_scheme='dark')
        errors=[]
        page.on('pageerror',lambda exc: errors.append(str(exc)))
        page.add_init_script("""const playMedia=HTMLMediaElement.prototype.play;
            HTMLMediaElement.prototype.play=function(...args) {
              if(this.src.includes('/phrase_cards/aria25/'))window.currentClip=this;
              return playMedia.apply(this,args);
            };""")
        page.goto(url+'#phrases/5',wait_until='domcontentloaded',timeout=60000)
        assert page.inner_text('.pc-head [lang=en]')=='pick up'
        page.tap('#pc-count')
        page.fill('#pc-number','361')
        page.click('#pc-jump button[type=submit]')
        assert page.is_visible('#pc-jump')
        page.fill('#pc-number','1')
        page.click('#pc-jump button[type=submit]')
        assert page.is_disabled('#pc-prev')
        assert page.evaluate("""() => {
            const $=s=>document.querySelector(s);
            for(let i=1;i<=360;i++){
              if($('#pc-count').innerText!==i+' / 360' || !$('#pc-body b') ||
                 document.documentElement.scrollWidth>innerWidth ||
                 $('#pc-gap').getBoundingClientRect().right>innerWidth) return false;
              $('#pc-next').click();
            }
            return $('#pc-next').disabled;
        }""")
        page.goto(url+'#phrases',wait_until='domcontentloaded')
        page.reload(wait_until='domcontentloaded',timeout=60000)
        assert page.inner_text('#pc-count')=='360 / 360'
        for i in [360,5,6,7,90,173,240,319,357]:
            page.tap('#pc-count')
            page.fill('#pc-number',str(i))
            page.click('#pc-jump button[type=submit]')
            assert page.inner_text('#pc-count')==f'{i} / 360'
            if i in (6,7):
                expected = 'after lunch' if i==6 else 'take a break'
                for selector in ['.pc-head [lang=en]', '#pc-body b']:
                    el = page.locator(selector)
                    assert el.text_content().lower()==expected
                    assert el.evaluate('''el => {
                        const style = getComputedStyle(el);
                        return parseFloat(style.wordSpacing) >= .13 * parseFloat(style.fontSize)
                            && parseFloat(style.letterSpacing) >= .03 * parseFloat(style.fontSize);
                    }''')
                assert page.locator(".pc-turn [lang=en]").first.evaluate("""el => {
                    const style = getComputedStyle(el);
                    return parseFloat(style.fontSize) === 26 &&
                      parseFloat(style.letterSpacing) > 0 && parseFloat(style.wordSpacing) >= 3.8;
                }""")
            for j in [0,1,2]:
                page.locator('.pc-clip').nth(j).tap()
                page.wait_for_function('name=>window.currentClip?.src.includes(name) && currentClip.currentTime>.08',
                                       arg=f'/extended/pc{i}_{j}.mp3',timeout=16000)
                assert page.evaluate('currentClip.playbackRate')==1
        page.tap('#tab-flashcards')
        assert page.evaluate('currentClip.paused')
        assert not errors, errors
        print('PASS 360 renders at 320px, jump limits, restore, and 27 clips across nine cards')
        browser.close()

if __name__=='__main__':
    main(sys.argv[1])
