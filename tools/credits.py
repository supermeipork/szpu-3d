"""Write one visible source and one original camera URL per photo study."""
from pathlib import Path
import json, subprocess

file = Path("public/data/sources.txt")
marker = "实景投影机位与摄影署名"
section = "校方全景导览链接"
base = file.read_text().split(marker)[0].split(section)[0].rstrip()
official = json.loads(subprocess.check_output(["node","--input-type=module","-e",
    "import {panoramas} from './src/official.js';console.log(JSON.stringify(panoramas))"]))
assert len(official) == len({r[0] for r in official}) == 20
data = json.loads(Path("src/catalog.json").read_text())
lines = [base, "", section]
for pano,title,_ in official:
    lines.append(f"{title}　https://gis.szpu.edu.cn/pano/#/?panoid={pano}")
lines += ["", marker]
for i, photo in enumerate(data, 1):
    lines += [
        "",
        "{:02d}　{}　{}".format(i, photo["name"], photo["artist"]),
        "相册　" + photo["source"],
        "原图　" + photo["original"],
    ]
file.write_text("\n".join(lines) + "\n")
print("PHOTO CREDITS", len(data), flush=True)

