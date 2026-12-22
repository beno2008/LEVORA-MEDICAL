import json,shutil,time,subprocess,os,signal
from playwright.sync_api import sync_playwright
R=[];errs=[]
def T(n,c,extra=''):R.append(('PASS' if c else 'FAIL')+' '+n+((' — '+str(extra)) if extra!='' else ''))
U='http://127.0.0.1:8765/index.html'
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':412,'height':915},accept_downloads=True);pg=ctx.new_page()
    pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None);pg.on('pageerror',lambda e:errs.append('PAGEERR '+str(e)))
    def ready():pg.wait_for_function("typeof S!=='undefined'&&S&&document.querySelector('nav')&&!document.body.innerText.includes('جارٍ التحميل')",timeout=15000)
    # 1) existing (pre-phase-3) app creates user data
    pg.goto(U);ready()
    old=pg.evaluate("({xp:xp(),v:S.v,pend:S.tx.filter(t=>t.st=='pending').map(t=>t.id),lec:S.lectures.length,tx:S.tx.length,qz:S.qz.length})")
    T('old app state 884 XP + pending',old['xp']==884 and old['pend']==['t8'],old)
    pg.evaluate("S.lectures.find(l=>l.id=='phy3').f=[{n:'old.txt',z:900,c:900,t:'Physics old lecture text. '.repeat(40),bad:[]}];S.lectures.find(l=>l.id=='bio2').f=[{n:'bio.txt',z:900,c:900,t:'Cell text. '.repeat(90),bad:[]}];sv()")
    time.sleep(.5)
    # 2) deploy the new bundle onto the SAME origin (same localStorage/IndexedDB)
    shutil.copy('/mnt/user-data/outputs/pwa/index.html','/tmp/site/index.html')
    pg.goto(U);ready();time.sleep(1.2)
    n=pg.evaluate("({xp:xp(),lv:lv(xp()),v:S.v,pend:S.tx.filter(t=>t.st=='pending').map(t=>t.id),txn:S.tx.length,qz:S.qz.length,lec:S.lectures.length,arch:S.lectures.filter(l=>l.ar).map(l=>l.s),nonarch:S.lectures.filter(l=>!l.ar).map(l=>l.s),m3:S._m3,phyfiles:S.lectures.find(l=>l.id=='phy3').f.length,ach:S.ach.length})")
    T('migration keeps XP/level/pending/tx/quizzes/lectures',n['xp']==884 and n['lv']==9 and n['pend']==['t8'] and n['txn']==old['tx'] and n['qz']==old['qz'] and n['lec']==old['lec'],n)
    T('Physics+Biology archived, others current',set(n['arch'])=={'phy','bio'} and 'phy' not in n['nonarch'] and 'bio' not in n['nonarch'] and 'emb' in n['nonarch'] and n['v']==3 and n['m3'] is None)
    T('archived lecture files preserved',n['phyfiles']==1)
    bk=pg.evaluate("ig('bk').then(a=>a.map(x=>({why:x.why,phyArch:JSON.parse(x.j).lectures.filter(l=>l.s=='phy'&&l.ar).length,xp:JSON.parse(x.j).tx.filter(t=>t.st=='claimed').reduce((a,t)=>a+t.x,0)})))")
    pre=[x for x in bk if 'قبل ترحيل' in x['why']]
    T('pre-migration backup exists (unarchived, 884 XP)',len(pre)==1 and pre[0]['phyArch']==0 and pre[0]['xp']==884,bk)
    ov=pg.evaluate("ov()");st_phy=pg.evaluate("(()=>{const t=st(sj('phy'));return {cur:t.L.length,arch:t.A.length,rp:t.rp}})()")
    T('Physics current empty -> awaiting, archived kept',st_phy['cur']==0 and st_phy['arch']==3,st_phy)
    T('overall progress excludes archived (only Emb+His known totals)',ov['t']==12 and ov['d']==6,ov)
    pg.evaluate("sub='phy';go('subj')");txt=pg.inner_text('body')
    T('subject page shows Awaiting Lectures + archive section',('Awaiting Lectures' in txt) and ('المنهج المؤرشف (3)' in txt))
    # 3) PWA: manifest, SW, installability, offline
    time.sleep(1);pg.reload();ready();time.sleep(1.5)
    sw=pg.evaluate("navigator.serviceWorker.controller?navigator.serviceWorker.controller.scriptURL:null")
    T('service worker controlling page',sw and sw.endswith('/sw.js'),sw)
    cdp=ctx.new_cdp_session(pg);am=cdp.send('Page.getAppManifest');ie=cdp.send('Page.getInstallabilityErrors')
    T('manifest parsed without errors',not am.get('errors') and json.loads(am['data'])['display']=='standalone',am.get('errors'))
    T('installability errors empty',ie['installabilityErrors']==[],ie['installabilityErrors'])
    os.kill(int(open('/tmp/srv.pid').read()),signal.SIGTERM);time.sleep(.5)
    cdp.send('Network.enable');cdp.send('Network.emulateNetworkConditions',{'offline':True,'latency':0,'downloadThroughput':-1,'uploadThroughput':-1})
    pg.reload();ready();time.sleep(.3)
    off=pg.evaluate("({xp:xp(),online:navigator.onLine,ph:xp()>0})");btxt=pg.inner_text('body')
    T('offline (server stopped + network offline): page loads from cache, data intact, offline banner',off['xp']==884 and not off['online'] and 'غير متصل' in btxt,off)
    pg.evaluate("sub=null;go('home')");pg.evaluate("view='lect';LD='emb1';runGen('mini',['emb1'],{z:False})".replace('False','false'));time.sleep(.3)
    T('AI generation offline shows clear message',('يتطلب هذا الإجراء اتصالًا' in pg.inner_text('body')))
    pg.evaluate("go('subj')");pg.evaluate("sub='emb';go('subj')");T('study views work offline',('Embryology' in pg.inner_text('body')))
    cdp.send('Network.emulateNetworkConditions',{'offline':False,'latency':0,'downloadThroughput':-1,'uploadThroughput':-1})
    srv=subprocess.Popen(['python3','-m','http.server','8765','--bind','127.0.0.1'],cwd='/tmp/site',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    pg.reload();ready()
    # 4) add new lecture via UI (file) + title-only awaiting
    pg.evaluate("sub='phy';go('subj')")
    pg.fill('#nt','Mechanics 1 (new curriculum)')
    open('/tmp/mech.txt','w').write(('Newton laws describe force and motion. '*30)+'\n'+('Kinematics covers velocity and acceleration. '*20))
    pg.set_input_files('#nf','/tmp/mech.txt');pg.click('text=حفظ المحاضرة');time.sleep(.8)
    a=pg.evaluate("(()=>{const l=S.lectures.find(l=>l.n.startsWith('Mechanics 1'));return {st:l.st,s:l.s,files:l.f.length,ar:!!l.ar,cur:st(sj('phy')).L.length,R:st(sj('phy')).R.length,hasT:hasT(l)}})()")
    T('new lecture with file: Available, in Physics current curriculum, has text',a['st']=='todo' and a['s']=='phy' and not a['ar'] and a['files']==1 and a['hasT'],a)
    pg.fill('#nt','Mechanics 2 (not released)');pg.click('text=حفظ المحاضرة');time.sleep(.4)
    b2=pg.evaluate("(()=>{const l=S.lectures.find(l=>l.n.startsWith('Mechanics 2'));const t=st(sj('phy'));return {st:l.st,cur:t.L.length,R:t.R.length,done:t.d,rp:t.rp}})()")
    T('title-only lecture is Locked/Awaiting and excluded from progress',b2['st']=='locked' and b2['R']==1 and b2['cur']==2,b2)
    qv=pg.evaluate("(()=>{go('quests');return document.body.innerText})()")
    T('Quests list: locked + archived excluded, new available included',('Mechanics 1' in qv) and ('Mechanics 2' not in qv) and ('Lecture 3 — Mathematical' not in qv))
    # 5) version history
    lid=pg.evaluate("S.lectures.find(l=>l.n.startsWith('Mechanics 1')).id");qz0=pg.evaluate("S.qz.length")
    pg.evaluate(f"openL('{lid}')");open('/tmp/mech2.txt','w').write('REVISED: '+('Newton laws revised edition with extra content. '*40))
    pg.set_input_files('#vf','/tmp/mech2.txt');pg.click('text=رفع نسخة معدّلة');time.sleep(.8)
    v=pg.evaluate(f"(()=>{{const l=lec('{lid}');return {{ver:l.ver,vh:(l.vh||[]).length,cur:l.f[0].n,old:l.vh[0].files[0].n,oldText:l.vh[0].files[0].t.slice(0,20),n:S.lectures.filter(x=>x.n.startsWith('Mechanics 1')).length,qz:S.qz.length}}}})()")
    T('new version: same lecture (no duplicate), v2 current, v1 preserved, history intact',v['ver']==2 and v['vh']==1 and v['cur']=='mech2.txt' and v['old']=='mech.txt' and v['oldText'].startswith('Newton') and v['n']==1 and v['qz']==qz0,v)
    pg.click('text=عرض >> nth=0');time.sleep(.2)
    T('old version viewable',('Newton laws describe' in pg.inner_text('.rd >> nth=0')) or ('Newton laws describe' in pg.inner_text('body')))
    pg.click('text=جعلها الحالية');pg.click('text=تأكيد؟');time.sleep(.3)
    r=pg.evaluate(f"(()=>{{const l=lec('{lid}');return {{cur:l.f[0].n,ver:l.ver,vh:l.vh.length}}}})()")
    T('restore old version as current keeps both versions',r['cur']=='mech.txt' and r['vh']==1,r)
    # same-name re-upload must keep old copy (library path)
    pg.evaluate("go('lib')");pg.select_option('#us','phy');pg.select_option('#ul',lid);pg.select_option('#um','one')
    open('/tmp/mech.txt','w').write('SAME NAME NEW CONTENT. '*40);pg.set_input_files('#fi','/tmp/mech.txt');pg.click('text=رفع واستخراج النص');time.sleep(.8)
    r2=pg.evaluate(f"(()=>{{const l=lec('{lid}');return {{vh:l.vh.length,ver:l.ver,cur:l.f[0].t.slice(0,8)}}}})()")
    T('same-filename upload no longer overwrites silently (old kept as version)',r2['vh']==2 and r2['cur']=='SAME NAM',r2)
    # 6) archive toggle reversible
    pg.evaluate("sub='emb';go('subj')");pg.evaluate("arc('emb1')");pg.evaluate("arc('emb1')")
    e=pg.evaluate("(()=>{const l=lec('emb1');return {ar:!!l.ar,cur:st(sj('emb')).L.length}})()");T('archive/restore a current lecture',e['ar']==True and e['cur']==5,e)
    pg.evaluate("arc('emb1');arc('emb1')");T('restore returns to current',pg.evaluate("!lec('emb1').ar"))
    # 7) claim reward once, survive reload; level up; achievement once
    pg.evaluate("go('home')");pg.click('text=SAVE RESULT & +30 XP >> nth=0');pg.click('text=تأكيد؟') if pg.query_selector('text=تأكيد؟') else None
    c=pg.evaluate("({xp:xp(),lv:lv(xp()),lv10:S.ach.filter(a=>a.k=='lv10').length})")
    if c['xp']!=914:
        pg.evaluate("claim('t8')");c=pg.evaluate("({xp:xp(),lv:lv(xp()),lv10:S.ach.filter(a=>a.k=='lv10').length})")
    pg.reload();ready();pg.evaluate("claim('t8')")
    c2=pg.evaluate("({xp:xp(),lv:lv(xp()),lv10:S.ach.filter(a=>a.k=='lv10').length,tx:S.tx.filter(t=>t.k=='quiz:phy3:hard').length})")
    T('reward claimed once → 914 XP / Level 10 / achievement once, survives reload',c2['xp']==914 and c2['lv']==10 and c2['lv10']==1 and c2['tx']==1,c2)
    # 8) export + import
    pg.evaluate("go('save')");time.sleep(.3)
    with pg.expect_download() as d:pg.click('text=Export Full Backup JSON >> nth=0')
    path=d.value.path();ex=json.load(open(path))
    T('export file: v3, archive flags, versions, backups, 914 XP',ex['v']==3 and any(l.get('ar') for l in ex['lectures']) and any(l.get('vh') for l in ex['lectures']) and len(ex['_backups'])>=1 and sum(t['x'] for t in ex['tx'] if t['st']=='claimed')==914,{'v':ex['v'],'bk':len(ex['_backups'])})
    # old backup import (phase-2 format, no ar/v3) must not break new features
    seed=pg.evaluate("JSON.stringify((()=>{const d=seed();return d})())");old_exp=json.loads(seed);old_exp['v']=2
    pg.fill('#it',json.dumps(old_exp));pg.click('text=فحص الملف');time.sleep(.3)
    wtxt=pg.inner_text('body');T('importing older/less-progressed backup warns before replacing',('⚠️' in wtxt) and ('أقل' in wtxt or 'غير موجودة' in wtxt))
    for _ in range(3):
        btn=pg.query_selector('button:has-text("استبدال البيانات الحالية"), button:has-text("تأكيد ثانٍ"), button:has-text("تأكيد نهائي")')
        if btn:btn.click();time.sleep(.2)
    i=pg.evaluate("({xp:xp(),v:S.v,phyArch:S.lectures.filter(l=>l.s=='phy'&&l.ar).length,m3:S._m3})")
    T('old (v2) backup imported → migrated safely (Physics archived again, 884 XP as in that file)',i['v']==3 and i['phyArch']==3 and i['xp']==884 and i['m3'] is None,i)
    # restore the pre-import auto backup (914 XP state) from backup list
    pg.evaluate("ldBk0()");time.sleep(.2)
    idx=pg.evaluate("BKS.findIndex(b=>b.why.includes('قبل الاستيراد'))");pg.evaluate(f"cf='r{idx}';restore({idx})");time.sleep(.5)
    rs=pg.evaluate("({xp:xp(),lv:lv(xp()),l:S.lectures.length,ver:S.lectures.filter(l=>l.vh&&l.vh.length).length})")
    T('restore pre-import backup → 914 XP, Level 10, lectures + versions back',rs['xp']==914 and rs['lv']==10 and rs['ver']>=1,rs)
    # 9) responsive / overflow audit
    views=['home','quests','subj','lib','arena','boss','rev','prof','hist','set','save']
    bad=[]
    for w,hh in((360,640),(320,568),(412,915)):
        pg.set_viewport_size({'width':w,'height':hh})
        for vv in views:
            pg.evaluate(f"sub=null;go('{vv}')");sw_=pg.evaluate("document.documentElement.scrollWidth-window.innerWidth")
            if sw_>1:bad.append((w,vv,sw_))
        pg.evaluate("sub='phy';go('subj')");pg.evaluate("document.querySelector('details')&&(document.querySelector('details').open=true)")
        for nm,js in(('subject-detail',"sub='phy';go('subj')"),('lecture',f"openL('{lid}')"),('qrev',"RV='q5';go('qrev')")):
            pg.evaluate(js);s2=pg.evaluate("document.documentElement.scrollWidth-window.innerWidth")
            if s2>1:bad.append((w,nm,s2))
        pg.evaluate("Q={v:'arena',kind:'mini',lid:'emb1',lids:['emb1'],qs:[{q:'A very long question text '+'x'.repeat(200)+' '+'word '.repeat(60),o:['option '+'y'.repeat(150),'short','c','d'],a:1,ex:'z',mx:'z'}],ans:[-1],i:0,sub:false,saved:false,aid:'zz',cov:{tot:1,used:1,fail:0,part:false,bad:[]}};go('arena')")
        s3=pg.evaluate("document.documentElement.scrollWidth-window.innerWidth");
        if s3>1:bad.append((w,'quiz',s3))
        pg.evaluate("Q=null")
    T('no horizontal overflow on 320/360/412px across all pages incl. lecture, archive, quiz',bad==[],bad)
    # nav buttons size
    sizes=pg.evaluate("[...document.querySelectorAll('nav button')].map(b=>[Math.round(b.getBoundingClientRect().width),Math.round(b.getBoundingClientRect().height)])")
    T('nav buttons tappable (>=40px tall)',all(h>=40 for w,h in sizes),sizes[:3])
    b.close();srv.terminate()
print('\n'.join(R));print('console errors:',[e for e in errs if 'ERR_INTERNET' not in e and 'Failed to load resource' not in e and 'net::' not in e][:8])
