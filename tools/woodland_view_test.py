"""Compare the exact same WebGL frame with and without per-instance culling."""
from browse import *
try:
    size(812,508)
    visit((sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:5281')+'/tools/render.html')
    count=page.evaluate("""async ()=>{
        window.eyes=(await import('/src/views.js')).viewsFor('east')
        const {Walk}=await import('/src/ground.js')
        w.walk=new Walk(w,Object.assign(document.createElement('div'),{innerHTML:'<i></i>'}))
        await w.walk.load('east')
        let plants=0
        w.model.traverse(o=>{if(o.isInstancedMesh&&o.material.name.startsWith('crown'))plants+=o.count})
        return plants
    }""")
    assert count==7440,count
    for v in sys.argv[2:] or ['7','w20','w21','1','3','0']:
        data=page.evaluate("""v=>{
            if(w.walk.active)w.walk.exit()
            if(v[0]==='w')w.walk.enter(+v.slice(1))
            else w.goto(eyes[+v],0)
            w.dirty=true
            w.update(performance.now())
            function read(){return w.el.toDataURL('image/png')}
            // First draw can include the shadow atlas or lake reflection.
            // Compare the two main passes alone with that same cache.
            w.post.draw(w,false)
            const reduced=w.post.cost.triangles
            const img=read()
            w.woods(null)
            w.post.draw(w,false)
            const full=w.post.cost.triangles, before=read()
            w.woods(w.camera)
            w.post.draw(w,false)
            return {reduced, full, same:read()===before, stable:img===before}
        }""",v)
        print(v,data,flush=True)
        assert data['reduced']<data['full'] and data['same'] and data['stable'],(v,data)
finally:
    page.close()
    p.stop()
