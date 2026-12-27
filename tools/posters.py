"""Capture the actual WebGL model for navigation, slow connections and non-WebGL browsers."""

from browse import *
from pathlib import Path
from photos import sheet
import base64

Path("build/photos").mkdir(parents=True, exist_ok=True)
size(int(os.getenv("SIZE", "1360")), int(int(os.getenv("SIZE", "1360")) * 0.626))
visit("http://127.0.0.1:5281/tools/render.html")
for key in sys.argv[1:] or ("east", "west", "north"):
    files = []
    page.evaluate("""async key=>{if(key!='east')await w.load(key)}""", key)
    a = page.evaluate("async (k)=>(await import('/src/views.js')).viewsFor(k)", key)
    for v in a:
        data = page.evaluate(
            """v=>{w.goto(v,0);w.update(performance.now());return w.el.toDataURL('image/webp',.89).split(',')[1]}""",
            v,
        )
        dest = Path("build/photos/" + key + str(v["id"]) + ".webp")
        dest.write_bytes(base64.b64decode(data))
        print(dest, dest.stat().st_size, flush=True)
        files.append((dest, v["short"]))
    sheet(files, "gallery" + key, 358, 221, 3)

page.close()
p.stop()
