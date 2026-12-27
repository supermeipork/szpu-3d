"""Exercise the actual before/after divider, sharing and fallback images."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from io import BytesIO
from PIL import Image
import argparse, json, numpy as np
from unpack_survey import unpack

parser=argparse.ArgumentParser()
parser.add_argument("url",nargs="?",default="http://127.0.0.1:5281")
parser.add_argument("--engine",choices=['chromium','webkit'],default="chromium")
parser.add_argument("--failures",action='store_true')
parser.add_argument("--handover",action='store_true')
args=parser.parse_args()
url=args.url.rstrip("/")+"/"
slugs=list(json.loads(Path('src/plates.json').read_text()))
catalog={d["slug"]:d for d in json.loads(Path("src/catalog.json").read_text())}
def ready(item):
    page.wait_for_function("""key=>location.hash.startsWith('#match='+key) &&
        document.querySelector('#pair[open][data-phase=ready]') &&
        document.querySelectorAll('#pairImages img').length===2""",arg=item)
    page.evaluate("()=>document.fonts.ready")
    page.wait_for_timeout(100)
def click(selector):
    page.locator(selector).click()
def params():
    return parse_qs(urlparse(page.url).fragment)
def shot(name):
    page.screenshot(path='qa/pair-'+args.engine+'-'+name+'.png')
def verify(slug):
    panel=page.locator('#pairFrame')
    rect=panel.bounding_box()
    item=catalog[slug]
    assert abs(rect['width']*item['height']/item['width']-rect['height'])<1.2
    assert page.locator('.pairPhoto').evaluate('(img)=>img.naturalWidth')==item['width']
    assert page.locator('.pairModel').evaluate('(img)=>img.naturalWidth')==item['width']
    assert page.locator('#pairTitle').inner_text()==item['name']
    splits=page.add_style_tag(content="#pairFrame .seam,#pairFrame:after,#pairFrame:before {display:none!important}")
    actual=Image.open(BytesIO(panel.screenshot())).convert("RGB")
    w,h=actual.size
    decoded=Image.open(BytesIO(unpack(Path("public/survey")/(slug+".glb"),item)[1])).convert('RGB')
    rendered=Image.open("public/pairs/"+slug+".webp").convert('RGB')
    # Avoid the centre 6% and screen-edge raster rounding. Confirm the
    # left and right are the right sources and neither one is stretched.
    def sample(img,side):
        im=img.resize((300,200),Image.Resampling.LANCZOS)
        x=154 if side else 4
        return np.asarray(im,dtype=np.float32)[4:-4,x:x+142]
    for side,image in enumerate([decoded,rendered]):
        delta=abs(sample(actual,side)-sample(image,side)).mean()
        cross=abs(sample(actual,side)-sample(decoded if side else rendered,side)).mean()
        print('SPLIT',slug,side,(w,h),round(float(delta),2),round(float(cross),2),flush=True)
        assert delta<14 and delta*1.5<cross,(delta,cross)
    splits.evaluate('s=>s.remove()')
def recover():
    block=lambda route:route.abort()
    page.route("**/pairs/*.webp*",block)
    page.reload(wait_until='domcontentloaded')
    page.wait_for_selector("#pairRetry")
    page.unroute("**/pairs/*.webp*",block)
    page.route("**/survey/*.glb*",block)
    click("#pairRetry")
    ready("willow")
    assert page.locator('.pairPhoto').evaluate('(img)=>img.naturalWidth')==1308
    page.unroute("**/survey/*.glb*",block)
    print('PASS network failure and photo fallback',flush=True)
with sync_playwright() as api:
    webkit=args.engine=='webkit'
    if webkit:
        browser=api.webkit.launch()
        profile=api.devices["iPhone 14"].copy()
        profile.update(device_scale_factor=1)
    else:
        browser=api.chromium.connect_over_cdp("http://127.0.0.1:9482")
        profile=dict(viewport=dict(width=1272,height=844),has_touch=True,device_scale_factor=1)
    if not webkit:profile.update(permissions=['clipboard-write','clipboard-read'])
    ctx=browser.new_context(**profile,reduced_motion='reduce')
    try:
        page=ctx.new_page()
        page.set_default_timeout(60000)
        errors=[]
        paths=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("request",lambda r:paths.append(urlparse(r.url).path))
        page.goto(url+'#match=willow',wait_until='domcontentloaded')
        ready("willow")
        assert not any(p.startswith('/models/') and p.endswith('.glb') or p.endswith('.mp4') for p in paths)
        for slug in slugs:
            ready(slug)
            if slug in ('jun','willow','gate','chongli','residence'):shot(slug)
            if not webkit: verify(slug)
            click("#pairNext")
        ready("willow")
        page.keyboard.press('Home')
        assert params()['split']==['0']
        page.keyboard.press('End')
        assert params()['split']==['1000']
        page.keyboard.press('ArrowLeft')
        assert params()['split']==['980']
        page.keyboard.press('0')
        assert params().get('split',['500'])==['500']
        area=page.locator('#pairFrame').bounding_box()
        x,y=area['x']+area['width']/2,area['y']+area['height']/2
        page.mouse.move(x,y)
        page.mouse.down()
        page.mouse.move(x+area['width']*.23,y,steps=5)
        page.mouse.up()
        page.wait_for_timeout(180)
        print("Pointer",area,page.locator('#pairFrame').get_attribute('data-layout'),page.locator('#pairFrame').get_attribute('aria-valuenow'),params(),flush=True)
        assert 720<=int(params().get('split',[-1])[0])<=740,params()
        click('#pairPlus')
        assert 'crop' in params()
        before=page.url
        page.reload(wait_until='domcontentloaded')
        ready('willow')
        assert before==page.url,(before,page.url)
        click('#pairScale')
        assert not 'crop' in params()
        if args.failures:recover()
        page.set_viewport_size(dict(width=390,height=844))
        page.wait_for_selector('#pairChange')
        if page.locator("#pairFrame").get_attribute("data-layout")!="stack":
            click('#pairChange')
        page.wait_for_selector('#pairFrame[data-layout=stack]')
        bounds=page.evaluate("['.pairClip','.pairRight'].map(k=>document.querySelector(k).getBoundingClientRect().toJSON())")
        a,b=bounds
        assert abs(a['height']-b['height'])<.01 and a['bottom']+16<b['top'] and a["width"]>240
        click('#pairPlus')
        assert page.evaluate("document.querySelector('.pairPhoto').clientWidth===document.querySelector('.pairModel').clientWidth")
        click('#pairScale')
        click('#pairChange')
        page.wait_for_selector('#pairFrame[data-layout=split]')
        click('#pairChange')
        page.wait_for_selector('#pairFrame[data-layout=stack]')
        click('#pairNext')
        ready("jun")
        shot("portrait")
        page.set_viewport_size(dict(width=844,height=390))
        page.wait_for_timeout(300)
        shot("landscape")
        click('#pairBack')
        page.wait_for_selector("body[data-ready=true]")
        assert params()['photo']==['jun']
        page.set_viewport_size(dict(width=390,height=844))
        page.wait_for_timeout(150)
        click('#comparePhoto')
        ready('jun')
        click('#pairPrev')
        ready('willow')
        click('#pairNext')
        click('#pairNext')
        click('#pairNext')
        ready("residence")
        click('#pairBack')
        page.wait_for_selector("body[data-ready=true]")
        assert params()['photo']==['residence']
        click('#comparePhoto')
        ready("residence")
        if args.handover:
            click('#pairExplore')
            page.wait_for_selector('body[data-ready=true][data-view=model]')
            assert params()['view']==[str(catalog['residence']['view'])]
            assert params()['aligned']==['residence']
            before=page.url
            page.reload(wait_until='domcontentloaded')
            page.wait_for_selector('body[data-ready=true][data-view=model]')
            assert page.url==before,(before,page.url)
            page.mouse.move(357,189)
            page.mouse.down()
            page.mouse.move(287,226,steps=3)
            page.mouse.up()
            click('#share')
            page.wait_for_timeout(300)
            assert 'aligned' not in params() and 'camera' in params() and 'fov' in params(), params()
            print('Reframed after moving',page.url,flush=True)
        else:
            page.keyboard.press("Escape")
            if not webkit:page.wait_for_selector('#pair',state='hidden')
        assert not errors,errors
        print('PAIR PASS',args.engine,page.url,flush=True)
    finally:
        ctx.close()
        if webkit:browser.close()
