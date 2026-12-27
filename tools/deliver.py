"""Build portable source, site and press archives with an explicit allowlist."""

import argparse
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
from lxml import etree as et
import hashlib, os

root = Path(__file__).resolve().parents[1]
os.chdir(root)
cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument(
    "--native-dir",
    type=Path,
    default=Path("model"),
    help="directory of the six packed and verified source .blend files",
)
cli.add_argument(
    "--only", choices=("source", "web", "press"), nargs="+", default=("source", "web", "press")
)
cli.add_argument("--out", type=Path, default=Path("delivery"))
cli.add_argument("--web-root", type=Path, default=Path("dist"))
args = cli.parse_args()
out = args.out
out.mkdir(exist_ok=True, parents=True)
native = [f"SZPU-{key}.blend" for key in ("east", "north", "west", "Match", "Paths", "Xili-Photo")]
desk = {
    "README.txt": "docs/PRESS.txt",
    "COPY.txt": "docs/COPY.txt",
    "sources.txt": "public/data/sources.txt",
    "East-Lake.png": "delivery/press/East-Lake.png",
    "GitHub-social-preview.jpg": "docs/media/social-preview.jpg",
    "SZPU-guide.pdf": "public/guide.pdf",
    "Xili-Posters-A4.pdf": "delivery/press/Xili-Posters-A4.pdf",
    "Xili-Article.jpg": "docs/media/article.jpg",
    "Xili-Square.jpg": "docs/media/square.jpg",
    "Xili-Community.jpg": "docs/media/community.jpg",
    "Xili-Liuyuan.mp4": "public/paths/willow.mp4",
    "Xili-Junyuan.mp4": "public/paths/jun.mp4",
    **{f"Postcard-{key}.jpg": f"public/press/{key}.jpg" for key in ("xili", "jun", "willow")},
}
sources = (
    "index.html",
    "README.md",
    "README.en.md",
    "docs/*.md",
    "docs/*.txt",
    "docs/media/*.jpg",
    "docs/media/*.webp",
    "docs/media/*.webp.json",
    "BUILD.md",
    "CONTRIBUTING.md",
    "ALIGNMENT.md",
    "DESIGN.md",
    "PRODUCT.md",
    "delivery/西丽湖-*.png",
    "delivery/SZPU-guide.pdf",
    "delivery/press/East-Lake.png",
    "delivery/press/Xili-Posters-A4.pdf",
    ".impeccable/config.json",
    ".impeccable/design.json",
    ".impeccable/surfaces/campus.md",
    ".gitattributes",
    ".github/ISSUE_TEMPLATE/*.yml",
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


def without_studio_path(path):
    """Keep the original PNG image stream. Drop Blender's local File field."""
    data = path.read_bytes()
    assert data.startswith(b"\x89PNG\r\n\x1a\n")
    chunks = [data[:8]]
    offset = 8
    while offset < len(data):
        end = offset + 12 + int.from_bytes(data[offset : offset + 4], "big")
        assert end <= len(data), path
        chunk = data[offset:end]
        if chunk[4:8] != b"tEXt" or not chunk[8:].startswith(b"File\0"):
            chunks.append(chunk)
        offset = end
    assert chunks[-1][4:8] == b"IEND"
    return b"".join(chunks)


def archive(name, paths, base=Path("."), extra=None):
    files = {f.relative_to(base): f for pat in paths for f in base.glob(pat) if f.is_file()}
    if extra:
        assert not files.keys() & extra.keys()
        files.update(extra)
    assert files
    temp = out / ("." + name + ".tmp")
    with ZipFile(temp, "w", compression=ZIP_DEFLATED, compresslevel=6) as z:
        for fn, f in sorted(files.items()):
            assert f.is_file() and f.stat().st_size and not f.is_symlink(), f
            assert not fn.is_absolute() and ".." not in fn.parts
            assert not any(
                s in str(fn) for s in ["__pycache__", ".wrangler/", ".env", ".dev.vars", "node_modules/"]
            )
            if f.suffix == ".png" and f.parts[0] == "delivery":
                z.writestr(str(fn), without_studio_path(f), compress_type=ZIP_STORED)
            elif f.suffix == ".osm":
                # Only nodes, ways and relations are needed to rebuild the scene.
                tree = et.parse(str(f))
                for elem in tree.iter():
                    for attr in ("user", "uid", "changeset", "timestamp", "version", "visible"):
                        if elem.tag != "osm":
                            elem.attrib.pop(attr, None)
                z.writestr(str(fn), et.tostring(tree, xml_declaration=True, encoding="UTF-8"))
            else:
                if f.suffix in {
                    ".txt",
                    ".py",
                    ".json",
                    ".md",
                    ".html",
                    ".css",
                    ".mjs",
                    ".js",
                    ".sh",
                    ".yml",
                    ".vtt",
                    ".srt",
                }:
                    text = f.read_bytes()
                    for key in (
                        "CLOUDFLARE_API_TOKEN",
                        "CLOUDFLARE_ACCOUNT_ID",
                        "GITHUB_TOKEN",
                        "GH_TOKEN",
                    ):
                        if os.getenv(key) and os.environ[key].encode() in text:
                            raise RuntimeError(f"Sensitive material in {fn}")
                z.write(
                    f,
                    str(fn),
                    compress_type=ZIP_STORED
                    if f.suffix
                    in {
                        ".blend",
                        ".jpg",
                        ".zip",
                        ".webp",
                        ".woff2",
                        ".png",
                        ".glb",
                        ".npz",
                        ".mp4",
                        ".pdf",
                        ".flac",
                    }
                    else ZIP_DEFLATED,
                )
    with ZipFile(temp) as z:
        assert z.testzip() is None and len(z.namelist()) == len(files)
    temp.replace(out / name)
    print(name, len(files), (out / name).stat().st_size, flush=True)


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


if "source" in args.only:
    scenes = {Path("model") / name: args.native_dir / name for name in native}
    for file in desk.values():
        assert Path(file).is_file(), file
    archive("SZPU-source.zip", sources, extra=scenes)
if "web" in args.only:
    for item in ("index.html", "paths/willow.mp4", "paths/jun.mp4", "models/east.glb", "guide.pdf"):
        assert (args.web_root / item).is_file(), item
    archive("SZPU-web.zip", ["**/*"], args.web_root)
if "press" in args.only:
    archive("SZPU-Press.zip", [], extra={Path(k): Path(v) for k, v in desk.items()})
if set(args.only) == {"source", "web", "press"}:
    local = [
        out / "SZPU-source.zip",
        out / "SZPU-web.zip",
        out / "SZPU-Press.zip",
        *sorted(Path("delivery").glob("西丽湖-*.png")),
        *(args.native_dir / name for name in native),
        *sorted(set(map(Path, desk.values()))),
    ]
    (out / "SHA256SUMS").write_text("".join(f"{digest(f)}  {f}\n" for f in local))
