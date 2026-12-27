"""Small reference renders of the distinct surfaces, plus a snapshot of actual scene cost."""

from browse import *
from photos import sheet
from pathlib import Path
import base64

size(962, 589)
visit("http://127.0.0.1:5281/tools/render.html")
page.evaluate(
    """async()=>{let C=(await import('/src/ground.js')).Walk;w.walk=new C(w,Object.assign(document.createElement('div'),{innerHTML:'<i></i>'}));await w.walk.load('east');window.eyes=(await import('/src/views.js')).viewsFor('east')}"""
)
files = []
for v in sys.argv[1:] or [
    "0",
    "1",
    "12",
    "13",
    "14",
    "7",
    "4",
    "2",
    "9",
    "3",
    "5",
    "6",
    "w3",
    "w7",
    "w12",
    "w13",
    "w14",
    "w2",
    "w4",
    "w6",
]:
    img, x, y, z, n, t = page.evaluate(
        """v=>{
 const a=v.startsWith('w'),id=parseInt(v.replace(/^w/,''))
 if(a)w.walk.enter(id)
 else {if(w.walk.active)w.walk.exit();w.goto(eyes[id],0)}
 const start=performance.now();w.update(performance.now())
 return [w.el.toDataURL('image/webp',.91).split(',')[1],w.walk.x,w.walk.y,w.walk.z,w.post?.cost?.triangles||w.renderer.info.render.triangles,Math.round(performance.now()-start)]
}""",
        v,
    )
    dest = Path("qa/check" + v + ".webp")
    dest.write_bytes(base64.b64decode(img))
    print(v, x, y, z, n, t, flush=True)
    files.append((dest, v))
sheet(files, "detailcheck", 421, 263, 3)
page.close()
p.stop()
