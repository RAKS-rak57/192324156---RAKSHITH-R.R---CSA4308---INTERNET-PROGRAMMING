import json
from pathlib import Path
from playwright.sync_api import sync_playwright
R=[]
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':960,'height':720})
    g.goto((Path(__file__).parent.resolve()/'site/index.html').as_uri()); g.wait_for_timeout(500)
    g.screenshot(path='screenshots/1_home.png')
    g.locator('#work').screenshot(path='screenshots/2_gallery.png')
    g.locator('#rates').screenshot(path='screenshots/3_rates.png')
    g.locator('#demo').screenshot(path='screenshots/4_cascade.png')
    def css(s,prop): return g.eval_on_selector(s,f'e=>getComputedStyle(e).getPropertyValue("{prop}")')
    for n,s,exp in [(1,'#t1','rgb(128, 128, 128)'),(2,'#t2','rgb(0, 0, 255)'),(3,'#t3','rgb(0, 128, 128)'),(4,'#special','rgb(128, 0, 128)'),(5,'#t5','rgb(165, 42, 42)'),(6,'#t6','rgb(0, 128, 0)'),(7,'#t7','rgb(255, 0, 0)'),(8,'#t8','rgb(128, 128, 128)'),(9,'#t9','rgb(0, 100, 0)')]:
        got=css(s,'color'); R.append((f'Case {n}: colour',exp,got,'Pass' if got==exp else 'Fail'))
    for n,s,prop,exp in [('9','#t9','border-top-style','none'),('10','#t10','border-top-style','solid'),('Embedded over external h2','#work h2','color','rgb(139, 69, 19)')]:
        got=css(s,prop); R.append((f'Case {n}: {prop}' if n.isdigit() else n,exp,got,'Pass' if got==exp else 'Fail'))
    g.set_viewport_size({'width':390,'height':844}); g.screenshot(path='screenshots/5_mobile.png')
    b.close()
json.dump(R,open('results.json','w'))
for r in R: print(r)
