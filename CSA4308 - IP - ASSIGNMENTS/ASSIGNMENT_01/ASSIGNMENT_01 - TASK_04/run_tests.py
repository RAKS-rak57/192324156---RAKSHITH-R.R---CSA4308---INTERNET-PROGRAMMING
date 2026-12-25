import json
from pathlib import Path
from playwright.sync_api import sync_playwright
R=[]
SEEK='t=>document.getAnimations().filter(a=>a.animationName).forEach(a=>{a.pause();a.currentTime=t})'
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':960,'height':720})
    g.goto((Path(__file__).parent.resolve()/'site/index.html').as_uri()); g.wait_for_timeout(500)
    names=g.evaluate('document.getAnimations().map(a=>a.animationName)')
    for n in ['bounce','spin','pulse','colour','scroll']: R.append((f'@keyframes {n} is running','Pass' if n in names else 'Fail'))
    css=lambda s,q='transform': g.eval_on_selector(s,f'e=>getComputedStyle(e).getPropertyValue("{q}")')
    for c in ['translate','rotate','scale','skew','matrix','rx','ry','tz']:
        R.append((f'Transform .{c} applied','Pass' if css('.'+c)!='none' else 'Fail'))
    g.evaluate(SEEK,6000); g.screenshot(path='screenshots/1_home_marquee.png')
    g.locator('#t2d').screenshot(path='screenshots/2_transforms_2d.png')
    g.locator('#t3d').screenshot(path='screenshots/3_transforms_3d.png')
    g.locator('#trans').screenshot(path='screenshots/4_before_hover.png')
    g.hover('#c1'); g.wait_for_timeout(900); g.locator('#trans').screenshot(path='screenshots/5_after_hover.png')
    R.append(('Hover transition changes colour','Pass' if css('#c1','background-color')=='rgb(244, 114, 182)' else 'Fail'))
    g.mouse.move(0,0)
    for i,t in enumerate([0,600,1500],1):
        g.evaluate(SEEK,t); g.locator('#anim').screenshot(path=f'screenshots/{5+i}_animation_{t}ms.png')
    g.emulate_media(reduced_motion='reduce'); g.wait_for_timeout(300)
    R.append(('Reduced-motion stops animations','Pass' if css('.spin','animation-name')=='none' else 'Fail'))
    b.close()
json.dump(R,open('results.json','w')); print(R)
