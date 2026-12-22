import subprocess,time,json,sys
from playwright.sync_api import sync_playwright
srv=[subprocess.Popen(['python3','-m','http.server',str(p),'--bind','127.0.0.1'],cwd=d,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) for p,d in((8771,'/tmp/oldsite'),(8772,'/tmp/newsite'))];time.sleep(1)
out={}
def run(label,port,hasMerge):
    R=[]
    with sync_playwright() as p:
        b=p.chromium.launch();ctx=b.new_context();pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        U=f'http://127.0.0.1:{port}/index.html'
        pg.goto(U);pg.wait_for_function("typeof S!=='undefined'&&S&&document.querySelector('nav')");time.sleep(1)
        # A: 7 concurrent backup writes (incl. import-style merge) interleaved with state saves
        a=pg.evaluate("""(async()=>{await ip('bk',[]);const ps=[];ps.push(bk('c0'));ps.push(bk('c1'));sv();ps.push(bk('c2'));
        %s ps.push(bk('c3'));sv();ps.push(bk('c4'));ps.push(bk('c5'));await Promise.all(ps);await new Promise(r=>setTimeout(r,400));return (await ig('bk')).map(x=>x.why)})()"""%("ps.push(bkMerge([{at:'x',why:'imp',j:'{}'}]));" if hasMerge else ""))
        exp=['c5','c4','c3','c2','c1','c0']+(['imp'] if hasMerge else [])
        R.append(('A: concurrent backup writes all kept, in order',a==exp,f'got {a}'))
        # B: 20 concurrent -> exactly newest 8
        bb=pg.evaluate("""(async()=>{await ip('bk',[]);const ps=[];for(let i=0;i<20;i++)ps.push(bk('k'+i));await Promise.all(ps);await new Promise(r=>setTimeout(r,400));return (await ig('bk')).map(x=>x.why)})()""")
        R.append(('B: 20 concurrent writes -> newest 8 kept (cap)',bb==['k'+str(i) for i in range(19,11,-1)],f'got {bb}'))
        # D: state write ordering
        d=pg.evaluate("""(async()=>{for(let i=0;i<40;i++){S.name='n'+i;sv()}await new Promise(r=>setTimeout(r,600));const j=JSON.parse(await ig('state'));return [j.name,j.rev,S.rev,JSON.parse(localStorage.getItem(K)).name]})()""")
        R.append(('D: 40 rapid saves -> IndexedDB holds the latest state',d[0]=='n39' and d[1]==d[2] and d[3]=='n39',f'got {d}'))
        # C: migration + open backups survive 15 cold starts
        seed=pg.evaluate("JSON.stringify(seed())");lost=0;bad=[]
        INJ="""async s=>{localStorage.setItem('levora_v1',s);await new Promise((res,rej)=>{const r=indexedDB.open('levora',1);r.onupgradeneeded=()=>r.result.createObjectStore('kv');r.onsuccess=()=>{const t=r.result.transaction('kv','readwrite'),st=t.objectStore('kv');st.put([],'bk');st.put('','state');t.oncomplete=()=>{r.result.close();res()}};r.onerror=rej})}"""
        for t in range(15):
            pg.goto(U.replace('index.html','nonexistent.txt'));pg.evaluate(INJ,seed)
            pg.goto(U);pg.wait_for_function("typeof S!=='undefined'&&S&&document.querySelector('nav')");time.sleep(.6)
            w=pg.evaluate("ig('bk').then(a=>a.map(x=>x.why))")
            ok=any('قبل ترحيل' in x for x in w) and any('فتح التطبيق' in x for x in w)
            if not ok:lost+=1;bad.append(w)
        R.append(('C: pre-migration + app-open backups both present in 15/15 cold starts',lost==0,f'lost in {lost}/15 {bad[:1]}'))
        x=pg.evaluate("({xp:xp(),pend:S.tx.filter(t=>t.st=='pending').length,lec:S.lectures.length})");R.append(('XP/pending/lectures intact after trials',x=={'xp':884,'pend':1,'lec':22},x))
        R.append(('no page errors',errs==[],errs[:2]))
        b.close()
    out[label]=R
run('OLD (uploaded intermediate build, no queue)',8771,False)
run('NEW (fixed)',8772,True)
for s in srv:s.terminate()
for k,v in out.items():
    print('\n=== '+k)
    for n,ok,e in v:print(('PASS ' if ok else 'FAIL ')+n+' — '+str(e)[:170])
