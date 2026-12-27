"""Browser regression checks for navigation, spherical projection, fallbacks,
touch controls, shared camera orientation and the switch to a manual walk."""
import argparse, json, math
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
from PIL import Image
from io import BytesIO
import numpy as np

parser=argparse.ArgumentParser()
parser.add_argument("url",nargs="?",default="http://127.0.0.1:5281")
parser.add_argument("--engine",choices=['chromium','webkit'],default='chromium')
parser.add_argument("--partial",action='store_true')
parser.add_argument("--cpu",action='store_true')
parser.add_argument("--handover",action='store_true')
parser.add_argument("--recovery",action='store_true')
args=parser.parse_args()
url=args.url.rstrip('/')+'/'
poses=json.loads(Path("src/angles.json").read_text())
keys=list(poses)
tag=args.engine+('-cpu' if args.cpu else '')
def compare(png,frame):
    # Compare the projection actually shown by the browser, with the controls
    # temporarily hidden. This checks the sign of yaw and avoids a spurious
    # pass when the GLSL compiler reports an error but still creates a canvas.
    def raster(p):
        return np.asarray(Image.open(p).convert("RGB").resize((360,270),Image.Resampling.LANCZOS),dtype='f')
    actual=raster(BytesIO(png))
    expected=raster(frame)
    error=np.abs(actual-expected)
    return tuple(round(float(q),3) for q in (error.mean(),np.mean(error>24)))
def params():
    return parse_qs(urlparse(page.url).fragment)
def pose():
    return [float(v) for v in params()['look'][0].split(',')]
def wait_view(key):
    page.wait_for_function("""key=>location.hash.startsWith('#around='+key+'&') &&
     document.querySelector('dialog[open]#lookaround')?.dataset.phase==='ready' &&
     document.querySelector('#aroundView canvas')?.width>200""",arg=key)
    page.wait_for_timeout(215)
def shot(suffix):
    page.wait_for_timeout(350)
    page.screenshot(path="qa/around-"+tag+"-"+suffix+".png")
def click(s):
    page.locator(s).click()
def ready():
    page.wait_for_selector('body[data-ready=true]')
with sync_playwright() as api:
    webkit=args.engine=='webkit'
    if webkit:
        browser=api.webkit.launch()
        profile=api.devices['iPhone 14'].copy()
        profile.update(device_scale_factor=1)
        ctx=browser.new_context(**profile,reduced_motion='reduce')
    else:
        browser=api.chromium.connect_over_cdp("http://127.0.0.1:9482")
        ctx=browser.new_context(viewport=dict(width=960,height=720),has_touch=True,reduced_motion='reduce',device_scale_factor=1)
    try:
        if args.cpu:
            ctx.add_init_script("""const actual=HTMLCanvasElement.prototype.getContext;
              HTMLCanvasElement.prototype.getContext=function(k,...opts){
                if(k.startsWith('webgl'))return null
                return actual.call(this,k,...opts)
              }""")
        page=ctx.new_page()
        page.set_default_timeout(68000)
        errors=[]
        seen=[]
        page.on('pageerror',lambda err:errors.append(str(err)))
        page.on('request',lambda req:seen.append(urlparse(req.url).path))
        page.on('console',lambda msg:print('console',msg.text[:140],flush=True) if msg.type=='error' else None)
        page.goto(url+'#around=willow0',wait_until='domcontentloaded')
        wait_view('willow0')
        page.wait_for_function('document.querySelector("#aroundMessage").hidden')
        device=page.locator('#lookaround').get_attribute("data-device")
        if args.cpu:assert device=="canvas"
        assert not any(s.endswith(('.glb','.mp4')) for s in seen),seen
        print('Direct view',device,tag,'independent of MP4 and GLB',flush=True)
        shot('start')
        if not webkit:
            hidden=page.add_style_tag(content='#lookaround:after, .aroundTop, .aroundBottom, #aroundMessage{display:none!important}')
            tests=['willow0'] if args.partial or args.cpu else keys
            for k in tests:
                if k!='willow0':
                    page.keyboard.press("PageDown")
                    wait_view(k)
                frame=Path('build/runs')/(k[:-1]+'-%04d.png'%poses[k]['index'])
                if frame.exists():
                    e,p=compare(page.screenshot(),frame)
                    print('Browser projection',k,e,p,flush=True)
                    assert e<9.5 and p<.098,(k,e,p)
            hidden.evaluate('e=>e.remove()')
            if len(tests)>1:
                click('#aroundNext')
                wait_view('willow0')
        value=pose()
        page.keyboard.press("ArrowRight")
        page.keyboard.press("ArrowUp")
        page.keyboard.press("+")
        t=pose()
        assert t[0]<value[0] and t[1]>value[1] and t[2]<value[2],(value,t)
        click('#aroundReset')
        assert pose()==value
        page.set_viewport_size({'width':390,'height':844})
        page.mouse.move(180,385)
        page.mouse.down()
        page.mouse.move(249,328,steps=8)
        page.mouse.up()
        page.wait_for_timeout(260)
        assert pose()!=value
        shifted=pose()
        page.reload(wait_until='domcontentloaded')
        wait_view('willow0')
        assert pose()==shifted
        page.wait_for_function("document.querySelector('#aroundMessage').hidden")
        shot('shared')
        page.set_viewport_size({'width':844,'height':390})
        shot('landscape')
        if args.recovery:
            block=lambda route:route.abort()
            page.route("**/around/*.webp*",block)
            page.reload(wait_until='domcontentloaded')
            page.wait_for_selector('#aroundRetry')
            page.unroute("**/around/*.webp*",block)
            click('#aroundRetry')
            wait_view('willow0')
            print("Recovered from blocked requests",flush=True)
        if not args.partial:
            click('#aroundPrev')
            wait_view('jun3')
            for i in range(4):
                click('#aroundNext')
            wait_view('willow3')
            click('#aroundPrev')
            wait_view('willow2')
            page.set_viewport_size({'width':1340,'height':843})
            shot('booth')
        if not webkit:
            page.keyboard.press('Escape')
            ready()
            assert not page.locator('#lookaround').is_visible()
            assert params()['route']==['willow']
            current=page.url
            if page.locator('#openAround').is_visible():
                click('#openAround')
                expect='willow0' if args.partial else 'willow2'
                wait_view(expect)
                click('#aroundBack')
                assert current==page.url,(current,page.url)
                print('Returned to',current,flush=True)
        if args.handover and not args.cpu and not args.partial:
            page.goto(url+'#around=jun2&look=0.3456,-0.1245,0.8500')
            wait_view('jun2')
            click('#aroundWalk')
            page.wait_for_selector('body.walking[data-ready=true]')
            x,y,yaw,pitch=map(float,params()['at'][0].split(','))
            assert math.hypot(x-poses['jun2']['x'],y-poses['jun2']['y'])<.026
            assert abs(yaw-.3456)+abs(pitch+.1245)<.0002
            assert abs(float(params()['zoom'][0])-.85)<1e-5
            assert page.locator('#poster').get_attribute('src').startswith('data:image/')
            print('HANDOVER PASS',x,y,yaw,pitch,flush=True)
        assert not errors,errors
        print('AROUND PASS',tag,flush=True)
    finally:
        ctx.close()
        if webkit:browser.close()

