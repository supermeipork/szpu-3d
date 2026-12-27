"""Prove gallery resilience when a browser lacks GPU support or a campus download fails."""

from playwright.sync_api import sync_playwright
from pathlib import Path
import sys

base = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:5287"
with sync_playwright() as browser_api:
    b = browser_api.chromium.connect_over_cdp("http://127.0.0.1:9482")
    for failure in ("webgl", "network"):
        ctx = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, reduced_motion="reduce")
        errors = []
        page = ctx.new_page()
        page.set_default_timeout(100000)
        page.on("pageerror", lambda err: errors.append(str(err)))
        if failure == "webgl":
            page.add_init_script("""const original=HTMLCanvasElement.prototype.getContext
    HTMLCanvasElement.prototype.getContext=function(name,...opts){return name.startsWith('webgl')?null:original.call(this,name,...opts)}""")
        else:
            page.route("**/models/*glb*", lambda r: r.abort())
        target = "/" if failure == "webgl" else "/#park=bad&view=900&time=-4"
        page.goto(base + target, wait_until="domcontentloaded")
        page.wait_for_selector("body.fallback")
        page.wait_for_function("document.querySelector('#poster').currentSrc.includes('/models/east-overview.webp')")
        assert page.locator("#poster").is_visible()
        assert page.locator("#title").inner_text() == "西丽湖园区"
        assert page.locator("#tour").is_enabled()
        assert page.locator("#walk").is_hidden()
        page.locator(".view").nth(3).click()
        page.wait_for_function(
            "document.querySelector('#poster').complete&&document.querySelector('#poster').naturalWidth>600"
        )
        assert "view=3" in page.url
        assert "/photos/east3.webp" in page.locator('#poster').evaluate("img=>img.currentSrc")
        page.locator("#details").click()
        assert "23018" in page.locator("#aboutSite").get_attribute("href")
        page.screenshot(path="qa/fallback-" + failure + ".png")
        page.locator("#campus").click()
        page.locator("#campuses button").nth(2).click()
        page.wait_for_function(
            "document.querySelector('#poster').complete&&document.querySelector('#poster').naturalWidth>600"
        )
        assert "park=north" in page.url
        page.locator("#tour").click()
        assert "view=1" in page.url
        page.locator("#tour").click()
        page.locator("#info").tap()
        assert page.locator("#guide").is_visible()
        page.keyboard.press("Escape")
        assert page.locator("#guide").is_hidden()
        assert not errors, errors
        print(
            failure,
            "PASS: gallery, landmark text, URL normalization, campus switching, tour and guide",
            flush=True,
        )
        ctx.close()
