"""Render the mobile home view with its actual camera, ready before WebGL loads."""
from pathlib import Path
import base64
from playwright.sync_api import sync_playwright

with sync_playwright() as api:
    browser=api.chromium.connect_over_cdp('http://127.0.0.1:9482')
    # At a constant vertical FOV portrait screens crop horizontally at their own aspect.
    ctx=browser.new_context(viewport=dict(width=752,height=752),device_scale_factor=1.7,
                            reduced_motion="reduce")
    try:
        page=ctx.new_page()
        page.set_default_timeout(130000)
        page.goto("http://127.0.0.1:5281/tools/render.html")
        page.wait_for_selector("body[data-ready=true]")
        result=page.evaluate("""async ()=>{
          const view=(await import('/src/views.js')).viewsFor('east')[0]
          w.goto(view,0)
          w.update(performance.now())
          if (!w.mobile || w.camera.fov !== 53 || w.el.height<1200) throw Error('wrong viewpoint')
          return [w.el.width,w.el.height,w.el.toDataURL('image/webp',.88).split(',')[1]]
        }""")
        dst=Path("build/east-overview.webp")
        dst.parent.mkdir(exist_ok=True)
        dst.write_bytes(base64.b64decode(result[2]))
        print(dst,result[:2],dst.stat().st_size)
    finally:
        ctx.close()
