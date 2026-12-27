"""Record how each displayed raster was made. This step is optional outside this studio."""

from pathlib import Path
import subprocess, re, json, sys
requested=set(sys.argv[1:])
found=set()
catalog={r["slug"]:r for r in json.loads(Path("src/catalog.json").read_text())}

cmd = Path.home() / ".agents/skills/impeccable/scripts/impeccable"
folder = Path("build/provenance")
folder.mkdir(parents=True, exist_ok=True)
assets = {
    "sky": "kloofendal_48d_partly_cloudy_puresky",
    "paving": "concrete_pavement_02",
    "plaster": "concrete_wall_007",
    "asphalt": "clean_asphalt",
    "grass": "leafy_grass",
    "sandstone": "worn_rock_natural_01",
}
for image in sorted([*Path("public").rglob("*"), *Path("docs/media").glob("*")]):
    if image.suffix not in (".webp", ".jpg", ".png"):
        continue
    if requested and image.name not in requested:
        continue
    found.add(image.name)
    group = image.parent.name
    match = re.match(r"(east|west|north)(\d+)?", image.stem)
    if image.stem in assets:
        origin = (
            "Poly Haven CC0 https://polyhaven.com/a/"
            + assets[image.stem]
            + ". Local WebP conversion for the campus model."
        )
    elif group in ("press", "media"):
        if image.stem in ("willow", "jun", "willow-still", "jun-still") and group=="media":
            origin=("Original 3D walkthrough in SZPU-east.blend. Excerpts from public/paths composed with "
                    "tools/readme-reels.sh for the repository. See public/data/sources.txt.")
        elif image.suffix==".webp":
            origin=("An original Cycles render of the campus. tools/film_assets.mjs encodes the cover and scene "
                    "stills from model/trailer.py and model/trace.py for the short. See /data/sources.txt.")
        else:
            origin=("Original promotional artwork rendered with tools/press.html and tools/press.py. The base is "
                    "a Blender Cycles view of SZPU-east.blend. Campus geometry includes OpenStreetMap data, "
                    "font Ma Shan Zheng under OFL. See public/data/sources.txt.")
    elif group=="gallery":
        slug,kind=image.stem.rsplit("-",1)
        entry=catalog[slug]
        origin=(f"Camera preview of {entry['name']} from the calibrated depth mesh in /survey/{slug}.glb. "
                f"Photography © {entry['artist']}, 深圳职业技术大学. {entry['source']} "
                f"Original JPEG {entry['original']} Rendered with tools/projections.py.")
    elif group=="pairs":
        entry=catalog[image.stem]
        origin=(f"Independent Cycles rendering of {entry['name']} in SZPU-east.blend. "
                "The virtual camera follows the estimated framing of the school photo. "
                "No photographic campus plate is used in this rendering. "
                "Rendered with model/portfolio.py and encoded by tools/plates.mjs. "
                f"Comparison source {entry['source']}")
    elif group=="around" and image.stem.endswith("-detail"):
        station=image.stem.split('-')[0]
        origin=(f"Perspective render from the camera centre of station {station} in SZPU-east.blend. "
                "18.9 mm lens on a 36 x 27 mm gate. Estimated model. "
                "Blender Cycles, model/portfolio.py and tools/detail_views.mjs. See /data/sources.txt.")
    elif group=="around":
        station=image.stem.split('-')[0]
        origin=(f"Blender Cycles equirectangular exterior render from SZPU-east.blend. Camera {station} "
                "in src/angles.json, rendered from the same camera centre as the walk. "
                "Tools: model/regions.py, tools/regions.mjs, tools/panoramas.mjs. See /data/sources.txt.")
    elif group=="paths":
        origin=("Original Blender Cycles view from the Xili residential walkthrough. "
                "Rendered with tools/trace.sh and sampled with tools/chapters.mjs, "
                "using the approximate campus model and mapped roads. See /data/sources.txt.")
    elif group=="models" and image.stem=="canopy":
        origin=("Tree models rendered at four elevations in Blender with model/crown_lod.py. "
                "CC0 plant texture from Poly Haven https://polyhaven.com/a/island_tree_01 and "
                "https://polyhaven.com/a/bark_brown_02 .")
    elif group=="models" and image.stem=="east-overview":
        origin=("Original mobile WebGL rendering from SZPU-east.blend, view 0, 53 degree vertical field of view. "
                "Rendered with tools/mobile_overview.py and src/world.js. See /data/sources.txt.")
    elif match:
        key, id = match.groups()
        model = "Blender model SZPU-" + key + ".blend"
        if group in ("photos", "thumbs"):
            origin = f"Original WebGL exterior rendering from {model}, view {id}. Created with tools/posters.py and src/world.js using the mapped campus and architectural geometry. See /data/sources.txt."
            if group == "thumbs":
                origin += " Thumbnail generated with tools/thumbs.mjs."
        elif group == "atlas":
            origin = f"Original orthographic top view of {model}, rendered by tools/atlas.py. See /data/sources.txt."
        elif group == "models":
            generator = (
                "tools/road_light.py"
                if "contact" in image.name
                else "tools/lamps.py"
                if "lamps" in image.name
                else "tools/reflections.py"
                if "probes" in image.name or "glass" in image.name
                else "tools/walkmap.py"
                if "walk" in image.name or "grade" in image.name
                else "tools/shade.py"
            )
            origin = f"Data texture for {model} generated with {generator} from the original Blender geometry. See /data/sources.txt."
        else:
            raise ValueError(str(image))
    else:
        raise ValueError(str(image))
    note = folder / (group + "-" + image.stem + ".txt")
    note.write_text("Source: " + origin + "\n")
    if not cmd.exists():
        continue
    if (
        subprocess.run([cmd, "embed-prompt", image, "--read"], capture_output=True, text=True).stdout.strip()
        == "Source: " + origin
    ):
        continue
    subprocess.run([cmd, "embed-prompt", image, "--prompt-file", note], capture_output=True, check=True)
if requested:
    assert requested.issubset(found),requested-found
elif cmd.exists():
    subprocess.run([cmd, "embed-prompt", "--scan", "public"], check=True)
