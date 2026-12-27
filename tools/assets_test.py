"""Check landmark counts, referenced files, ground placements and the generated asset key."""

from pathlib import Path
import json, subprocess, re, sys, struct
from PIL import Image
from unpack_survey import study
from film_checks import check_paths
from zipfile import ZipFile
import hashlib

root = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
script = """
import {cities,viewsFor} from './src/views.js'
import {spots} from './src/ground.js'
console.log(JSON.stringify(Object.keys(cities).map(key=>[key,viewsFor(key),spots[key]])))
"""
html = (root / "index.html").read_text()
assert len(re.findall(r"data-icon=", html)) > 8
assert 'data-view="model"' in html
assert html.index('id="showModel" aria-pressed="true"') < html.index('id="showPhoto" aria-pressed="false"')
assert '/gallery/gate-preview.webp' not in html
revision = re.search(r'id="poster" src="/photos/east0\.webp\?v=([0-9a-f]{12})"', html)
if (root / "assets").is_dir():
    assert revision, "Missing matching asset revision on HTML preview"
    rev = revision[1]
    for path in ("guide.pdf", "paths/willow.mp4", "paths/jun.mp4", "mark.svg", "name.woff2", "models/east-overview.webp"):
        assert "/" + path + "?v=" + rev in html, path
    assert any(rev in f.read_text() for f in (root / "assets").glob("*.css"))
    assert any(rev in f.read_text() for f in (root / "assets").glob("*.js"))
    print("Version of model, map, gallery and type", rev)
sets = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", script]))
count = 0
with Image.open(root/"models/east-overview.webp") as overview:
    assert overview.format=="WEBP" and overview.width==overview.height>=1200
with Image.open(root/"models/east-contact.png") as atlas:
    assert atlas.size==(3072,3072) and atlas.mode=="L"
    for x,y in ((0,0),(1536,0),(0,1536),(1536,1536)):
        lo,hi=atlas.crop((x,y,x+1536,y+1536)).getextrema()
        assert lo<80 and hi>250,(x,y,lo,hi)
with Image.open(root/"models/east-lamps.png") as lamps:
    assert lamps.size==(1536,1536) and lamps.mode=="L"
    for x,y in ((0,0),(768,0),(0,768)):
        lo,hi=lamps.crop((x,y,x+768,y+768)).getextrema()
        assert lo==0 and hi>175,(x,y,lo,hi)
    assert lamps.crop((768,768,1536,1536)).getextrema()==(0,0)
for key, views, spots in sets:
    assert len(views) == len(spots), key
    glb = (root / "models" / (key + ".glb")).read_bytes()
    name, version, size = struct.unpack("<4sII", glb[:12])
    assert name == b"glTF" and version == 2 and len(glb) == size and size < 25 * 1024 * 1024
    mask = Image.open(root / "models" / (key + "-walk.png"))
    assert mask.width == mask.height and mask.mode == "L"
    plan = Image.open(root / "atlas" / (key + ".webp"))
    assert plan.width == plan.height and plan.width > 1000
    for role in ["light", "occlusion"]:
        Image.open(root / "models" / (key + "-" + role + ".jpg")).verify()
    shifted = []
    for v, (x, y, ax, ay, h) in zip(views, spots):
        title = v["title"]
        assert title and v["caption"] and v["eye"] != v["aim"]
        for folder, width in [("photos", 1536), ("thumbs", 264)]:
            img = Image.open(root / folder / (key + str(v["id"]) + ".webp"))
            assert img.width == width, (folder, key, title, img.width)
            lo, hi = img.convert("L").getextrema()
            assert hi - lo > 95, (key, title, lo, hi)
        i, j = round(mask.width * 0.5 + 2 * x), round(mask.height * 0.5 - 2 * y)
        height = mask.getpixel((i, j))
        if height >= 182:
            assert mask.crop((i - 8, j - 8, i + 9, j + 9)).getextrema()[0] < 182, (key, title, height)
            shifted.append((title, height))
    print(
        key,
        len(views),
        "landmarks,",
        size,
        "bytes, ground points with automatic correction",
        shifted,
        flush=True,
    )
    count += len(views)
assert count == 41
assert len(list((root / "photos").glob("*.webp"))) == count
assert len(list((root / "thumbs").glob("*.webp"))) == count
print("PASS", count, "pairs of preview images and ground presets.")

# Every view on the photo strip must lead to a valid model camera.
study(root)
subprocess.run([sys.executable,"tools/check_parallax.py",str(root/"survey")],check=True)
photos = json.loads(Path("src/catalog.json").read_text())
views = {v["id"] for key, subset, _ in sets if key == "east" for v in subset}
assert len(list((root / "gallery").glob("*.webp"))) == 2 * len(photos)
assert len(list((root / "survey").glob("*.glb"))) == len(photos)
for photo in photos:
    assert photo["view"] in views and photo["artist"] and photo["source"].startswith("https://")
    for ext, w in [("preview", 1308), ("thumb", 320)]:
        path = root / "gallery" / (photo["slug"] + "-" + ext + ".webp")
        with Image.open(path) as pic:
            assert pic.width == w and pic.format == "WEBP", (path, pic.size)
            assert pic.convert("L").getextrema()[1] > 130
            if ext == "preview":
                assert abs(pic.height - w * photo["height"] / photo["width"]) < 1
for route in ["willow", "jun"]:
    for variant in ["-cover", "0", "1", "2", "3"]:
        name = root / "paths" / (route + variant + ".webp")
        with Image.open(name) as pic:
            assert pic.size == ((1200, 900) if variant == "-cover" else (336, 215)), name
            assert pic.getextrema()[0][1] - pic.getextrema()[0][0] > 110
angles = json.loads(Path("src/angles.json").read_text())
assert len(angles) == 8
assert len(list((root / "around").glob("*.webp"))) == 4*len(angles)
for station, camera in angles.items():
    assert station[:-1] in ("willow", "jun") and 0<=int(station[-1])<4
    assert -1.55 <= camera["pitch"] <= 1.55 and 0 <= camera["progress"] <= 1
    for suffix,width in (("",6144),("-compact",3072),("-quick",1024),("-detail",2560)):
        sphere=root / "around" / (station+suffix+".webp")
        with Image.open(sphere) as im:
            assert im.size==(width,1920 if suffix=="-detail" else width//2) and im.format=="WEBP",sphere
            assert sphere.stat().st_size > width*15
            im.verify()
plates = json.loads(Path("src/plates.json").read_text())
assert len(plates)==len(list((root/"pairs").glob("*.webp")))==5
for key in plates:
    record=next(r for r in photos if r["slug"]==key)
    with Image.open(root / "pairs" / (key+".webp")) as plate:
        assert plate.size == (record["width"],record["height"]) and plate.format=="WEBP"
        assert plate.convert("L").getextrema()[1] > 153
print("PASS 8 spherical cameras at 3 resolutions and 5 comparison plates")
with Image.open(root / "models/east-grade.png") as field:
    assert field.mode == "L" and field.size == (1408, 1408) and field.getextrema()[1]>8
with ZipFile(root / "data/footprints.zip") as data:
    assert data.testzip() is None
for name in ("canopy.webp","east-probes.webp","east-glass.webp"):
    with Image.open(root / "models" / name) as picture:
        picture.verify()
guide = root / "guide.pdf"
assert guide.stat().st_size > 1000000
info = subprocess.check_output(["pdfinfo", guide], text=True)
assert int(re.search(r"Pages:\s+(\d+)",info)[1]) == 8
links = subprocess.check_output(["pdfinfo","-url", guide], text=True)
assert all(("#match="+name) in links for name in plates)
assert all(("#around="+name) in links for name in angles)
assert "://szpu.zhongmengdong" not in links and links.count("https://szpus.zhongmengdong.tech/") >= 110
files = [p for p in root.rglob("*") if p.is_file()]
for p in files:
    assert not p.is_symlink() and 0<p.stat().st_size<25*1024*1024,p
    assert p.name not in (".env",".dev.vars") and p.suffix not in (".pem",".key",".map",".blend"),p
    if p.suffix in (".js",".css",".html",".txt",".svg",".json"):
        data = p.read_bytes()
        assert not re.search(rb"cf(?:ut|at|pt)_[A-Za-z0-9_-]{22,}",data),p
        assert b"://szpu.zhongmengdong.tech" not in data,p
    source = Path("public")/p.relative_to(root)
    if source.is_file():
        assert hashlib.sha256(source.read_bytes()).digest()==hashlib.sha256(p.read_bytes()).digest(),p
print("PASS",len(files), "site files,",sum(p.stat().st_size for p in files),"bytes, 8-page guide and 22 pairs of photo previews.")
check_paths(root)
