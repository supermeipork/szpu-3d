"""Capture the production viewer after GPU, poster transition and web fonts all settle."""

from playwright.sync_api import sync_playwright
from pathlib import Path
from io import BytesIO
from PIL import Image
import sys, math

base = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:5287"
folder = Path(".impeccable/review")
folder.mkdir(exist_ok=True, parents=True)
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9482")
    ctx = b.new_context(
        viewport={"width": 1440, "height": 900},
        reduced_motion="reduce",
        permissions=["clipboard-write", "clipboard-read"],
        has_touch=True,
    )
    page = ctx.new_page()
    page.set_default_timeout(90000)
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.on("response", lambda r: errors.append((r.status, r.url)) if r.status >= 400 else None)

    def ready():
        page.wait_for_selector("body[data-ready=true]")
        assert page.locator("#scene canvas").count() and not page.locator("body.fallback").count(), errors
        page.evaluate("()=>document.fonts.ready")

    def contrast(name):
        # Hide the glyphs without moving the header. Check their exact range
        # against the brightest underlying pixel, without relying on text shadow.
        bounds = page.evaluate(r"""() => ['.identity small','#campus'].map(css=>{
          const el = document.querySelector(css), range = new Range()
          range.selectNodeContents(el.firstChild)
          const {left, top, right, bottom}=range.getBoundingClientRect()
          return [css, left, top, right, bottom, getComputedStyle(el).color.match(/\d+/g).map(Number)]
        })""")
        hidden = page.add_style_tag(
            content="""
         .identity small, #campus {color:transparent!important;text-shadow:none!important;
           transition:none!important}
         #campus svg {visibility:hidden}
        """
        )
        shot = Image.open(
            BytesIO(
                page.screenshot(clip=dict(x=0, y=0, width=min(page.viewport_size["width"], 640), height=128))
            )
        ).convert("RGB")
        hidden.evaluate("e=>e.remove()")

        def brightness(rgb):
            s = [v / 255 for v in rgb]
            return sum(
                a * (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
                for a, v in zip((0.2126, 0.7152, 0.0722), s)
            )

        for css, x, y, u, v, ink in bounds:
            tile = shot.crop((math.floor(x), math.floor(y), math.ceil(u), math.ceil(v)))
            bg = max(brightness(rgb) for rgb in tile.get_flattened_data())
            ratio = (brightness(ink) + 0.05) / (bg + 0.05)
            print("Contrast", name, css, round(ratio, 2), flush=True)
            assert ratio >= 4.5

    def capture(name):
        ready()
        page.mouse.move(1, 1)
        page.wait_for_timeout(550)
        page.screenshot(path=str(folder / (name + ".png")), full_page=True, timeout=90000)
        print(name, page.url, (folder / (name + ".png")).stat().st_size, flush=True)
        if name in ("desktop", "gate", "mobile", "mobile-walk"):
            contrast(name)
        if name == "detail":
            assert page.locator("#aboutSite svg path").is_visible()
            assert "↗" not in page.locator("#aboutSite").text_content()

    def click(sel):
        page.locator(sel).click()

    try:
        page.goto(base + "/", wait_until="domcontentloaded")
        capture("desktop")
        click("#mapToggle")
        page.wait_for_function("document.querySelector('#ortho').naturalWidth>100")
        capture("desktop-map")
        click("#mapClose")
        page.locator(".view").nth(1).click()
        capture("gate")
        page.locator(".view").nth(3).click()
        page.locator("#walk").click()
        page.wait_for_selector("body.walking")
        page.wait_for_selector("#status", state="hidden")
        capture("shore")
        click("#fly")
        click("#lights button:nth-child(3)")
        capture("night")
        click("#lights button:nth-child(1)")
        click("#home")
        page.set_viewport_size(dict(width=390, height=844))
        page.wait_for_function("document.querySelector('canvas').clientWidth===390")
        capture("mobile")
        click("#mapToggle")
        capture("mobile-map")
        click("#mapClose")
        click("#walk")
        page.wait_for_selector("body.walking")
        page.wait_for_selector("#status", state="hidden")
        capture("mobile-walk")
        click("#fly")
        click("#campus")
        capture("campuses")
        click("#campus")
        click("#info")
        capture("guide")
        page.keyboard.press("Escape")
        page.set_viewport_size(dict(width=1280, height=800))
        page.locator(".view").nth(2).click()
        click("#details")
        capture("detail")
        assert not errors, errors
    finally:
        ctx.close()
