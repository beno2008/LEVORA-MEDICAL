import subprocess,time,json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
PORT=8877;BASE=f'http://127.0.0.1:{PORT}'
srv=subprocess.Popen(['node',str(ROOT/'phase1-test-server.js'),str(PORT)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
line=srv.stdout.readline().strip()
if not line.startswith('READY'):
    print('FAIL server start',line,srv.stderr.read());sys.exit(1)
R=[]
def T(n,c,x=''):
    R.append((n,bool(c),x))
def ready(pg):
    pg.wait_for_function("typeof S!=='undefined'&&S&&document.querySelector('nav')",timeout=15000)
def attach(pg):
    pg.evaluate("""()=>{lec('his2').f=[{n:'muscle.txt',z:1000,c:2500,t:'Skeletal muscle contains actin myosin sarcomeres and contracts to generate force. '.repeat(30),bad:[]}];lec('emb4').f=[{n:'twins.txt',z:1000,c:2500,t:'Twin pregnancy includes monozygotic and dizygotic twins; timing affects chorionicity. '.repeat(30),bad:[]}];sv()}""")
def exercise(pg,label):
    attach(pg);before=pg.evaluate("({xp:xp(),tx:S.tx.length,v:S.v,qz:S.qz.length})")
    cases=[('mini',['his2'],{'z':False},10),('hard',['his2'],{'z':False},20),('review',['his2'],{},10),('boss',['his2','emb4'],{'d':'n'},20),('boss',['his2','emb4'],{'d':'h'},30),('boss',['his2','emb4'],{'d':'l'},40)]
    for idx,(kind,lids,opt,n) in enumerate(cases):
        view='boss' if kind=='boss' else ('rev' if kind=='review' else 'arena')
        pg.evaluate("([view,kind,lids,opt])=>{window.view=view;return runGen(kind,lids,opt)}",[view,kind,lids,opt])
        got=pg.evaluate("({n:Q&&Q.qs.length,k:Q&&Q.kind,d:Q&&Q.d,text:document.body.innerText,valid:Q&&Q.qs.every(q=>q.o.length===4&&Number.isInteger(q.a)&&q.a>=0&&q.a<4)})")
        T(f'{label} {kind} {opt.get("d","")} exact {n}',got['n']==n and got['k']==kind and got['valid'],got)
    after=pg.evaluate("({xp:xp(),tx:S.tx.length,v:S.v})")
    T(f'{label} generation preserves XP/transactions/schema version',after=={'xp':before['xp'],'tx':before['tx'],'v':before['v']},(before,after))
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        # Data preservation: old stable -> new standalone, same origin.
        c=browser.new_context();pg=c.new_page();pg.goto(BASE+'/old.html');ready(pg)
        pg.evaluate("""()=>{S.name='PRESERVE_ME';S.tx.push({id:'pres_tx',l:'Preserve tx',x:7,st:'claimed',k:'preserve-key',at:'2026-12-22 12:00'});S.qz.push({id:'pres_q',s:'his',t:'Preserve quiz',sc:3,n:4,k:'check',at:'2026-12-22 12:00'});S.lectures.find(l=>l.id=='his2').f=[{n:'keep.txt',z:12,c:240,t:'preserved lecture text '.repeat(20),bad:[]}];sv()}""")
        old=pg.evaluate("({name:S.name,xp:xp(),tx:S.tx.length,qz:S.qz.length,lectures:S.lectures.length,file:lec('his2').f[0].t,v:S.v})")
        pg.goto(BASE+'/');ready(pg);time.sleep(.4)
        new=pg.evaluate("({name:S.name,xp:xp(),tx:S.tx.length,qz:S.qz.length,lectures:S.lectures.length,file:lec('his2').f[0].t,v:S.v})")
        T('old stable browser data preserved on new build',old==new,(old,new))
        exercise(pg,'Standalone browser')
        T('standalone reports secure backend provider',pg.evaluate("AI.provider==='Secure hosted backend'"))
        c.close()
        # Artifact environment with native Claude capability injected before application code.
        c=browser.new_context();c.add_init_script("""(()=>{let seq=0;const make=p=>{const m=p.match(/Write exactly (\\d+) English MCQs/),n=m?+m[1]:1;return Array.from({length:n},(_,i)=>{const z=++seq;return {q:'Artifact browser '+z+'?',o:['A'+z,'B'+z,'C'+z,'D'+z],a:i%4,ex:'شرح',mx:'خطأ'}})};const sm=async p=>({text:JSON.stringify(make(p))});sm.json=async p=>make(p);window.claude={use:async n=>n==='sample'?sm:null}})();""")
        pg=c.new_page();pg.goto(BASE+'/artifact.html');ready(pg)
        exercise(pg,'Artifact browser')
        T('Artifact reports native provider',pg.evaluate("AI.provider==='Claude Artifacts'&&ART===true"))
        c.close();browser.close()
    
except Exception as e:
    if 'ERR_BLOCKED_BY_ADMINISTRATOR' in str(e):
        print('SKIP browser integration: local navigation is blocked by administrator policy in this environment')
        sys.exit(0)
    raise
finally:
    srv.terminate()
    try:srv.wait(timeout=3)
    except: srv.kill()
for n,ok,x in R: print(('PASS ' if ok else 'FAIL ')+n+((' — '+str(x)[:350]) if (not ok and x!='') else ''))
print(f'RESULT {sum(ok for _,ok,_ in R)}/{len(R)} passed')
if not all(ok for _,ok,_ in R):sys.exit(1)
