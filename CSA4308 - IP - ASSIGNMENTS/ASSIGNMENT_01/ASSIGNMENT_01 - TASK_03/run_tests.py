import json
from pathlib import Path
from playwright.sync_api import sync_playwright
R=[]
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':960,'height':720})
    g.goto((Path(__file__).parent.resolve()/'site/index.html').as_uri()); g.wait_for_timeout(600)
    g.screenshot(path='screenshots/1_hero.png')
    for n,s in [('2_shadows','#menu'),('3_borders','#offer'),('4_colours','#colors'),('5_text_effects','#effects')]:
        g.locator(s).screenshot(path=f'screenshots/{n}.png')
    for name,sel,prop,word in [('Layered background','.hero','background-image','radial-gradient'),('Text shadow','.hero h1','text-shadow','rgba'),('Box shadow (inset)','.card.inset','box-shadow','inset'),('Image border','.frame','border-image-source','frame.svg'),('Gradient border','.gradient-border','border-image-source','linear-gradient'),('RGBA transparency','.c3','background-color','0.55'),('Gradient text','.gradient-text','background-clip','text'),('Ellipsis','.ellipsis','text-overflow','ellipsis'),('Long word wrapping','.wrap','overflow-wrap','break-word')]:
        v=g.eval_on_selector(sel,f'e=>getComputedStyle(e).getPropertyValue("{prop}")'); R.append((name,prop,'Pass' if word in v else 'Fail'))
    g.hover('.button'); g.wait_for_timeout(400)
    t=g.eval_on_selector('.button','e=>getComputedStyle(e).transform'); R.append(('Hover transform','transform','Pass' if t!='none' else 'Fail'))
    g.set_viewport_size({'width':390,'height':844}); g.mouse.move(0,0); g.evaluate('scrollTo(0,0)'); g.wait_for_timeout(400); g.screenshot(path='screenshots/6_mobile.png')
    b.close()
json.dump(R,open('results.json','w')); print(R)
