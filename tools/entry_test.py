"""An unqualified visit opens the live east campus. Photographs require opt-in."""
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import argparse
import time
from playwright.sync_api import sync_playwright

parser=argparse.ArgumentParser()
parser.add_argument("url",nargs="?",default="http://127.0.0.1:5287")
parser.add_argument("--engine",choices=("chromium","webkit"),default="chromium")
parser.add_argument("--mobile",action="store_true")
args=parser.parse_args()
base=args.url.rstrip("/")+"/"
wk=args.engine=="webkit"
mobile=args.mobile or wk
code=("live-" if base.startswith('https:') else "")+args.engine+("-phone" if mobile else "-desktop")
Path("qa").mkdir(exist_ok=True)
def ready(mode):
    page.wait_for_function("""mode=>document.body.dataset.view===mode&&
        document.body.dataset.ready==='true'&&!document.body.classList.contains('loading')""",arg=mode)
    for selector,value in (("#showModel",mode=="model"),("#showPhoto",mode=="photo")):
        assert page.locator(selector).get_attribute("aria-pressed")==str(value).lower()
    assert page.locator("#byline").is_visible()==(mode=="photo")
    assert not page.locator("body.fallback").count(),(page.url,errors)
    preview=('/models/east-overview.webp' if mobile else '/photos/east0.webp') if mode=="model" else '/gallery/campus-preview.webp'
    page.wait_for_function("path=>document.querySelector('#poster').currentSrc.includes(path)",arg=preview)
def params():
    return parse_qs(urlparse(page.url).fragment)
def shot(label):
    page.wait_for_timeout(690)
    page.screenshot(path=f"qa/entry-{code}-{label}.png")
with sync_playwright() as pw:
    browser=pw.webkit.launch() if wk else pw.chromium.connect_over_cdp('http://127.0.0.1:9482')
    profile=pw.devices["iPhone 14"].copy() if mobile else dict(viewport=dict(width=1440,height=900))
    profile['device_scale_factor']=1
    context=browser.new_context(**profile,reduced_motion="reduce")
    errors=[]
    try:
        page=context.new_page()
        page.set_default_timeout(150000)
        events=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("request",lambda req:events.append(urlparse(req.url).path))
        page.on("response",lambda res:errors.append((res.status,res.url)) if res.status>=400 else None)
        started=time.monotonic()
        page.goto(base,wait_until="domcontentloaded")
        assert page.locator("body").get_attribute("data-view")=="model"
        assert "/photos/east0.webp" in page.locator("#poster").get_attribute("src")
        assert page.locator("#modes button").first.get_attribute("id")=="showModel"
        page.wait_for_function("document.querySelector('#poster').naturalWidth>600")
        if page.locator('body.loading').count():
            page.screenshot(path=f'qa/entry-{code}-loading.png')
        ready("model")
        assert params()=={"park":["east"],"view":["0"]},page.url
        assert page.locator('#title').inner_text()=="西丽湖园区"
        assert page.locator('#scene canvas').is_visible() and page.locator("#photoScene").is_hidden()
        assert page.locator("#strip .view").count()==28
        assert page.locator("#strip .view[aria-current=true]").inner_text()=="全景"
        assert not any(path.startswith(('/gallery/','/survey/','/pairs/')) for path in events),events
        assert '/models/east.glb' in events
        print('ROOT',code,page.url,round(time.monotonic()-started,1),'s',events.count('/models/east.glb'),'GLB requests, no photo data',flush=True)
        shot("overview")
        for selector in ['#walk','#tour','#mapToggle','[data-route=willow]','[data-route=jun]']:
            assert page.locator(selector).is_visible(),selector
        page.locator('#showPhoto').click()
        ready('photo')
        assert params()['photo']==['campus'],page.url
        assert '/survey/campus.glb' in events
        assert page.locator('#photoScene canvas').is_visible() and page.locator('#scene').is_hidden()
        shot("reference")
        page.locator('#showModel').click()
        ready('model')
        assert params().get('view')==['0'] and params().get('park')==['east']
        assert page.locator('#scene canvas').is_visible() and not page.locator('#byline').is_visible()
        print('MODE SWITCH',page.url,flush=True)
        deep=context.new_page()
        explicit=[]
        deep.on("pageerror",lambda e:errors.append(str(e)))
        deep.on("request",lambda req:explicit.append(urlparse(req.url).path))
        deep.set_default_timeout(115000)
        deep.goto(base+"#photo=gate",wait_until="domcontentloaded")
        deep.wait_for_selector('body[data-view=photo][data-ready=true]')
        assert deep.locator('#showPhoto').get_attribute('aria-pressed')=="true"
        assert '/survey/gate.glb' in explicit and '/models/east.glb' not in explicit,explicit
        assert not errors,errors
        deep.close()
        print('ENTRY PASS',code,'model, photograph, back to model, explicit photo link',flush=True)
    finally:
        context.close()
        if wk:
            browser.close()
