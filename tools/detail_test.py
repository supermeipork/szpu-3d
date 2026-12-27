"""Verify the actual WebGL image inside and across the perspective inset.
Uses an independent world-space projection and the rendered WebP files.
"""
import argparse
import io
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument("url", nargs="?", default="http://127.0.0.1:5281")
parser.add_argument("--short", action="store_true")
args = parser.parse_args()
url = args.url.rstrip("/") + "/"
cameras = json.loads(Path("src/angles.json").read_text())
W,H = 720,540
key = "willow2"
station = cameras[key]

def basis(yaw,pitch):
    cy,sy=math.cos(yaw),math.sin(yaw)
    cp,sp=math.cos(pitch),math.sin(pitch)
    return np.array([[cy,sy,0],[sy*sp,-cy*sp,cp],[-sy*cp,cy*cp,sp]], dtype="f")

def project(screenshot, key, bearing, tilt, zoom):
    expected = cameras[key]
    active = basis(bearing,tilt)
    default = basis(expected["yaw"],expected["pitch"])
    # Compare rays in the central area, in the blend and outside the frustum.
    y,x=np.mgrid[0:H,0:W].astype('f')
    rays=np.stack([((2*x+1)/W-1)*zoom,(1-(2*y+1)/H)*zoom*H/W,np.ones_like(x)],-1)
    side,up,depth=np.moveaxis(rays @ (active @ default.T),-1,0)
    u,v=side*.525/depth,-up*.7/depth
    offset=np.maximum(abs(u),abs(v))
    interior=(depth>.1)&(offset<.41)
    edge=(depth>.1)&(offset>.42)&(offset<.49)
    img=np.asarray(Image.open(io.BytesIO(screenshot)).convert("RGB"),dtype='f')
    with Image.open("public/around/"+key+"-detail.webp") as picture:
        # Approximate the mip selected at this magnification.
        ratio=min(1., W*18/(zoom*18.9*picture.width))
        p=picture.resize((round(picture.width*ratio),round(picture.height*ratio)), Image.Resampling.BILINEAR)
        w,h=p.size
        lookup=np.asarray(p)
        sample=lookup[np.clip(((v+.5)*h).astype(int),0,h-1),np.clip(((u+.5)*w).astype(int),0,w-1)]
    diff=np.abs(img-sample).mean(axis=-1)
    i=float(diff[interior].mean())
    e=float(diff[edge].mean()) if edge.any() else 0
    print(key, "mean RGB delta",round(i,3), "at feather",round(e,3),flush=True)
    assert i<10 and e<15,(key,i,e)

with sync_playwright() as api:
    browser=api.chromium.connect_over_cdp("http://127.0.0.1:9482")
    context=browser.new_context(viewport=dict(width=W,height=H),device_scale_factor=1,reduced_motion="reduce")
    try:
        context.add_init_script("""Object.defineProperty(navigator,'deviceMemory',{value:8,configurable:true})""")
        page=context.new_page()
        page.set_default_timeout(85000)
        errors=[]
        page.on("pageerror", lambda e: errors.append(str(e)))
        requests=[]
        page.on("request", lambda req:requests.append(req.url.split("?")[0]) if "-detail.webp" in req.url else None)
        def look(k, yaw, pitch, zoom, mode="ready"):
            value=",".join(f'{v:.6f}' for v in (yaw,pitch,zoom))
            page.goto(url+'#around='+k+'&look='+value,wait_until='domcontentloaded')
            page.wait_for_function("""([k,mode])=>{
              const box=document.querySelector('dialog#lookaround[open]')
              return location.hash.startsWith('#around='+k+'&') && box?.dataset.phase==='ready' &&
                box.dataset.device==='webgl' && (box.dataset.detail||'none')===mode
            }""",arg=[k,mode])
            page.evaluate('()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok(true))))')
        def snap():
            return page.screenshot()
        order=[key] if args.short else list(cameras)
        for n,k in enumerate(order):
            c=cameras[k]
            values=[c['yaw'],c['pitch'],18/18.9]
            look(k,*values)
            if n==0:
                page.add_style_tag(content='#lookaround:after,.aroundTop,.aroundBottom,#aroundMessage{display:none!important}')
            project(snap(),k,*values)
        for shift,tilt,magnification in [(.262,-.14,.324),(-.61,.293,.512)]:
            pose=(station['yaw']+shift,station['pitch']+tilt,magnification)
            look(key,*pose)
            shot=snap()
            project(shot,key,*pose)
        Path("qa").mkdir(exist_ok=True)
        Path("qa/around-detail.png").write_bytes(shot)
        # Optional layer can fail without affecting the horizon or controls.
        page.route("**/around/*-detail.webp*",lambda route:route.abort())
        look("jun1",.13,.05,.33,"fallback")
        assert page.locator("#aroundRetry").is_hidden()
        assert np.asarray(Image.open(io.BytesIO(snap()))).std()>12
        count=len(requests)
        look(key,1.84,0,.31,"none")
        page.wait_for_timeout(350)
        assert count==len(requests)
        page.unroute("**/around/*-detail.webp*")
        page.keyboard.press("Home")
        page.wait_for_selector('#lookaround[data-detail=ready]')
        assert page.evaluate('document.querySelector("#aroundView canvas").getContext("webgl2").getError()')==0
        # A smaller viewport uses the compact panorama first, then requests detail on zoom.
        page.evaluate("Object.defineProperty(navigator,'deviceMemory',{value:4,configurable:true})")
        look("jun3",-1.23,0,.95,"none")
        assert page.locator("#lookaround").get_attribute("data-image")=="compact"
        page.keyboard.press("=")
        page.keyboard.press("=")
        page.wait_for_selector('#lookaround[data-detail=ready]')
        page.evaluate("Object.defineProperty(navigator,'deviceMemory',{value:2,configurable:true})")
        count=len(requests)
        look("jun2",-.5,0,.3,"none")
        page.wait_for_timeout(300)
        assert count==len(requests)
        assert not errors,errors
        print("Detail projection, deferred loading, fallback, memory checks PASS",flush=True)
    finally:
        context.close()
