import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8774','--bind','127.0.0.1'],cwd='/tmp/newsite',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:8774/index.html'
def ready(pg):pg.wait_for_function("typeof S!=='undefined'&&S&&document.querySelector('nav')",timeout=15000)
with sync_playwright() as p:
    b=p.chromium.launch()
    for label,extra in(('context.set_offline only',False),('context.set_offline AFTER opening an extra CDP session (what my old test did)',True)):
        ctx=b.new_context();pg=ctx.new_page();pg.goto(U);ready(pg);time.sleep(1.5);pg.reload();ready(pg)
        if extra:
            c=ctx.new_cdp_session(pg);c.send('Page.getInstallabilityErrors')
        ctx.set_offline(True);pg.reload();ready(pg)
        print(label,'-> navigator.onLine =',pg.evaluate('navigator.onLine'),'| xp =',pg.evaluate('xp()'),'| banner =',pg.evaluate("document.body.innerText.includes('غير متصل')"))
        ctx.close()
    b.close()
srv.terminate()
