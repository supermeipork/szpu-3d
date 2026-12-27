from playwright.sync_api import sync_playwright
import sys, os

p = sync_playwright().start()
browser = p.chromium.connect_over_cdp("http://127.0.0.1:9482")
ctx = browser.contexts[0]
page = ctx.new_page()
page.on("console", lambda msg: print(msg.type, msg.text[:1200]) if msg.type in ["error", "warning"] else None)
page.on("pageerror", lambda err: print("error", err))


def shot(f, delay=450):
    page.wait_for_timeout(delay)
    page.screenshot(path="qa/" + f + ".png", timeout=24000)


def size(w=1440, h=900):
    page.set_viewport_size(dict(width=w, height=h))


def visit(url="http://127.0.0.1:5281/"):
    page.goto(url, timeout=50000)
    page.wait_for_selector("body[data-ready=true]", timeout=55000)


if __name__ == "__main__":
    size()
    visit()
    print(page.evaluate("window.w?.renderer.info.render"))
    shot("first")
