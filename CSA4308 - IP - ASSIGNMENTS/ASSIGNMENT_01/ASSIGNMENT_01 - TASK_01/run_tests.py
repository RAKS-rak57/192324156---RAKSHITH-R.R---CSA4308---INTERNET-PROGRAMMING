import subprocess,time,json
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python','-m','http.server','8000','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
R=[];u='http://127.0.0.1:8000/'
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':960,'height':720},geolocation={'latitude':13.08,'longitude':80.27},permissions=['geolocation'])
    g=c.new_page(); errs=[]; g.on('pageerror',lambda e:errs.append(str(e)))
    g.goto(u); g.wait_for_timeout(1500); g.screenshot(path='screenshots/1_home.png',full_page=True)
    g.drag_and_drop('li[draggable]','#shelf'); g.click('#locate'); g.click('summary'); g.wait_for_timeout(500)
    R.append(('Drag and drop a book to the shelf',g.inner_text('#shelf')))
    R.append(('Geolocation (test coordinates)',g.inner_text('#where')))
    R.append(('Video loads','Duration %.0f s'%g.eval_on_selector('video','v=>v.duration')))
    g.locator('main section').nth(3).screenshot(path='screenshots/2_dragdrop_geo.png')
    g.goto(u+'register.html'); g.click('button')
    R.append(('Submit empty form',g.eval_on_selector('[name=name]','e=>e.validationMessage')))
    g.fill('[name=name]','Test Member'); g.fill('[name=email]','wrong'); g.fill('[name=phone]','9876543210'); g.click('button')
    R.append(('Invalid email',g.eval_on_selector('[name=email]','e=>e.validationMessage')))
    g.screenshot(path='screenshots/3_form.png',full_page=True)
    g.fill('[name=email]','test@example.com'); g.click('button')
    R.append(('Valid registration',g.inner_text('#msg')))
    g.screenshot(path='screenshots/4_registered.png',full_page=True)
    g.reload(); R.append(('Reload page (localStorage)',g.inner_text('#msg')))
    g.set_viewport_size({'width':390,'height':844}); g.goto(u); g.wait_for_timeout(1000); g.screenshot(path='screenshots/5_mobile.png')
    R.append(('JavaScript errors',str(len(errs))))
finally: s.terminate()
json.dump(R,open('results.json','w'));print(R)
