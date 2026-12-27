"""Interaction smoke test against a local production server or the Pages origin."""

from playwright.sync_api import sync_playwright
from pathlib import Path
import sys, time

base = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:5287"
p = sync_playwright().start()
b = p.chromium.connect_over_cdp("http://127.0.0.1:9482")
ctx = b.new_context(viewport={"width": 1050, "height": 700}, reduced_motion="reduce", has_touch=True)
page = ctx.new_page()
errors = []
page.on("pageerror", lambda e: errors.append(str(e)))
page.on("console", lambda msg: errors.append(msg.text[:260]) if msg.type == "error" else None)
page.on("response", lambda r: errors.append([r.url, r.status]) if r.status >= 400 else None)
page.set_default_timeout(100000)


def ready():
    page.wait_for_selector("body[data-ready=true]")
    assert not page.locator("body.fallback").count(), errors


def shot(name):
    page.wait_for_timeout(280)
    page.screenshot(path="qa/" + name + ".png")


def click(s):
    page.locator(s).click()


def check(js):
    page.wait_for_function(js)


def location():
    print(page.url, page.locator("body").get_attribute("class"), errors, flush=True)


try:
    page.goto(base + "/#park=east&view=3")
    ready()
    shot("test-lake")
    location()
    click("#walk")
    check("document.body.classList.contains('walking')")
    shot("test-ground")
    page.keyboard.down("w")
    page.wait_for_timeout(800)
    page.keyboard.up("w")
    page.mouse.move(570, 345)
    page.mouse.down()
    page.mouse.move(360, 320, steps=3)
    page.mouse.up()
    shot("test-moved")
    location()
    assert Path("qa/test-moved.png").read_bytes() != Path("qa/test-ground.png").read_bytes()
    page.keyboard.press("Escape")
    check("!document.body.classList.contains('walking')")
    click("#home")
    check("location.hash.includes('view=0')")
    click("#label")
    check("document.querySelector('#pins').hidden")
    click("#label")
    check("document.querySelectorAll('.pin[aria-hidden=false]').length>2")
    page.locator(".pin[aria-hidden=false]").first.click()
    location()
    click("#plus")
    click("#minus")
    click("#compass")
    click("#next")
    page.keyboard.press("ArrowLeft")
    click("#tour")
    check("document.querySelector('#tour').getAttribute('aria-pressed')==='true'")
    current = page.url
    page.wait_for_function("old=>location.href!==old", arg=current)
    click("#tour")
    check("document.querySelector('#tour').getAttribute('aria-pressed')==='false'")
    click("#lights button:nth-child(3)")
    check("location.hash.endsWith('time=2')")
    click("#campus")
    click("#campuses button:nth-child(2)")
    ready()
    location()
    assert "park=west" in page.url
    click("#campus")
    click("#campuses button:nth-child(3)")
    ready()
    location()
    assert "park=north" in page.url
    click("#lights button:nth-child(1)")
    page.set_viewport_size(dict(width=390, height=844))
    page.locator(".view:nth-child(2)").tap()
    page.locator("#walk").tap()
    check("document.body.classList.contains('walking')")
    shot("test-mobile-ground")
    page.locator("#fly").tap()
    check("!document.body.classList.contains('walking')")
    page.locator("#info").tap()
    check("document.querySelector('dialog').open")
    page.locator(".close").tap()
    page.goto(base + "/#park=east&view=1&mode=walk")
    ready()
    check("document.body.classList.contains('walking')")
    shot("test-deep-link")
    assert not errors, errors
    print("PASS including ground, controls, auto-tour, campus change, lighting, mobile, deep links")
finally:
    ctx.close()
    p.stop()
