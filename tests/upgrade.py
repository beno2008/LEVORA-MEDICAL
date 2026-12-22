import subprocess,time,shutil,json
from playwright.sync_api import sync_playwright
shutil.copy('/mnt/user-data/uploads/levora.html','/tmp/oldsite/index.html')
srv=subprocess.Popen(['python3','-m','http.server','8775','--bind','127.0.0.1'],cwd='/tmp/oldsite',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
for f in('manifest.json','sw.js','icon-192.png','icon-512.png','icon-maskable-512.png'):shutil.copy('/mnt/user-data/outputs/pwa/'+f,'/tmp/oldsite/'+f)
U='http://127.0.0.1:8775/index.html';R=[]
def T(n,c,e=''):R.append(('PASS ' if c else 'FAIL ')+n+(' — '+str(e) if e!='' else ''))
def ready(pg):pg.wait_for_function("typeof S!=='undefined'&&S&&document.querySelector('nav')",timeout=15000)
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context();pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(U);ready(pg);time.sleep(1)
    # simulate real usage on the user's current build
    pg.evaluate("""(async()=>{S.lectures.push({id:'user1',s:'che',n:'Chemistry user lecture',st:'active',mq:false,f:[{n:'chem.pdf',z:1000,c:300,t:'Chemistry text '.repeat(30),bad:[]}]});
    S.name='سارة';S.qz.push({id:'uq1',s:'che',t:'Chem MCQ',sc:7,n:10,k:'mini',at:'2026-12-20 10:00',lid:'user1',b:[{q:'Q?',o:['a','b','c','d'],a:0,ex:'e',mx:'m'}],an:[1]});
    S.tx.push({id:'ut1',l:'Chem MCQ',x:30,st:'claimed',k:'quiz:user1:mini',at:'2026-12-20 10:00'});S.ach.push({id:'ua1',k:'first_quiz',l:'🏆 أول اختبار',at:'2026-12-20 10:00'});
    sv();await bk('user manual 1');await bk('user manual 2');await new Promise(r=>setTimeout(r,500))})()""")
    before=pg.evaluate("({xp:xp(),lv:lv(xp()),pend:S.tx.filter(t=>t.st=='pending').map(t=>t.id),tx:S.tx.map(t=>t.id),lec:S.lectures.map(l=>l.id+':'+(l.ar?1:0)+':'+l.st),qz:S.qz.map(q=>q.id),ach:S.ach.map(a=>a.id),name:S.name,v:S.v})")
    bkb=pg.evaluate("ig('bk').then(a=>a.map(x=>x.why))")
    T('setup on uploaded build: 914? no — 914 only after claim; XP',before['xp']==914,before['xp'])  if False else None
    shutil.copy('/mnt/user-data/outputs/pwa/index.html','/tmp/oldsite/index.html');pg.goto(U);ready(pg);time.sleep(1.5)
    after=pg.evaluate("({xp:xp(),lv:lv(xp()),pend:S.tx.filter(t=>t.st=='pending').map(t=>t.id),tx:S.tx.map(t=>t.id),lec:S.lectures.map(l=>l.id+':'+(l.ar?1:0)+':'+l.st),qz:S.qz.map(q=>q.id),ach:S.ach.map(a=>a.id),name:S.name,v:S.v})")
    bka=pg.evaluate("ig('bk').then(a=>a.map(x=>x.why))")
    T('XP / level unchanged (914/10 incl. user quiz XP)',before['xp']==after['xp'] and before['lv']==after['lv'],(before['xp'],before['lv']))
    T('pending reward still pending (not auto-claimed, not duplicated)',after['pend']==['t8']==before['pend'])
    T('every transaction id identical (no loss, no duplicates)',before['tx']==after['tx'] and len(set(after['tx']))==len(after['tx']),len(after['tx']))
    T('every lecture record + archive flags + statuses identical',before['lec']==after['lec'],len(after['lec']))
    T('quiz history incl. saved question bank identical',before['qz']==after['qz'] and pg.evaluate("!!S.qz.find(q=>q.id=='uq1').b"))
    T('achievements identical',before['ach']==after['ach'])
    T('player name + schema version',after['name']=='سارة' and after['v']==3)
    T('all earlier backups still present after upgrade',all(w in bka for w in bkb),{'before':bkb,'after':bka})
    # export -> restore a backup -> verify nothing lost
    pg.evaluate("go('save')");time.sleep(.3)
    with pg.expect_download() as d:pg.click('text=Export Full Backup JSON >> nth=0')
    ex=json.load(open(d.value.path()))
    T('export contains user lecture text, quiz bank, tx, achievements, backups',any(l['id']=='user1' and l['f'][0]['t'] for l in ex['lectures']) and any(q.get('b') for q in ex['qz']) and any(t['id']=='ut1' for t in ex['tx']) and len(ex['_backups'])>=3,len(ex['_backups']))
    pg.evaluate("ldBk0()");time.sleep(.2);i=pg.evaluate("BKS.findIndex(b=>b.why=='user manual 1')");pg.evaluate(f"cf='r{i}';restore({i})");time.sleep(.6)
    rs=pg.evaluate("({xp:xp(),user:!!lec('user1'),name:S.name,pend:S.tx.filter(t=>t.st=='pending').length})")
    T('restore an older backup works and keeps user data',rs['user'] and rs['name']=='سارة' and rs['pend']==1,rs)
    T('no page errors',errs==[],errs[:2]);
    # orphan-subject payload: previously rejected -> silent reset; must now be repaired and preserved
    pg.goto(U.replace('index.html','x.txt'))
    import json as _j
    st=pg.evaluate("localStorage.getItem('levora_v1')");d=_j.loads(st);d['lectures'].append({'id':'orph1','s':'zzz','n':'Orphan lecture','st':'todo','mq':False,'f':[]});d['rev']=d.get('rev',0)+50
    pg.evaluate("async s=>{localStorage.setItem('levora_v1',s);await new Promise((res,rej)=>{const r=indexedDB.open('levora',1);r.onsuccess=()=>{const t=r.result.transaction('kv','readwrite');t.objectStore('kv').put(s,'state');t.oncomplete=()=>{r.result.close();res()}};r.onerror=rej})}",_j.dumps(d))
    pg.goto(U);ready(pg);time.sleep(1)
    o=pg.evaluate("({xp:xp(),name:S.name,orph:!!lec('orph1'),subj:S.subjects.some(s=>s.id=='zzz'),user:!!lec('user1')})")
    T('payload with unknown subject id is repaired (not reset): user data + XP kept',o['name']=='سارة' and o['orph'] and o['subj'] and o['user'] and o['xp']==914,o)
    b.close()
srv.terminate();print('\n'.join(R))
