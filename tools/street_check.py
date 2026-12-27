from browse import *
from photos import sheet
from pathlib import Path
import base64

size(800, 500)
visit("http://127.0.0.1:5281/tools/render.html")
page.evaluate(
    """async()=>{let C=(await import('/src/ground.js')).Walk;w.walk=new C(w,Object.assign(document.createElement('div'),{innerHTML:'<i></i>'}));}"""
)
for key in sys.argv[1:] or ["east", "west", "north"]:
    n = page.evaluate(
        """async key=>{if(key!='east')await w.load(key);await w.walk.load(key);return (await import('/src/views.js')).viewsFor(key).length}""",
        key,
    )
    files = []
    for id in range(n):
        img, x, y, z = page.evaluate(
            """i=>{w.walk.enter(i);w.update(performance.now());return [w.el.toDataURL('image/webp',.88).split(',')[1],w.walk.x,w.walk.y,w.walk.z]}""",
            id,
        )
        p = Path("qa/foot" + key + str(id) + ".webp")
        p.write_bytes(base64.b64decode(img))
        print(key, id, x, y, z, flush=True)
        files.append((p, str(id)))
    sheet(files, "foot" + key, 352, 220, 3)
page.close()
p.stop()
