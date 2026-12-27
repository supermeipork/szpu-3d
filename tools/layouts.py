"""Check the actual hit boxes in portrait, landscape and compact viewports."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys, json, os

viewports=[
 (320,568),(360,740),(375,667),(390,844),(412,915),(430,932),
 (540,720),(568,320),(667,375),(740,360),(760,1024),(761,968),
 (768,1024),(812,375),(844,390),(896,414),(912,1368),(921,587),(987,640),
 (1001,700),(1024,768),(1114,708),(1180,820),(1240,780),(1241,790),(1280,720),
 (1336,768),(1341,772),(1366,768),(1440,900),(1680,1024),(1920,1080),(2560,1080)]
where={
 'around':'#around=willow0','pair':'#match=jun','entry':'#photo=gate',
 'photo':'#photo=chongli','route':'#park=east&mode=walk&view=20&route=willow&progress=0.7894',
 'model':'#park=east&view=22','walk':'#park=east&mode=walk&view=26',
 'static':'#photo=jun','failed':'#park=east&view=24',
 'guided':'#park=east&mode=walk&view=21&route=jun&live=1&progress=.65',
}
check=r"""()=>{
 const selectors=document.querySelector('#pair').open ?
 ['#pairBack','#pairTitle','#pairShare','#pairExplore','#pairFrame','.pairNotes','#pairMinus','#pairScale','#pairPlus','#pairChange','#pairPrev','#pairIndex','#pairNext'] :
 document.querySelector('#lookaround').open ? ['#aroundBack','#aroundReset','#aroundShare','#aroundWalk','.aroundText','#aroundPrev','#aroundNext','#aroundNote'] : ['.identity','#campus','#share','#full','#info','#showModel','#showPhoto','#lights',
 '#tour','#title','#address','#byline','#comparePhoto','#details','#walk','#mapToggle','#home','#compass','#fly',
 '#stick','#openAround','#fitPhoto','#filmFit','#restorePhoto','#label','#plus','#minus','#strip',
 '#approaches','#routePlay','#freeWalk','#routeNext','#routeLocation','#travelled','#track','#fallback','.credits'];
 const bounds=selectors.map(s=>[s,document.querySelector(s)])
    .filter(([s,e])=>e && e.offsetWidth && e.offsetHeight && getComputedStyle(e).visibility==='visible')
    .map(([s,e])=>[s,e.getBoundingClientRect()])
 const errors=[]
 for(let i=0;i<bounds.length;i++){
   const [s,b]=bounds[i]
   if(b.bottom>innerHeight+1||b.right>innerWidth+1||b.x<-1||b.y<-1)
      errors.push([s,'outside',...[b.x,b.y,b.right,b.bottom].map(Math.round)])
   for(const [t,c] of bounds.slice(i+1)){
     const x=Math.min(b.right,c.right)-Math.max(b.left,c.left)
     const y=Math.min(b.bottom,c.bottom)-Math.max(b.top,c.top)
     if(x>2&&y>2)errors.push([s,t,Math.ceil(x),Math.ceil(y)])
   }
 }
 if(document.body.scrollWidth>innerWidth+1||document.body.scrollHeight>innerHeight+1)errors.push(['root','overflow'])
 for(const [key,e] of [...document.querySelectorAll('#title,#address,#freeWalk,#routeNext,#showModel,#showPhoto')].entries()) {
   if(e.offsetWidth && e.scrollWidth-e.clientWidth>2)errors.push([e.id,'text',e.clientWidth,e.scrollWidth])
 }
 return errors
}"""

base=sys.argv[1].rstrip('/') if len(sys.argv)>1 else 'http://127.0.0.1:5281'
modes=sys.argv[2:] or list(where)
with sync_playwright() as api:
    browser=api.chromium.connect_over_cdp("http://127.0.0.1:9482")
    report=[]
    errors=[]
    total=0
    for mode in modes:
        ctx=browser.new_context(viewport=dict(width=390,height=844),has_touch=True,reduced_motion="reduce",
          device_scale_factor=.5 if mode in ('model','walk','guided') else 1)
        try:
            if mode in ('static','failed'):
                ctx.add_init_script("""const actual=HTMLCanvasElement.prototype.getContext;
                HTMLCanvasElement.prototype.getContext=function(k,...opts){
                  if(k.startsWith('webgl')) return null;
                  return actual.call(this,k,...opts)
                }""")
            page=ctx.new_page()
            page.set_default_timeout(130000)
            page.on("pageerror",lambda err:errors.append(str(err)))
            page.goto(base+'/'+where[mode],wait_until='domcontentloaded')
            page.wait_for_selector({'around':'#lookaround[data-phase=ready]', 'pair':'#pair[data-phase=ready]'}.get(mode,'body[data-ready=true]'))
            page.evaluate('()=>document.fonts.ready')
            assert bool(page.locator('body.fallback').count())==(mode in ('static','failed')),mode
            if mode in ('static','failed'):
                assert page.locator('[data-route=willow]').is_visible()
            if mode=='route':
                assert page.locator('video').is_visible()
            print('START',mode,page.url,flush=True)
            if mode=='around':page.evaluate("document.querySelector('#aroundTitle').textContent='均园 · 单车停放区'")
            for w,h in viewports:
                if os.getenv('SIZES') and str(w) not in os.getenv('SIZES').split(','):continue
                page.set_viewport_size(dict(width=w,height=h))
                page.wait_for_timeout(80)
                items=page.evaluate(check)
                total+=1
                if items:
                    report.append((mode,w,h,items))
                    print(mode,w,h,items,flush=True)
                    if len(report)<=4 or (w in (320,390,761,896,1001,1241,1280,1440)):
                        page.screenshot(path=f'qa/box-{mode}-{w}.png')
            print('END',mode,flush=True)
        finally:
            ctx.close()
    print('LAYOUT',total,'views',len(report),'failures',errors,flush=True)
    assert not errors and not report

