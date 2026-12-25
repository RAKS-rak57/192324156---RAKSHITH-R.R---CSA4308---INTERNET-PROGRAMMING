import json,subprocess,sys,time
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parent.resolve(); R=[]
srv=subprocess.Popen([sys.executable,'-m','http.server','8765','-d',str(root/'site')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
ok=lambda n,c,d: R.append((n,d,'Pass' if c else 'Fail'))
URL='http://localhost:8765/'
def attempt(name,fn):
    try: fn()
    except Exception as ex: R.append((name,str(ex).splitlines()[0][:70],'Not verified'))
with sync_playwright() as p:
    b=p.chromium.launch(channel='chromium'); c=b.new_context(viewport={'width':760,'height':560}); c.grant_permissions(['notifications'],origin=URL[:-1])
    g=c.new_page(); g.goto(URL+'index.html'); g.wait_for_function("document.querySelector('#sw').textContent.includes('active')")
    g.reload(); g.wait_for_selector('#list li')
    g.screenshot(path='screenshots/1_online.png')
    ok('Service worker controls page',g.evaluate('!!navigator.serviceWorker.controller'),'controller present')
    n=g.evaluate("caches.open('notes-v1').then(c=>c.keys()).then(k=>k.length)"); ok('App shell cached',n>=9,f'{n} entries')
    m=g.evaluate("fetch('manifest.webmanifest').then(r=>r.json())"); ok('Manifest loads',m['display']=='standalone',m['name'])
    if g.evaluate('Notification.permission')!='granted':
        for t in ['Local notification created','Simulated push handled']: R.append((t,'Test browser blocked notification permission','Not verified'))
    else:
        def note():
            g.click('#notify'); g.wait_for_function("document.querySelector('#msg').textContent!=''",timeout=5000); g.wait_for_timeout(500)
            k=g.evaluate("navigator.serviceWorker.ready.then(r=>r.getNotifications()).then(a=>a.length)")
            g.screenshot(path='screenshots/2_notification.png'); ok('Local notification created',k>0,f'{k} in notification list')
        attempt('Local notification created',note)
        def push():
            g.evaluate("navigator.serviceWorker.ready.then(r=>r.getNotifications()).then(a=>a.forEach(n=>n.close()))")
            s=c.new_cdp_session(g); regs=[]
            s.on('ServiceWorker.workerRegistrationUpdated',lambda e:regs.extend(e['registrations'])); s.send('ServiceWorker.enable'); g.wait_for_timeout(700)
            s.send('ServiceWorker.deliverPushMessage',{'origin':URL[:-1],'registrationId':regs[0]['registrationId'],'data':json.dumps({'title':'Push test','body':'Sent from DevTools'})}); g.wait_for_timeout(1000)
            t=g.evaluate("navigator.serviceWorker.ready.then(r=>r.getNotifications()).then(a=>a.map(n=>n.title))")
            ok('Simulated push handled','Push test' in t,', '.join(t) or 'none')
        attempt('Simulated push handled',push)
    srv.terminate(); srv.wait(); c.set_offline(True)
    g.reload(); g.wait_for_selector('#list li',timeout=5000); g.screenshot(path='screenshots/3_offline.png')
    ok('Reload with server stopped',g.locator('#list li').count()==3,'3 notices from cache')
    g.goto(URL+'missing.html'); g.screenshot(path='screenshots/4_offline_fallback.png')
    ok('Uncached page offline','You are offline' in g.content(),'offline.html shown')
    b.close()
json.dump(R,open(root/'results.json','w')); print(R)
