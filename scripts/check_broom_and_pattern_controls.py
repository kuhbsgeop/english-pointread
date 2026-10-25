#!/usr/bin/env python3
"""Verify no recall UI, scoped broom history controls, and pattern page playback."""
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass

def main():
    root=Path(__file__).resolve().parents[1]
    srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
    Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True)
            ctx=browser.new_context(viewport={'width':375,'height':812},is_mobile=True,has_touch=True)
            page=ctx.new_page()
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(f'http://127.0.0.1:{srv.server_port}',wait_until='domcontentloaded')
            assert page.locator('#view-home').is_visible()
            assert page.locator('.word-recall,.word-recall-answer').count()==0
            assert page.evaluate("""() => TOPIC_RECORDS.every(t => t.cards.every(c => !c._recallChallenge && !c.querySelector('.word-recall')))""")
            for btn in ['clear-word-visits','clear-topic-visits','clear-pattern-visits','clear-phonics-visits']:
                assert page.locator('#'+btn+' svg').count()==1
            # Record three words in two themes, clear only current theme first.
            page.evaluate("""() => {
                showView('words');
                openTopicCollection(TOPIC_RECORDS[0]);
                openTopicPager(TOPIC_RECORDS[0],'words',0);
                pagerGo(1);
                closePager();
                openTopicCollection(TOPIC_RECORDS[1]);
                openTopicPager(TOPIC_RECORDS[1],'words',0);
                closePager();
                openTopicCollection(TOPIC_RECORDS[0]);
            }""")
            assert page.evaluate('Object.keys(visitedWords).length')>=3
            fav_before=page.evaluate('Object.keys(favoriteIds).length')
            page.once('dialog',lambda d:d.dismiss())
            page.locator('#clear-topic-visits').click()
            assert page.evaluate('TOPIC_RECORDS[0].group.words.some(w => !!visitedWords[w[3]])')
            page.once('dialog',lambda d:d.accept())
            page.locator('#clear-topic-visits').click()
            assert page.evaluate('TOPIC_RECORDS[0].group.words.every(w => !visitedWords[w[3]])')
            assert page.evaluate('TOPIC_RECORDS[1].group.words.some(w => !!visitedWords[w[3]])')
            assert page.locator('#topic-detail-progress').inner_text().startswith('已浏览 0 /')
            page.locator('#topic-detail-back').click()
            page.once('dialog',lambda d:d.accept())
            page.locator('#clear-word-visits').click()
            assert page.evaluate('Object.keys(visitedWords).length')==0
            assert page.evaluate('Object.keys(favoriteIds).length')==fav_before

            # Phonics: visit and clear without affecting words/favorites.
            page.evaluate("() => {showView('phonics');openPager('自然拼读',ALL_PH_CARDS,0,'phonics');pagerGo(1);closePager();}")
            assert page.evaluate('Object.keys(phonicsVisited).length')>=2
            page.once('dialog',lambda d:d.accept())
            page.locator('#clear-phonics-visits').click()
            assert page.evaluate('Object.keys(phonicsVisited).length')==0
            assert page.locator('.ph-thumb.ph-visited').count()==0

            # Pattern index0 loop must play complete theme, index 1 only its 3 lines once.
            page.evaluate("""() => {
              window._savedPlayChain=playChain;
              window._playCalls=[];
              playChain=function(ids,els,gap,options) {
                window._playCalls.push({ids:[...ids],gap,loop:!!options?.loop});
              };
              showView('patterns');
              openPager(PATTERN_TOPICS[0].group.name,PATTERN_TOPICS[0].cards,0,'patterns',PATTERN_TOPICS[0]);
            }""")
            btn=page.locator('#pager-topic-loop')
            assert btn.get_attribute('aria-label')=='整个主题循环读'
            assert not btn.evaluate("(e)=>e.classList.contains('card-page-play')")
            btn.click()
            result=page.evaluate('window._playCalls.at(-1)')
            total=page.evaluate('PATTERN_TOPICS[0].cards.reduce((n,c)=>n+c._fullIds.length,0)')
            assert result['loop'] and len(result['ids'])==total and result['gap']==2000,result
            page.evaluate('pagerGo(1)')
            assert btn.get_attribute('aria-label')=='播放本页'
            assert btn.evaluate("(e)=>e.classList.contains('card-page-play')")
            btn.click()
            result=page.evaluate('window._playCalls.at(-1)')
            expected=page.evaluate('PATTERN_TOPICS[0].cards[1]._fullIds')
            assert not result['loop'] and result['ids']==expected and result['gap']==2000,result
            assert page.evaluate('pagerState.idx')==1
            page.evaluate('pagerGo(2)')
            btn.click()
            assert page.evaluate('window._playCalls.at(-1).ids')==page.evaluate('PATTERN_TOPICS[0].cards[2]._fullIds')
            page.evaluate('pagerGo(0)')
            assert btn.get_attribute('aria-label')=='整个主题循环读'
            page.evaluate('playChain=window._savedPlayChain;closePager()')
            assert page.evaluate('Object.keys(patternVisited).length')>=3
            page.evaluate("markPatternStudied(PATTERN_TOPICS[0].group.patterns[0].id)")
            assert page.evaluate('Object.keys(patternReview).length')>=1
            page.once('dialog',lambda d:d.accept())
            page.locator('#clear-pattern-visits').click()
            assert page.evaluate('Object.keys(patternVisited).length')==0
            assert page.evaluate('Object.keys(patternReview).length')==0
            assert page.locator('.pattern-topic-entry.has-visited').count()==0
            assert page.evaluate('Object.keys(favoriteIds).length')==fav_before
            assert not errors,errors
            print("PASS no recall UI across 1,267 cards; broom confirmation and scoped clearing in words/topic/phonics/patterns; favorites retained")
            print("PASS patterns page 1 loops whole theme; pages 2+ play only this card once with 2s intervals and no paging; browser clean")
            ctx.close();browser.close()
    finally:
        srv.shutdown();srv.server_close()

if __name__=="__main__":main()
