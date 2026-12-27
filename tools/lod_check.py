"""Measure GPU work at a fixed camera, in motion and again after settling."""
from browse import *

try:
    size(1116, 700)
    visit("http://127.0.0.1:5281/tools/render.html")
    page.evaluate("""async()=>{
      window.eyes=(await import('/src/views.js')).viewsFor('east')
      let C=(await import('/src/ground.js')).Walk
      w.walk=new C(w,Object.assign(document.createElement('div'),{innerHTML:'<i></i>'}))
      await w.walk.load('east')
    }""")
    for i in sys.argv[1:] or ('0','1','3','7','w20','w21','w22','w23','w24'):
        rows = []
        page.evaluate("""view=>{
          const id=parseInt(view.replace(/^w/,''))
          if(view.startsWith('w')) w.walk.enter(id)
          else {if(w.walk.active)w.walk.exit();w.goto(eyes[id],0)}
        }""",i)
        for step in (-1,0,1,2,3):
            res=page.evaluate("""step=>{
              w.interacting=step===1||step===2
              w.dirty=true
              const t0=performance.now()
              w.update(t0+(step+1)*180)
              const work=w.post.cost
              w.el.toDataURL('image/jpeg',.65)
              return [work.triangles,w.el.width,work.calls,Math.round(performance.now()-t0),w.post.base.samples]
            }""",step)
            if step>=0: rows.append(res)
            print(i,step,res,flush=True)
        assert rows[-1][:2] == rows[0][:2], rows
        assert rows[1][0] <= rows[-1][0] and rows[2][1] <= rows[-1][1], rows
    print('PASS Resting detail and resolution return after each interaction.',flush=True)
finally:
    page.close()
    p.stop()
