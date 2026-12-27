"""Check the first layout and two-frame layout after rotation or toolbar changes."""
import argparse
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument("url", nargs="?", default="http://127.0.0.1:5287")
parser.add_argument("--engine", choices=["chromium","webkit"], default="chromium")
args = parser.parse_args()
sizes = [
    (390,664), (390,844), (390,628), (390,664), (462,502), (360,740),
    (430,932), (568,320), (667,375), (844,390), (768,1024), (1024,768),
    (1366,768), (390,844), (844,390), (844,322), (844,399), (390,664),
]
measure = """selector=>{
  const result=[];
  for(const el of [document.body,document.querySelector(selector)]){
    const r=el.getBoundingClientRect();
    const error=[r.x,r.y,r.width-innerWidth,r.height-innerHeight];
    if(error.some(d=>Math.abs(d)>.51)){
      result.push([el.id||'body',r.x,r.y,r.width,r.height,innerWidth,innerHeight])
    }
  }
  return result;
}"""
with sync_playwright() as api:
    wk = args.engine == 'webkit'
    browser = api.webkit.launch() if wk else api.chromium.connect_over_cdp("http://127.0.0.1:9482")
    ctx = browser.new_context(has_touch=True, reduced_motion='reduce', is_mobile=True,
                              viewport=dict(width=390,height=664), device_scale_factor=1)
    try:
        for tag,selector,ready in (
            ("photo=gate","#app","body[data-ready=true]"),
            ("match=jun","#pair","#pair[open]"),
            ("around=willow2","#lookaround","#lookaround[open][data-phase=ready]"),
        ):
            page=ctx.new_page()
            page.goto(args.url.rstrip('/')+'/#'+tag, wait_until='domcontentloaded')
            page.wait_for_selector(ready,timeout=75000)
            for w,h in sizes:
                page.set_viewport_size(dict(width=w,height=h))
                first=page.evaluate(measure,selector)
                page.evaluate("()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))))")
                painted=page.evaluate(measure,selector)
                assert not first and not painted,(tag,w,h,first,painted)
            print('Resize PASS',args.engine,tag,len(sizes),'sizes',flush=True)
            page.close()
    finally:
        ctx.close()
        if wk:
            browser.close()
