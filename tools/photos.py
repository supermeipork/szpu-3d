from pathlib import Path
from bs4 import BeautifulSoup
import requests, concurrent.futures as c
from urllib.parse import urljoin
from PIL import Image, ImageDraw, ImageFont
import sys


def get(t):
    p, url = t
    if p.exists():
        return
    try:
        r = requests.get(url, timeout=25)
        r.raise_for_status()
        if "image" in r.headers["Content-Type"]:
            p.write_bytes(r.content)
    except Exception as e:
        print(e)


def sheet(data, f, w=310, h=190, col=4):
    sh = Image.new("RGB", (col * w, ((len(data) + col - 1) // col) * (h + 27)), "#fafafa")
    d = ImageDraw.Draw(sh)
    font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 15)
    for i, (p, cap) in enumerate(data):
        x = i % col * w
        y = i // col * (h + 27)
        try:
            im = Image.open(p)
            im.thumbnail((w - 3, h))
            sh.paste(im, (x, y))
        except:
            pass
        d.text((x, y + h), str(p.stem) + " " + cap[:17], font=font, fill="black")
    sh.save("references/" + f + ".jpg", quality=92)


if __name__ == "__main__":
    for f in sys.argv[1:]:
        root = Path("references")
        s = BeautifulSoup((root / (f + ".html")).read_bytes(), "lxml", from_encoding="utf-8")
        pics = s.select("img[orisrc]")
        a = []
        b = []
        for i, im in enumerate(pics):
            if not im.find_parent("p"):
                continue
            cap = im.find_parent("p").find_next_sibling("p")
            txt = cap.get_text(strip=True) if cap else ""
            url = urljoin("https://www.szpu.edu.cn/", im.get("src"))
            print(i, txt)
            p = root / (f + str(i) + ".jpg")
            a.append((p, url))
            b.append((p, txt))
        (root / (f + ".tsv")).write_text(
            "\n".join(str(p) + "\t" + url + "\t" + txt for (p, url), (_, txt) in zip(a, b))
        )
        with c.ThreadPoolExecutor(5) as e:
            list(e.map(get, a))
        if b:
            sheet(b, f)
