"""Campus diagram, ground placement, share links, mobile joystick and responsive header checks."""

from playwright.sync_api import sync_playwright
from pathlib import Path
import sys, time

base = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:5287"


def screen(page, name):
    page.wait_for_timeout(350)
    page.screenshot(path="qa/" + name + ".png", timeout=60000)


def layout(page):
    return page.evaluate("""()=>{const sel=['.identity','#campus','#lights','#info','#full','#share','#tour','#title','#walk','#mapToggle','#home','#compass','#fly','#stick','#label','#plus','#minus','#strip'];
 const rr=sel.map(s=>[s,document.querySelector(s).getBoundingClientRect()]).filter(([,r])=>r.width&&r.height);
 const out=[];
 for(const [i,[s,r]] of rr.entries()){
  if(r.x<-.5||r.right>innerWidth+.5||r.bottom>innerHeight+.5||r.top<-.5)out.push([s,'clipped',r.x,r.top])
  for(const [k,b] of rr.slice(i+1)){
   if(Math.min(r.right,b.right)>Math.max(r.left,b.left)+1&&Math.min(r.bottom,b.bottom)>Math.max(r.top,b.top)+1)out.push([s,k])
  }
 }
 return out}""")


with sync_playwright() as api:
    b = api.chromium.connect_over_cdp("http://127.0.0.1:9482")
    ctx = b.new_context(
        viewport={"width": 1260, "height": 817},
        has_touch=True,
        reduced_motion="reduce",
        permissions=["clipboard-write", "clipboard-read"],
    )
    page = ctx.new_page()
    page.set_default_timeout(100000)
    issues = []
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.on(
        "response",
        lambda response: errors.append((response.status, response.url)) if response.status >= 400 else None,
    )
    try:
        page.goto(base + "/#park=east&view=0", wait_until="domcontentloaded")
        page.wait_for_selector("body[data-ready=true]")
        assert not page.locator("body.fallback").count()
        page.locator("#mapToggle").click()
        page.wait_for_function("document.querySelector('#ortho').naturalWidth>100")
        screen(page, "desktop-map")
        page.locator('#mapLabels button[data-index="2"]').click()
        page.wait_for_function("location.hash.endsWith('view=2')")
        page.locator("#details").click()
        assert "23035" in page.locator("#aboutSite").get_attribute("href")
        screen(page, "desktop-detail")
        page.locator("#mapToggle").click()

        def position(x, y):
            # The flight around the athletic field has its focus on a clear part of the soccer lawn.
            page.locator(".map-frame").evaluate(
                """(el,xy)=>{
    const b=el.getBoundingClientRect()
    el.dispatchEvent(new MouseEvent('click',{bubbles:true,clientX:b.left+(.5+(xy[0]+8)/1030)*b.width,clientY:b.top+(.5-(xy[1]-90)/1030)*b.height}))
   }""",
                [x, y],
            )

        # Test a point more than 5 m from shore, lily pads and the boardwalk.
        position(35, 110)
        page.wait_for_function("document.querySelector('#status').textContent.includes('无法落脚')")
        position(-235, 395)
        page.wait_for_function("document.body.classList.contains('walking')&&location.hash.includes('at=')")
        page.locator("#share").click()
        shared = page.evaluate("navigator.clipboard.readText()")
        print("Link", shared, flush=True)
        assert "mode=walk&at=" in shared
        page.locator("#fly").click()
        page.goto(shared)
        page.wait_for_selector("body.walking")
        assert page.locator("#title").inner_text() == "自由行走"
        page.locator("#mapToggle").click()
        page.wait_for_function("parseFloat(document.querySelector('#heading').style.left)<35")
        screen(page, "walking-map")
        page.keyboard.press("Escape")
        assert page.locator("body.walking").count()
        page.set_viewport_size({"width": 390, "height": 844})
        stick = page.locator("#stick").bounding_box()
        before = page.url
        page.mouse.move(stick["x"] + stick["width"] * 0.5, stick["y"] + 4)
        page.mouse.down()
        page.wait_for_timeout(1100)
        page.mouse.up()
        page.locator("#share").click()
        assert before != page.url, "joystick did not move"
        page.locator("#fly").tap()
        page.locator("#home").tap()
        page.locator("#mapToggle").tap()
        screen(page, "mobile-map")
        page.locator("#mapClose").tap()
        page.locator("#walk").tap()
        page.wait_for_selector("body.walking")
        screen(page, "mobile-walk")
        page.locator("#fly").tap()
        for width, height in [
            (320, 568),
            (360, 640),
            (375, 667),
            (390, 664),
            (462, 502),
            (360, 740),
            (375, 812),
            (390, 844),
            (430, 932),
            (568, 320),
            (667, 375),
            (844, 390),
            (768, 1024),
            (1024, 768),
            (1440, 900),
        ]:
            page.set_viewport_size({"width": width, "height": height})
            findings = layout(page)
            print("Layout", width, height, findings, flush=True)
            if findings:
                issues.append([width, height, findings])
            if width in (320, 667, 768):
                screen(page, "layout-" + str(width))
        assert not errors, errors
        assert not issues, issues
        print(
            "PASS: desktop / mobile link, map placement, water rejection, joystick, viewport fit", flush=True
        )
    finally:
        ctx.close()
