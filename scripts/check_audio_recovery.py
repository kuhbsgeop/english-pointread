#!/usr/bin/env python3
"""Audio recovery tests in a mobile Chromium page."""
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from chrome_path import CHROME_PATH
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
def main():
    srv=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(Path(__file__).resolve().parents[1])))
    Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=CHROME_PATH,headless=True)
            page=b.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{srv.server_port}/",wait_until="domcontentloaded")
            assert page.locator("#view-home").is_visible()
            page.evaluate("""() => {
              window._oldCtx=ensureCtx; window._oldElement=playViaElement;window._fallback=[];
              ensureCtx=()=>({state:'suspended',resume:()=>new Promise(()=>{})});
              playViaElement=(id,finish,token)=>_fallback.push(id);
              playOne('unresumed_clip',()=>{});
            }""")
            page.wait_for_timeout(1150)
            assert page.evaluate("window._fallback")==["unresumed_clip"]
            print("PASS indefinitely suspended WebAudio context falls back to media")
            page.evaluate("""() => {
              stopPlayback();
              window._oldLoad=loadBuffer;window._starts=0;
              const gain={gain:{value:1,setValueAtTime:()=>{},linearRampToValueAtTime:()=>{},cancelScheduledValues:()=>{}},connect:()=>{}};
              const ctx={state:'suspended',currentTime:0,createGain:()=>gain,createBufferSource:()=>({
                playbackRate:{value:1},connect:()=>{},start:()=>{
                  if(ctx.state!=='running')throw Error('silent buffer start');
                  window._starts++;
                },stop:()=>{}}),resume:()=>Promise.resolve().then(()=>{ctx.state='running'})};
              masterGain=gain; ensureCtx=()=>ctx;
              loadBuffer=(id,cb)=>cb({duration:1});
              playOne('resumed_clip',()=>{});
            }""")
            page.wait_for_timeout(120)
            assert page.evaluate("window._starts")==1
            assert page.evaluate("window._fallback.length")==1
            page.evaluate("stopPlayback()")
            print("PASS resumed context produces exactly one audible-source start")
            page.evaluate("""() => {
              const ctx=ensureCtx();ctx.state='running';
              window._oldFetch=fetch;fetch=()=>new Promise(()=>{});
              window._timedOut=null;
              loadBuffer=window._oldLoad;
              loadBuffer('stalled_test',(buf)=>{window._timedOut=buf===null;});
            }""")
            page.wait_for_timeout(6700)
            assert page.evaluate("window._timedOut") is True
            assert page.evaluate("fetching.stalled_test===undefined")
            page.evaluate("""() => {
              fetch=window._oldFetch;ensureCtx=()=>null;
              playViaElement=window._oldElement;
              /* 2026-11-15: the retry runs on a brand-new <audio> element, so
                 deny play() on the prototype: first try + one retry = 2. */
              const P=HTMLMediaElement.prototype;
              window._savedPlay=P.play;window._savedLoad=P.load;
              window._attempts=0;
              P.play=function(){window._attempts++;return Promise.reject(Error('NotAllowedError'))};
              P.load=function(){};
              playClip('unavailable_clip',null);
            }""")
            page.wait_for_timeout(300)
            assert page.evaluate("window._attempts")==2
            assert page.locator("#audio-playback-notice").is_visible()
            page.evaluate("""() => {
              HTMLMediaElement.prototype.play=window._savedPlay;HTMLMediaElement.prototype.load=window._savedLoad;
              ensureCtx=window._oldCtx;
              playViaElement=window._oldElement;
            }""")
            assert not errors,errors
            print("PASS stalled network fetch timeout; denied media playback retry+visible error")
            b.close()
    finally:
        srv.shutdown();srv.server_close()
if __name__=="__main__":main()
