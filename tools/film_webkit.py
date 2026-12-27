"""Check inline H.264 on WebKit with a phone viewport, including pause and rotate."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

base=(sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:5287').rstrip('/')+'/'
Path('qa').mkdir(exist_ok=True)
with sync_playwright() as api:
    b=api.webkit.launch()
    options=api.devices['iPhone 14'].copy()
    options['device_scale_factor']=1
    ctx=b.new_context(**options,reduced_motion='reduce')
    try:
        for slug,frames,target in [('willow',566,789),('jun',672,648)]:
            page=ctx.new_page()
            page.set_default_timeout(61000)
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.on("console",lambda msg:print(msg.text[:100],flush=True) if msg.type=="error" else None)
            page.on("response",lambda r:print(slug,r.status,r.url[:105],flush=True) if '.mp4' in r.url else None)
            page.add_init_script("""document.addEventListener('error',e=>{
              const v=e.target;
              if(v.tagName==='VIDEO')console.error('Media '+v.error?.code+' '+v.error?.message);
            },true)""")
            page.goto(base+'#route='+slug,wait_until='domcontentloaded')
            assert page.evaluate("""()=>document.createElement('video').canPlayType('video/mp4; codecs="avc1.640029"')"""),"WebKit test runtime needs H.264"
            page.wait_for_function("document.body.dataset.ready==='true'")
            assert page.locator("video").count()==1,page.url
            def verify(t):
                page.wait_for_function("""t=>{
                   const v=document.querySelector("video");
                   return v&&v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-t)<.13
                }""",arg=t)
                w,h,d,paused,inline=page.locator('video').evaluate('v=>[v.videoWidth,v.videoHeight,v.duration,v.paused,v.playsInline]')
                assert (w,h)==(1440,1080) and abs(d-frames/24)<.09 and paused and inline,(w,h,d,paused,inline)
            verify(0)
            page.locator('#routePlay').tap()
            page.wait_for_function("document.querySelector('video')?.currentTime>.21")
            page.locator('#routePlay').tap()
            page.wait_for_function("document.querySelector('video')?.paused")
            page.locator('#track').fill(str(target))
            verify(target*(frames-1)/24000)
            assert '保安' in page.locator('#routeLocation').inner_text()
            for label,w,h in [('portrait',390,844),('landscape',844,390)]:
                page.set_viewport_size(dict(width=w,height=h))
                page.wait_for_function("""()=>Math.abs(document.body.clientWidth-innerWidth)<1 &&
                  Math.abs(document.body.clientHeight-innerHeight)<1""")
                verify(target*(frames-1)/24000)
                for selector in ('#track','#routePlay','#openAround','#film'):
                    assert page.locator(selector).is_visible(),(label,selector)
                page.screenshot(path=f'qa/film-webkit-{slug}-{label}.png')
            page.locator('#track').fill('57')
            verify(.057*(frames-1)/24)
            assert not errors,errors
            print('Inline WebKit video PASS',slug,'play, seek, pause, rotate, reverse seek',flush=True)
            page.close()
    finally:
        ctx.close()
        b.close()
