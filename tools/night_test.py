"""Check the live residence walk in daylight, twilight, at night, then daylight.

The night bake must stay off the critical path at noon. An absent optional map
must leave a functioning viewer, with no changes to the position in the URL.
"""
from pathlib import Path
import io, json, sys, math
from urllib.parse import parse_qs,urlparse
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

base=next((s for s in sys.argv[1:] if s.startswith('http')), 'http://127.0.0.1:5281').rstrip('/')+'/'
keys=[k for k in sys.argv[1:] if k in ('willow2','jun2')] or ['willow2','jun2']
poses=json.loads(Path('src/angles.json').read_text())
Path('qa').mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.connect_over_cdp('http://127.0.0.1:9482')
    tests=[(k,'normal') for k in keys]
    if '--failures' in sys.argv:tests += [('willow2','dropped'),('jun2','lite')]
    for key,mode in tests:
        row=poses[key]
        cam=[row[k] for k in ['x','y','yaw','pitch']]
        slug='#park=east&view='+('20' if key.startswith('willow') else '21')+'&mode=walk&at='+','.join(map(str,cam))+'&zoom=0.95238'
        url=base+slug
        ctx=browser.new_context(viewport=dict(width=824,height=618),device_scale_factor=1,reduced_motion='reduce')
        if mode=='lite':
            ctx.add_init_script("""Object.defineProperty(navigator,'connection',{value:{saveData:true}})
                                   Object.defineProperty(navigator,'deviceMemory',{value:2})""")
        issue=[]
        requests=[]
        if mode=='dropped':ctx.route('**/east-lamps.png*',lambda r:r.abort())
        page=ctx.new_page()
        page.set_default_timeout(220000)
        page.on("pageerror",lambda error:issue.append(str(error)))
        def console(msg):
            if msg.type=='error' and (mode!='dropped' or 'net::ERR_FAILED' not in msg.text):
                issue.append(msg.text[:530])
        page.on("console",console)
        page.on("request",lambda req:requests.append(req.url) if 'east-lamps.png' in req.url else None)
        def position():
            q=parse_qs(urlparse(page.url).fragment)
            assert q.get('mode')==['walk'],page.url
            at=list(map(float,q['at'][0].split(',')))
            assert max(abs(a-b) for a,b in zip(cam,at))<.007,(cam,at)
            assert abs(float(q['zoom'][0])-.95238)<.0001
        def shot(num,tag):
            btn=page.locator('#lights button').nth(num)
            if btn.get_attribute('aria-pressed')!='true':btn.click()
            page.wait_for_function('i=>document.querySelectorAll("#lights button")[i].getAttribute("aria-pressed")==="true"',arg=num)
            page.mouse.move(1,1)
            if num and mode=='normal':
                page.wait_for_function("""()=>performance.getEntriesByType('resource').some(q=>q.name.includes('east-lamps.png')&&q.responseEnd>0)""")
            page.evaluate('()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok()))))')
            page.wait_for_timeout(230)
            position()
            image=page.screenshot(path='qa/lighting-'+key+'-'+mode+'-'+tag+'.png',timeout=160000)
            return np.array(Image.open(io.BytesIO(image)).convert('RGB'),dtype='i2')[108:447,45:780,:]
        try:
            page.goto(url,wait_until='domcontentloaded')
            page.wait_for_selector('body.walking[data-ready=true]')
            page.wait_for_function("document.querySelector('#lights button').getAttribute('aria-pressed')==='true'")
            day=shot(0,'day')
            assert not requests,requests
            dusk=shot(1,'dusk')
            night=shot(2,'night')
            day2=shot(0,'return')
            assert len(requests)==(0 if mode=='lite' else 1) or (mode=='dropped' and 1<=len(requests)<=2),requests
            changes=[float(np.abs(a-b).mean()) for a,b in ((dusk,day),(night,dusk),(night,day),(day2,day))]
            print('Lighting',key,mode,'samples',len(requests),'changes',np.round(changes,2),'levels',np.round([a.mean() for a in (day,dusk,night)],1),flush=True)
            assert min(changes[:3])>4 and changes[3]<1.3
            assert night.std()>21 and day.std()>20
            assert not issue,issue
        finally:
            ctx.close()
print('NIGHT WALK PASS')
