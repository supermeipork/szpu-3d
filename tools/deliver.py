"""Build portable offline source and static-site archives with an explicit allowlist."""

import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
from lxml import etree as et
import hashlib, os

root = Path(__file__).resolve().parents[1]
os.chdir(root)
out = Path("delivery")
out.mkdir(exist_ok=True)
sources = (
    "index.html",
    "README.md",
    "ALIGNMENT.md",
    "DESIGN.md",
    "PRODUCT.md",
    "delivery/西丽湖-*.png",
    "delivery/SZPU-guide.pdf",
    ".impeccable/config.json",
    ".impeccable/design.json",
    ".impeccable/surfaces/campus.md",
    ".gitignore",
    "vite.config.js",
    "package.json",
    "package-lock.json",
    "requirements.txt",
    "src/*.js",
    "src/*.css",
    "src/*.json",
    "tools/*.py",
    "tools/*.sh",
    "tools/*.html",
    "tools/*.mjs",
    "model/*.py",
    "model/SZPU-*.blend",
    "model/fonts/*",
    "model/foliage/*.png",
    "public/**/*",
    "references/*.osm",
    "references/east.tsv",
    "references/additional/*.tsv",
    "references/poly/bark_brown_02_Diffuse_1k.jpg",
    "references/poly/island_tree_01_leaves_diff_1k.jpg",
    "references/poly/island_tree_01_leaves_alpha_1k.png",
    "references/terrain/shenzhen.npz",
    "references/terrain/terrain-12-*.png",
    "references/materials/leafy_grass.jpg",
    "references/materials/clean_asphalt.jpg",
    "references/materials/concrete_pavement_02.jpg",
    "references/materials/concrete_wall_007.jpg",
    "references/materials/worn_rock_natural_01.jpg",
)


def archive(name, paths, base=Path(".")):
    files = sorted({f for pat in paths for f in base.glob(pat) if f.is_file() and not f.is_symlink()})
    assert files
    with ZipFile(out / name, "w", compression=ZIP_DEFLATED, compresslevel=6) as z:
        for f in files:
            fn = f.relative_to(base)
            assert not any(
                s in str(fn) for s in ["__pycache__", ".wrangler/", ".env", ".dev.vars", "node_modules/"]
            )
            if f.suffix == ".osm":
                # Only nodes, ways and relations are needed to rebuild the scene.
                tree = et.parse(str(f))
                for elem in tree.iter():
                    for attr in ("user", "uid", "changeset", "timestamp", "version", "visible"):
                        if elem.tag != "osm":
                            elem.attrib.pop(attr, None)
                z.writestr(str(fn), et.tostring(tree, xml_declaration=True, encoding="UTF-8"))
            else:
                if f.suffix in {".txt", ".py", ".json", ".md", ".html", ".css", ".mjs", ".js", ".sh"}:
                    text = f.read_bytes()
                    for key in ("CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID"):
                        if os.getenv(key) and os.environ[key].encode() in text:
                            raise RuntimeError(f"Sensitive material in {fn}")
                z.write(
                    f,
                    str(fn),
                    compress_type=ZIP_STORED
                    if f.suffix in {".blend", ".jpg", ".zip", ".webp", ".woff2", ".png", ".glb", ".npz", ".mp4", ".pdf"}
                    else ZIP_DEFLATED,
                )
    with ZipFile(out / name) as z:
        assert z.testzip() is None and len(z.namelist()) == len(files)
    print(name, len(files), (out / name).stat().st_size, flush=True)


archive("SZPU-source.zip", sources)
archive("SZPU-web.zip", ["**/*"], Path("dist"))
checks = []
for f in [
    *sorted(out.glob("SZPU*.zip")),
    *sorted(out.glob("SZPU*.pdf")),
    *sorted(out.glob("*.png")),
    *sorted(Path("model").glob("SZPU-*.blend")),
]:
    checks.append(hashlib.sha256(f.read_bytes()).hexdigest() + "  " + str(f))
(out / "SHA256SUMS").write_text("\n".join(checks) + "\n")
