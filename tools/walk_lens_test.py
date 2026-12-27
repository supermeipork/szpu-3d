"""Exercise the actual transition from a turned panorama to a live walk."""
import math,sys
from pathlib import Path
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright

base=(sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:5281").rstrip('/')+'/'
with sync_playwright() as api:
    browser=api.chromium.connect_over_cdp("http://127.0.0.1:9482")
    ctx=browser.new_context(viewport=dict(width=840,height=630),device_scale_factor=1,has_touch=True,reduced_motion='reduce')
    page=ctx.new_page()
    page.set_default_timeout(140000)
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.on('console',lambda msg:errors.append(msg.text[:500]) if msg.type=='error' else None)
    def params():
        return parse_qs(urlparse(page.url).fragment)
    def pose():
        return list(map(float,params()['at'][0].split(',')))
    def moving():
        page.wait_for_selector('body.walking[data-ready=true]')
    def zoom_between(low,high):
        page.wait_for_function("""([low,high])=>{
           const zoom=Number(new URLSearchParams(location.hash.slice(1)).get("zoom"))
           return low<zoom && zoom<high
        }""",arg=[low,high])
    try:
        page.goto(base+'#around=jun2&look=-0.5333,0.0512,0.626',wait_until='domcontentloaded')
        page.wait_for_selector('#lookaround[data-phase=ready]')
        page.wait_for_function("document.querySelector('#aroundMessage').hidden")
        page.locator('#aroundWalk').click()
        page.wait_for_function("document.querySelector('#poster').src.startsWith('data:image/')")
        moving()
        a=pose()
        assert math.hypot(a[0]+204.949175,a[1]-219.15237)<.025
        assert abs(a[2]+.5333)<.0002 and abs(a[3]-.0512)<.0002
        zoom_between(.6259,.6261)
        print("Manual handover",a,"lens",params()['zoom'][0],flush=True)
        page.mouse.move(366,240)
        page.mouse.down()
        page.mouse.move(468,273)
        page.mouse.up()
        page.wait_for_function("""()=>Number(new URLSearchParams(location.hash.slice(1)).get("at").split(',')[2])>-.42""")
        b=pose()
        assert b[3]>a[3] and b[:2]==a[:2],(a,b)
        page.mouse.wheel(0,-200)
        zoom_between(.489,.5)
        page.keyboard.press('-')
        zoom_between(.594,.61)
        print("Drag, wheel and keyboard zoom",b,params()['zoom'],flush=True)
        cdp=ctx.new_cdp_session(page)
        def pinch(delta):
            cdp.send('Input.dispatchTouchEvent',dict(type='touchStart' if not delta else 'touchMove',touchPoints=[
                dict(x=350-delta,y=240,id=1),dict(x=490+delta,y=240,id=2)]))
        pinch(0)
        pinch(28)
        cdp.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
        zoom_between(.41,.45)
        saved=params()
        print("Pinch",saved['zoom'],flush=True)
        page.reload(wait_until='domcontentloaded')
        moving()
        assert saved.get('at')==params()['at'] and saved['zoom']==params()['zoom'],(saved,params())
        page.keyboard.press('Home')
        page.wait_for_function('()=>!location.hash.includes("zoom=")')
        assert not errors,errors
        print('WALK LENS PASS',flush=True)
    finally:
        ctx.close()
