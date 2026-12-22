import subprocess,time,json
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8773','--bind','127.0.0.1'],cwd='/tmp/newsite',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:8773/index.html'
PROBE="""async()=>{const r={onLine:navigator.onLine,xp:typeof xp==='function'?xp():null,banner:document.body.innerText.includes('غير متصل')};
try{const x=await fetch('/manifest.json?probe='+Date.now(),{cache:'no-store'});r.freshFetch='HTTP '+x.status}catch(e){r.freshFetch='blocked ('+e.name+')'}
r.sw=!!navigator.serviceWorker.controller;return r}"""
def ready(pg):pg.wait_for_function("typeof S!=='undefined'&&S&&document.querySelector('nav')",timeout=15000)
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context();pg=ctx.new_page();pg.goto(U);ready(pg);time.sleep(1.5);pg.reload();ready(pg);time.sleep(.5)
    print('baseline (online):',pg.evaluate(PROBE))
    # Method A: Playwright context.set_offline
    ctx.set_offline(True);time.sleep(.3);A=pg.evaluate(PROBE);
    try:pg.reload();ready(pg);A['reloadFromCache']=True;A['after']=pg.evaluate(PROBE)
    except Exception as e:A['reloadFromCache']='FAILED '+str(e)[:60]
    ctx.set_offline(False);time.sleep(.3)
    print('A context.set_offline  :',json.dumps(A,ensure_ascii=False))
    pg.reload();ready(pg)
    # Method B: CDP network emulation on the page
    c=ctx.new_cdp_session(pg);c.send('Network.enable');c.send('Network.emulateNetworkConditions',{'offline':True,'latency':0,'downloadThroughput':-1,'uploadThroughput':-1});time.sleep(.3)
    B=pg.evaluate(PROBE)
    try:pg.reload();ready(pg);B['reloadFromCache']=True;B['after']=pg.evaluate(PROBE)
    except Exception as e:B['reloadFromCache']='FAILED '+str(e)[:60]
    c.send('Network.emulateNetworkConditions',{'offline':False,'latency':0,'downloadThroughput':-1,'uploadThroughput':-1})
    print('B CDP emulation (page) :',json.dumps(B,ensure_ascii=False))
    pg.reload();ready(pg)
    # Method C: real outage - server stopped, browser not told
    srv.terminate();srv.wait();time.sleep(.5)
    C=pg.evaluate(PROBE)
    try:pg.reload();ready(pg);C['reloadFromCache']=True;C['after']=pg.evaluate(PROBE)
    except Exception as e:C['reloadFromCache']='FAILED '+str(e)[:60]
    print('C server down (real)   :',json.dumps(C,ensure_ascii=False))
    b.close()
