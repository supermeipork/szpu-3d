"""Export a top-down image for each park. Write to build/ to prevent Vite from reloading."""

from browse import *
from pathlib import Path
import base64

size(1176, 1176)
Path("build/atlas").mkdir(parents=True, exist_ok=True)
visit("http://127.0.0.1:5281/tools/render.html")
for key in sys.argv[1:] or ("east", "west", "north"):
    data = page.evaluate("""async k=>{if(k!=='east')await w.load(k);return window.plan(k)}""", key)
    dest = Path("build/atlas/" + key + ".webp")
    dest.write_bytes(base64.b64decode(data))
    print(dest, dest.stat().st_size, flush=True)
page.close()
p.stop()
