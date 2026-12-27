"""Test GLB animation and the reflected surface on the lake, including continuity and reduced motion."""

from browse import *
import base64
from pathlib import Path

size(745, 463)
page.emulate_media(reduced_motion="reduce")
try:
    visit("http://127.0.0.1:5281/tools/render.html")
    initial = page.evaluate("""async()=>{
  const {Walk}=await import('/src/ground.js')
  w.walk=new Walk(w,Object.assign(document.createElement('div'),{innerHTML:'<i></i>'}))
  await w.walk.load('east')
  w.walk.enter(3)
  w.update(0)
  return [w.shore.birds.length,w.shared.mirrorReady.value,w.shore.update(w,50,false)]
 }""")
    print("Near lake", initial, flush=True)
    assert initial == [3, 1, False]
    for i in range(2):
        data = page.evaluate(
            """s=>{
   w.shore.pose(s)
   w.dirty=true
   w.update(s*1000)
   return [w.el.toDataURL('image/webp',.9).split(',')[1],w.shore.birds.map(x=>x.node.position.toArray())]
  }""",
            i * 9,
        )
        Path(f"qa/lake-frame{i}.webp").write_bytes(base64.b64decode(data[0]))
        print("Birds at", 9 * i, "seconds", data[1], flush=True)
    assert Path("qa/lake-frame0.webp").read_bytes() != Path("qa/lake-frame1.webp").read_bytes()
    stats = page.evaluate("""()=>{
  const a=w.shore
  let mind=Infinity,peak=0
  const pts=a.birds.map(b=>b.node.position.clone())
  for(let t=0;t<=3100;t+=.125){
   a.pose(t)
   const [p,q]=a.birds
   mind=Math.min(mind,p.node.position.distanceTo(q.node.position))
   for(let i=0;i<a.birds.length;i++){
    const v=a.birds[i].node.position
    if(t>0)peak=Math.max(peak,v.distanceTo(pts[i])/.125)
    pts[i].copy(v)
   }
  }
  w.reduced=false
  const active=[100,200,370,540,710].map(n=>a.update(w,n,false))
  return [mind,peak,active]
 }""")
    print("Nearest distance / peak speed / slow device", stats)
    assert stats[0] > 1.9 and stats[1] < 0.46
    assert stats[2] == [False, True, True, False, False]
    print("PASS: lake animation, paths, reflection, and motion preference")
finally:
    page.close()
    p.stop()
