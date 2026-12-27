"""Verify arbitrary camera sharing, URL safety and the new close-up stops."""

from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit, parse_qs
from pathlib import Path
import sys

base = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:5287"
with sync_playwright() as api:
    b = api.chromium.connect_over_cdp("http://127.0.0.1:9482")
    ctx = b.new_context(
        viewport=dict(width=960, height=660),
        reduced_motion="reduce",
        permissions=["clipboard-write", "clipboard-read"],
    )
    page = ctx.new_page()
    page.set_default_timeout(100000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: errors.append([r.status, r.url]) if r.status >= 400 else None)

    def ready():
        page.wait_for_selector("body[data-ready=true]")
        assert not page.locator("body.fallback").count()

    def share():
        page.locator("#share").click()
        return page.evaluate("navigator.clipboard.readText()")

    try:
        page.goto(base + "/#park=east&view=0&camera=4,5,-6,1,1,4")
        ready()
        assert "camera=" not in page.url
        page.mouse.move(494, 307)
        page.mouse.down()
        page.mouse.move(564, 342, steps=2)
        page.mouse.up()
        initial = share()
        assert initial.startswith(base) and "camera=" in initial, initial
        marker = page.locator("#compass svg").evaluate("e=>e.style.transform")
        print("Orbital camera", initial, marker, flush=True)
        page.goto("about:blank")
        page.goto(initial)
        ready()
        reloaded = share()
        assert initial == reloaded, (initial, reloaded)
        now = page.locator("#compass svg").evaluate("e=>e.style.transform")

        def rotation(s):
            return float(s.split("(")[1].split("deg")[0])

        assert abs(rotation(now) - rotation(marker)) < 0.01, (now, marker)
        for n, title in [
            (16, "厚德楼 · 钟塔"),
            (17, "群英谱雕塑"),
            (18, "思维火焰雕塑"),
            (19, "东湖 · 题刻"),
        ]:
            page.locator(".view").nth(n).click()
            page.wait_for_function('title=>document.querySelector("#title").textContent===title', arg=title)
            assert "camera=" not in page.url
            if n == 18:
                page.locator("#details").click()
                assert page.locator("#aboutSite").get_attribute("href").endswith("1421/23017.htm")
                page.locator("#details").click()
        page.locator("#home").click()
        page.locator("#walk").click()
        page.wait_for_selector("body.walking")
        assert "mode=walk&at=" in share()
        page.locator("#fly").click()
        page.locator("#full").click()
        page.wait_for_function("Boolean(document.fullscreenElement)")
        page.locator("#full").click()
        page.wait_for_function("!document.fullscreenElement")
        assert not errors, errors
        print("PASS: camera share / reload, invalid pose, 4 close-ups, ground links, fullscreen", flush=True)
    finally:
        ctx.close()
