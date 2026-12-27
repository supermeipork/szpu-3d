"""Compose a linked A4 guide with two routes, 22 photographic studies and 41 model views."""

from pathlib import Path
from html import escape
import subprocess, json
import qrcode
from print_fonts import declarations
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent.parent
SITE = "https://szpus.zhongmengdong.tech/"
CITIES = json.loads(
    subprocess.check_output(
        [
            "node",
            "--input-type=module",
            "-e",
            """
import {cities,viewsFor} from './src/views.js'
console.log(JSON.stringify(Object.fromEntries(Object.entries(cities).map(([key,c])=>[key,{address:c.addr,shots:viewsFor(key)}]))))
""",
        ],
        cwd=HERE,
    )
)
PLATES=json.loads((HERE/"src/plates.json").read_text())
PHOTOS=json.loads((HERE/"src/catalog.json").read_text())
TRAILS=json.loads(subprocess.check_output(["node","--input-type=module","-e",
    "import {chapters} from './src/film.js'; console.log(JSON.stringify(chapters))"],cwd=HERE))
CHAPTERS = [
    ("east", "西丽湖", "从正门到教学区", [0, 1, 12, 17, 2, 16, 5, 6, 4, 18]),
    ("east", "西丽湖", "东湖与生活区", [3, 19, 14, 15, 7, 8, 10, 9, 11, 13]),
    ("east","西丽湖","柳园与均园",[22,20,24,27,25,21,23,26]),
    ("west", "留仙洞", "溪湖与教学楼群", [0, 1, 2, 3, 4, 5, 6, 7]),
    ("north", "官龙山", "山林与书院", [0, 1, 2, 3, 4]),
]


def link(park, i, ground=False):
    return f"{SITE}#park={park}&view={i}" + ("&mode=walk" if ground else "")


def code(url):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    matrix = qr.get_matrix()
    n = len(matrix)
    d = "".join(f"M{x} {y}h1v1h-1z" for y, row in enumerate(matrix) for x, bit in enumerate(row) if bit)
    return f'<svg viewBox="0 0 {n} {n}" shape-rendering="crispEdges"><path d="{d}" fill="#0d282c"/></svg>'


def image(name):
    return escape((HERE / "public" / name).as_uri())


def print_assets():
    # Chromium embeds WebP losslessly in PDFs. JPEG lets it preserve the
    # compressed stream instead. Use the full posters even for the small views.
    folder = HERE / "build" / "print"
    folder.mkdir(exist_ok=True, parents=True)
    sizes = {
        f"{park}{i}": 1536 if slot == 0 or (park == "west" and slot == 1) else 810 if park == "north" else 540
        for park, _, _, ids in CHAPTERS
        for slot, i in enumerate(ids)
    }
    sizes={f"photos/{key}":width for key,width in sizes.items()}
    sizes.update({"gallery/"+p["slug"]+"-preview":900 if i%11<2 else 560 for i,p in enumerate(PHOTOS)})
    sizes.update({"paths/"+slug+"-cover":960 for slug in ("willow","jun")})
    for slug in ("willow","jun"):
        for i in [1,2,3]:sizes[f"paths/{slug}{i}"]=336
    subprocess.run(
        [
            "node",
            "--input-type=module",
            "-e",
            """
    import sharp from 'sharp'
    for (const [key, width] of Object.entries(JSON.parse(process.argv[1]))) {
        await sharp('public/' + key + '.webp').resize({width})
          .jpeg({quality:88, mozjpeg:true}).toFile('build/print/' + key.split('/').at(-1) + '.jpg')
    }
    """,
            json.dumps(sizes),
        ],
        cwd=HERE,
        check=True,
    )


def header(no):
    return f"""<header><img alt="" src="{image("mark.svg")}"><strong>深圳职业技术大学</strong>
    <span>三维校园漫游</span><b>{no:02d}　/　08</b></header>"""

def footer(photo=False):
    legal='摄影署名见图注，点击署名查看来源' if photo else '独立建模，尺寸及街景含估算'
    return f"""<footer><a class="site" href="{SITE}">szpus.zhongmengdong.tech</a><span>{legal}</span>
    <a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a>
    <a href="{SITE}data/sources.txt">资料与署名</a></footer>"""

def pic(stem):
    return escape((HERE/"build"/"print"/(stem+".jpg")).as_uri())

def album(no,rows,title):
    url=SITE+"#photo="+rows[0]['slug']
    def frame(row):
        caption=escape(row["name"])
        link=escape(SITE+"#photo="+row["slug"])
        source=escape(row["source"])
        credit=escape(row["artist"])
        match=(f"""<a class="matching" href="{SITE}#match={row['slug']}">对照</a>""" if row["slug"] in PLATES else "")
        return f"""<figure><a href="{link}" class="picture"><img src="{pic(row['slug']+'-preview')}" alt="{caption}"></a>
        <figcaption><a href="{link}">{caption}</a>{match}<a href="{source}" class="author">{credit}</a></figcaption></figure>"""
    return f"""<section class="album">
    {header(no)}
    <div class="chapter"><div><div class="eyebrow">西丽湖园区　·　实景视角</div>
    <h1>{title}</h1><p>点照片打开原机位。{'点「对照」可查看相同机位的三维渲染。' if no==3 else '拖动可小幅改变视角，点眼睛图标看完整构图。'}</p></div>
    <a class="code" href="{escape(url)}">{code(url)}</a></div>
    <div class="pair">{''.join(map(frame,rows[:2]))}</div>
    <div class="strip">{''.join(map(frame,rows[2:]))}</div>
    {footer(True)}</section>"""

def itinerary():
    def trail(start,street,where,walk,about):
        previews=TRAILS[start:start+4]
        slug=previews[0]['slug']
        url=link('east',20+start//4,True)+'&route='+slug
        quick=SITE+'#route='+slug
        def waypoint(i):
            shot=previews[i]
            href=escape(url+'&progress='+str(shot["t"]))
            return f"""<div class="stop"><a href="{href}"><img alt="{shot['short']}" src="{pic(slug+str(i))}"></a>
                    <div><a href="{href}">{shot['short']}</a><a class="pano" href="{SITE}#around={slug}{i}">360° 环顾</a></div></div>"""
        return f"""<div class="trail">
        <div class="summary">
            <a class="render" href="{escape(url)}"><img alt="{street}" src="{pic(slug+'-cover')}"></a>
            <div class="intro"><div class="eyebrow">{where}</div><h2>{street}</h2><p>{about}</p>
            <div class="direct"><a class="code" href="{escape(quick)}">{code(quick)}</a>
                <div><a class="watch" href="{escape(url)}">播放上坡路线</a>
                <a class="pano" href="{SITE}#around={slug}0">坡脚 360° 全景</a>
                <a href="{escape(link('east',walk,True))}">在宿舍楼下自由走</a>
                <a href="{SITE}#photo={slug}">看校方宿舍实景</a></div></div>
            </div>
        </div>
        <div class="waypoints">{''.join(waypoint(i) for i in (1,2,3))}</div>
        </div>"""
    return f"""<section class="guide-paths">{header(1)}
    <div class="chapter"><div><div class="eyebrow">西丽湖园区　·　两条宿舍步行路线</div>
    <h1>从坡下走到宿舍</h1><p>扫码播放，点小图定位，点「360°」环顾四周。坡度、岗亭位置与车辆数量为估算。</p></div></div>
    {trail(0,'柳园 · 正业路','东湖一侧　/　模型路程约 51 米',22,'从湖边往北走，经过道路两侧的单车。岗亭在右侧，朝前看能看到崇理书院和柳园双塔。')}
    {trail(4,'均园 · 正行路','均园入口　/　模型路程约 70 米',26,'沿缓坡走到转弯处，右转进入 D、E 栋之间。左侧是岗亭，继续往前看两排宿舍阳台。')}
    {footer()}</section>"""

def page(no, park, campus, title, ids):
    def shot(i, slot=0):
        meta = CITIES[park]["shots"][i]
        caption = "园区全景" if i == 0 else meta["title"]
        src = escape((HERE / "build" / "print" / f"{park}{i}.jpg").as_uri())
        url = escape(link(park, i))
        walk = escape(link(park, i, True))
        hint = escape(meta["caption"]) if slot == 0 else ""
        if slot == 0 and park == "east" and i == 3:
            hint = "从岸边望向柳园双塔，沿湖可走到白色拱桥与湖心岛。"
        if slot == 0 and i == 22:
            hint = "左侧是 F 栋的折返楼梯，前方连廊下可以穿行。"
        return f"""<figure><a href="{url}" class="picture"><img src="{src}" alt="{escape(caption)}"></a>
        <figcaption><a href="{url}" class="caption">{escape(caption)}</a><span>{hint}</span>
        <a class="walk" href="{walk}">步行</a></figcaption></figure>"""

    url = link(park, ids[0])
    contents = "".join(shot(i, slot) for slot, i in enumerate(ids) if slot)
    classname='west' if len(ids)==8 else park
    return f"""<section class="{classname}">
    {header(no)}
    <div class="chapter"><div>
    <div class="eyebrow">{campus}园区　·　{CITIES[park]["address"]}</div>
    <h1>{title}</h1>
    <p>点击图片切换机位，点「步行」进入地面视角。手机也可扫描右侧二维码。</p>
    </div><a class="code" href="{escape(url)}">{code(url)}</a></div>
    <div class="lead">{shot(ids[0])}</div>
    <div class="strip">{contents}</div>
    {footer()}
    </section>"""


style = """
@page {size: A4 portrait; margin: 0}
*{box-sizing:border-box}
body{margin:0;color:#152b2f;font:10pt "Noto Sans CJK SC",sans-serif;-webkit-print-color-adjust:exact}
section{padding:10mm 12mm 8mm;width:210mm;height:296.8mm;break-after:page;display:grid;
grid-template-rows:10mm 35mm 91mm 1fr 9mm;background:#fff;overflow:hidden}
section:last-child{break-after:auto}
a{color:inherit;text-decoration:none}
header,footer,.chapter,figcaption{display:flex;align-items:center}
header{border-bottom:.32mm solid #21383b;padding-bottom:3mm;gap:3mm}
header img{height:7mm}
header strong{font-family:"Noto Serif CJK SC";letter-spacing:.6pt;font-size:11pt}
header span{margin-left:2mm;border-left:.3mm solid #b6c1be;padding-left:5mm;letter-spacing:2pt;font-size:8pt}
header b{font: bold 9pt 'DejaVu Sans','XiliPrintSans';margin-left:auto}
.chapter{justify-content:space-between}
.eyebrow{font-size:8.5pt;color:#a32236;font-weight:700;letter-spacing:1pt}
h1{margin:1mm 0 1.8mm;font:700 23pt/1.27 "Noto Serif CJK SC";letter-spacing:1pt}
p{font-size:8.5pt;color:#405b5e;margin:0}
.code{display:block;margin-right:-2mm;line-height:0}
.code svg{width:30mm;height:30mm}
figure{margin:0;min-height:0;min-width:0;display:grid;grid-template-rows:minmax(0,1fr) 8.5mm}
.picture{display:block;min-height:0;overflow:hidden}
.picture img{width:100%;height:100%;display:block;object-fit:cover}
.lead{min-height:0}
.lead figure{height:100%;grid-template-rows:minmax(0,1fr) 10mm}
figcaption{gap:3mm;white-space:nowrap;font-weight:700;font-size:9pt}
figcaption span{font-weight:400;color:#415457;font-size:8.1pt;white-space:normal;line-height:1.45}
.lead .caption{font-size:10.5pt}
.walk{margin-left:auto;color:#a61e34;font-weight:600;font-size:8pt;border-bottom:.22mm solid currentColor;padding-bottom:.15mm}
.strip{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));grid-template-rows:repeat(3,minmax(0,1fr));gap:2.3mm 4mm;min-height:0;padding:3mm 0 4mm}
.west .strip figure:first-child{grid-column:1/-1}
.west .strip figure:first-child img{object-position:50% 57%}
.north .strip{grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:3mm 5mm}
footer{font:7.4pt "Noto Sans CJK SC";padding-top:2mm;border-top:.22mm solid #b5c7c1;color:#465e5c;gap:4mm}
footer .site{font:700 8pt "DejaVu Sans";color:#132e30;margin-right:auto}
footer a:last-child{color:#a32236}
.album{grid-template-rows:10mm 35mm 72mm 1fr 9mm}
.album .pair{display:grid;grid-template-columns:1fr 1fr;gap:4mm}
.album figcaption{font-size:8pt;gap:1.2mm}
.album .matching{font-size:7pt;color:#a32236;margin-left:1.6mm;font-weight:600}
.album .author{margin-left:auto;font-size:7pt;font-weight:400;color:#496661}
.album .strip{padding-top:4.5mm}
.album .strip figure{grid-template-rows:minmax(0,1fr) 10mm}
.album .strip figcaption{display:block;padding-top:1.1mm;line-height:1.25}
.album .strip .author{display:block;margin-top:.8mm}
.guide-paths{grid-template-rows:10mm 35mm 1fr 1fr 9mm}
.trail{display:grid;grid-template-rows:66mm 34mm;gap:3mm}
.trail+.trail{border-top:.21mm solid #b6c6c5;padding-top:5mm}
.summary{display:grid;grid-template-columns:96mm 1fr;gap:7mm}
.render img,.stop img{width:100%;height:100%;display:block;object-fit:cover}
.render{height:66mm;display:block;overflow:hidden}
.intro{display:flex;flex-direction:column;padding:1mm 0}
.intro h2{margin:1.4mm 0 2.5mm;font:700 17pt/1.35 "Noto Serif CJK SC"}
.intro p{font-size:9pt;line-height:1.73}
.direct{margin-top:auto;display:flex;align-items:center;gap:4mm}
.direct .code{margin-left:-2mm}
.direct svg{width:27mm;height:27mm}
.direct a{font-size:8.8pt;font-weight:600;display:block;line-height:1.89}
.watch{color:#a32236}
.waypoints{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm}
.stop{display:grid;grid-template-rows:26mm 7mm}
.stop>div{display:flex;justify-content:space-between;align-items:center;gap:2mm;font-size:8.6pt;line-height:7mm;font-weight:600}
.stop .pano{color:#a32236;font-size:8.1pt}
"""
assert sorted((key, i) for key, _, _, ids in CHAPTERS for i in ids) == sorted(
    (key, v["id"]) for key, entry in CITIES.items() for v in entry["shots"]
)
html = (
    '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>深圳职业技术大学三维校园漫游</title><style>'
    + style
    + "</style><body>"
    + itinerary()
    + page(2,*CHAPTERS[2])
    + album(3,PHOTOS[:11],"从正门到宿舍区")
    + album(4,PHOTOS[11:],"教学楼与运动场")
    + "".join(page(n,*CHAPTERS[k]) for n,k in enumerate([0,1,3,4],5))
    + "</body></html>"
)
temp = HERE / "build" / "guide.html"
temp.parent.mkdir(exist_ok=True)
html=html.replace('Noto Serif CJK SC','XiliPrintSerif').replace('Noto Sans CJK SC','XiliPrintSans')
html=html.replace('<style>','<style>'+declarations(html))
temp.write_text(html)
out = HERE / "delivery" / "SZPU-guide.pdf"
out.parent.mkdir(exist_ok=True)
print_assets()
with sync_playwright() as p:
    browser = p.chromium.launch(args=["--disable-gpu"])
    tab = browser.new_page()
    tab.goto(temp.as_uri())
    tab.emulate_media(media="print")
    tab.evaluate("()=>document.fonts.ready")
    assert tab.evaluate("Array.from(document.fonts).every(f=>f.status==='loaded')")
    assert tab.evaluate("Array.from(document.images).every(img=>img.complete&&img.naturalWidth>0)")
    assert tab.locator("section").count()==8
    assert tab.locator("figure").count() == 63
    assert tab.locator(".stop").count()==6
    assert tab.locator("a.walk").count() == 41
    for issue in tab.evaluate("""() => [...document.querySelectorAll('section,figcaption,footer,header,p')]
        .filter(e=>e.scrollHeight>e.clientHeight+1||e.scrollWidth>e.clientWidth+1)
        .map(e=>[e.tagName,e.textContent.slice(0,70),e.clientWidth,e.scrollWidth,e.clientHeight,e.scrollHeight])"""):
        raise ValueError(issue)
    tab.pdf(path=str(out), print_background=True, prefer_css_page_size=True, tagged=True)
    browser.close()
(HERE / "public" / "guide.pdf").write_bytes(out.read_bytes())
print(out.name, out.stat().st_size, "bytes")
