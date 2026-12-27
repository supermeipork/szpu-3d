"""Typeset the Xili postcards and link previews from original Blender renders."""

from pathlib import Path
from shutil import copy2
import argparse
import subprocess
import qrcode
from PIL import Image
from playwright.sync_api import sync_playwright
import zxingcpp

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://szpus.zhongmengdong.tech/"
PRINT = ROOT / "delivery/press"
WEB = ROOT / "public/press"
DOC = ROOT / "docs/media"
COVER = next(
    file
    for file in [
        ROOT / "build/trailer/print/cover-0000.png",
        PRINT / "East-Lake.png",
        WEB / "cover.webp",
    ]
    if file.is_file()
)


def qr_svg(url, color="#0d282c"):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    matrix = qr.get_matrix()
    n = len(matrix)
    path = "".join(
        f"M{x} {y}h1v1h-1z" for y, row in enumerate(matrix) for x, bit in enumerate(row) if bit
    )
    return f'<svg xmlns="http://www.w3.org/2000/svg" class="qr" viewBox="0 0 {n} {n}" shape-rendering="crispEdges"><path d="{path}" fill="{color}"/></svg>'


def verify(file, url):
    with Image.open(file) as image:
        found = [r.text for r in zxingcpp.read_barcodes(image)]
        assert found == [url], (file, found, url)
    print("QR", file.name, url, flush=True)


def render(
    page,
    path,
    size,
    kind,
    image=COVER,
    title="回到西丽湖",
    line="从东湖的黑天鹅，到宿舍前的那段坡。",
    action="扫码进入 3D 校园",
    href=None,
    q=94,
):
    if args.only and path.stem not in args.only:
        return
    page.set_viewport_size({"width": size[0], "height": size[1]})
    page.evaluate(
        "draw",
        {
            "kind": kind,
            "source": image.as_uri(),
            "title": title,
            "line": line,
            "action": action,
            "matrix": {"svg": qr_svg(href), "url": href} if href else {},
        },
    )
    width = page.evaluate("document.querySelector('h1').getBoundingClientRect().right")
    assert width < size[0] * 0.964, (kind, width)
    page.screenshot(path=path, type="jpeg", quality=q, animations="disabled")
    print("PLATE", path.name, size, path.stat().st_size, flush=True)
    if href:
        verify(path, href)
        if "square" in kind:
            return
        folder = ROOT / "build/press/A4"
        folder.mkdir(parents=True, exist_ok=True)
        page.evaluate("document.body.classList.add('print')")
        sheet = folder / (path.stem + ".pdf")
        page.pdf(path=sheet, format="A4", print_background=True, page_ranges="1")
        subprocess.run(
            ["pdftoppm", "-scale-to", "1130", "-singlefile", "-png", sheet, sheet.with_suffix("")],
            check=True,
        )
        verify(sheet.with_suffix(".png"), href)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="render only specific output stems")
    args = ap.parse_args()
    for folder in (PRINT, WEB, DOC):
        folder.mkdir(parents=True, exist_ok=True)
    if COVER.suffix == ".png" and COVER.parent != PRINT:
        copy2(COVER, PRINT / "East-Lake.png")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--disable-gpu", "--disable-dev-shm-usage"])
        p = browser.new_page(device_scale_factor=1, locale="zh-CN")
        p.goto((ROOT / "tools/press.html").as_uri(), wait_until="domcontentloaded")
        render(p, DOC / "xili.jpg", (1920, 920), "repo", q=92)
        render(p, DOC / "xili-mobile.jpg", (1200, 1020), "repo pocket", q=93)
        for name, label, filename in (
            ("gate", "正门", "正门"),
            ("towers", "柳园双塔", "柳园双塔"),
            ("aerial", "西丽湖", "航拍"),
        ):
            render(
                p,
                DOC / f"{name}.jpg",
                (720, 540),
                "place",
                ROOT / f"delivery/西丽湖-{filename}.png",
                label,
                q=91,
            )
        render(p, DOC / "social-preview.jpg", (1280, 640), "share", line="深圳职业技术大学 3D 校园漫游")
        render(
            p, WEB / "share.jpg", (1200, 630), "share tablet", line="深圳职业技术大学 3D 校园漫游", q=90
        )
        render(p, WEB / "film.jpg", (1200, 630), "share tablet", q=90)
        render(
            p,
            PRINT / "Xili-Landscape-Cover.jpg",
            (1920, 1080),
            "share",
            line="深圳职业技术大学 3D 校园短片",
        )
        render(
            p,
            PRINT / "Xili-Vertical-Cover.jpg",
            (1080, 1920),
            "portrait cover",
            action="深圳职业技术大学 · 三维校园短片",
        )
        render(p, PRINT / "Xili-Square.jpg", (1440, 1440), "portrait square", href=SITE)
        render(p, PRINT / "Xili-Article.jpg", (1880, 800), "share article")
        render(p, PRINT / "Xili-Community.jpg", (1440, 1080), "share community")
        for plate in ("Article", "Square", "Community"):
            if not args.only or "Xili-" + plate in args.only:
                copy2(PRINT / f"Xili-{plate}.jpg", DOC / f"{plate.lower()}.jpg")
        render(p, WEB / "xili.jpg", (1620, 2160), "portrait", href=SITE)
        render(
            p,
            WEB / "willow.jpg",
            (1620, 2160),
            "portrait path willow",
            ROOT / "delivery/西丽湖-柳园上坡.png",
            "柳园见",
            "沿着正业路，走过树荫下的单车。",
            "扫码走上柳园的坡道",
            SITE + "#route=willow",
        )
        render(
            p,
            WEB / "jun.jpg",
            (1620, 2160),
            "portrait path jun",
            ROOT / "delivery/西丽湖-均园宿舍.png",
            "均园见",
            "从正行路拐个弯，就到宿舍楼下。",
            "扫码走上均园的坡道",
            SITE + "#route=jun",
        )
        browser.close()
    if not args.only:
        sheets = [ROOT / ("build/press/A4/" + name + ".pdf") for name in ("xili", "willow", "jun")]
        subprocess.run(["pdfunite", *sheets, PRINT / "Xili-Posters-A4.pdf"], check=True)
    for fn in ("xili.jpg", "willow.jpg", "jun.jpg"):
        if (WEB / fn).is_file():
            copy2(WEB / fn, PRINT / ("Postcard-" + fn))
    if (DOC / "social-preview.jpg").is_file():
        assert (DOC / "social-preview.jpg").stat().st_size < 1000000
        copy2(DOC / "social-preview.jpg", PRINT / "GitHub-social-preview.jpg")
