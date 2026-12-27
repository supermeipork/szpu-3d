"""Touch and layout checks with Playwright's WebKit engine and iPhone metrics."""

from pathlib import Path
from playwright.sync_api import sync_playwright
import sys

base = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:5287"
Path("qa").mkdir(exist_ok=True)

with sync_playwright() as p:
    device = p.devices["iPhone 14"].copy()
    device["device_scale_factor"] = 1
    browser = p.webkit.launch()
    try:
        ctx = browser.new_context(**device, reduced_motion="reduce")
        page = ctx.new_page()
        errors = []
        page.set_default_timeout(100000)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("response", lambda r: errors.append((r.status, r.url)) if r.status >= 400 else None)
        webgl = page.evaluate("!!document.createElement('canvas').getContext('webgl2')")
        print("WebKit", browser.version, page.viewport_size, "GL2 support", webgl, flush=True)
        page.goto(base + "/#park=east&view=1", wait_until="domcontentloaded")
        page.wait_for_selector("body[data-ready=true],body.fallback")
        fallback = bool(page.locator("body.fallback").count())
        print("View mode", "gallery" if fallback else "WebGL", errors, flush=True)
        if webgl:
            assert not fallback

        def shot(name):
            page.evaluate("()=>document.fonts.ready")
            page.wait_for_timeout(550)
            page.screenshot(path="qa/webkit-" + name + ".png", full_page=True)
            assert page.evaluate(
                "document.body.scrollWidth<=innerWidth && document.body.scrollHeight<=innerHeight"
            )
            overlaps = page.evaluate("""() => {
              const visible = ['#tour','#minus','#compass','#lights','#title','#strip','#orientation','#stick']
                .map(s => [s, document.querySelector(s)])
                .filter(([, el]) => el.offsetWidth && getComputedStyle(el).visibility === 'visible')
                .map(([s, el]) => [s, el.getBoundingClientRect()])
              const hits = []
              for (const [i, [s, a]] of visible.entries()) {
                for (const [t,b] of visible.slice(i+1)) {
                  if (Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1 &&
                      Math.min(a.right,b.right)-Math.max(a.left,b.left)>1) hits.push([s,t])
                }
              }
              return hits
            }""")
            assert not overlaps, (name, overlaps)

        shot("entry")
        page.locator("#details").tap()
        assert page.locator("#aboutSite svg").is_visible()
        page.locator("#details").tap()
        page.locator(".view").nth(3).tap()
        page.wait_for_function('location.hash.includes("view=3")')
        if fallback:
            page.wait_for_function("document.querySelector('#poster').naturalWidth>100")
            assert page.locator("#walk").is_hidden()
            shot("lake-static")
        else:
            page.locator("#mapToggle").tap()
            page.wait_for_function("document.querySelector('#ortho').naturalWidth>500")
            shot("map")
            page.locator("#mapClose").tap()
            page.locator("#walk").tap()
            page.wait_for_selector("body.walking")
            page.wait_for_selector("#status", state="hidden")
            assert page.locator("#stick").is_visible()
            shot("lake")
            page.locator("#fly").tap()
        page.set_viewport_size(dict(width=844, height=390))
        shot("landscape")
        page.locator("#info").tap()
        assert page.locator("#guide").is_visible()
        page.locator(".close").tap()
        assert not errors, errors
        print(
            "PASS: touch, landmark links, portrait, landscape, help and",
            "gallery" if fallback else "3D map and walk",
        )
    finally:
        browser.close()
