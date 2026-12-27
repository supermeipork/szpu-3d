"""Render the two sloping streets in WebGL and measure the sky-bake contribution."""
import io,base64,json,math,sys
from pathlib import Path
import numpy as np
from PIL import Image
from browse import page, p, size

out=Path("qa")
out.mkdir(exist_ok=True)
angles=json.loads(Path("src/angles.json").read_text())
url=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:5281'
issues=[]
page.on('pageerror',lambda err:issues.append(str(err)))
page.on("console",lambda m:issues.append(m.text[:300]) if m.type=="error" else None)
page.set_default_timeout(165000)
try:
    size(872,654)
    page.goto(url.rstrip('/')+'/tools/render.html',wait_until='domcontentloaded')
    page.wait_for_selector("body[data-ready=true]")
    pixels=page.evaluate("""async()=>{
        const {Walk}=await import('/src/ground.js')
        w.walk=new Walk(w,Object.assign(document.createElement('div'),{innerHTML:'<i></i>'}))
        await w.walk.load('east')
        const m=w.shared.streetVisibility.value
        return [w.shared.streetOn.value,m?.image.width,m?.image.height,m?.image.data.length]
    }""")
    print("Street map",pixels,flush=True)
    assert pixels[0]==1 and pixels[1]==pixels[2] and pixels[1]**2==pixels[3]
    for scene in sys.argv[2:] or ['willow1','jun2','jun1','willow2','gate','court']:
        a=angles.get(scene)
        if a:
            target=[a[k] for k in ['x','y','yaw','pitch']]+[18/18.9,a['z']]
        else:
            target=[377,5.5,math.pi/2,.05,.91] if scene=='gate' else [-53.,343.,.0,-.12,.88]
        state=page.evaluate("""target=>{
            w.walk.enter(0,target)
            w.dirty=true
            w.update(performance.now())
            const data=[...w.camera.position.toArray(),w.camera.fov,w.camera.aspect]
            const snap=value=>{
                w.shared.streetOn.value=value
                w.post.draw(w,false)
                return w.el.toDataURL("image/png").split(',')[1]
            }
            const base=snap(0),shade=snap(1)
            return [data,base,shade,w.renderer.getContext().getError()]
        }""",target)
        coords,before,after,err=state
        assert err==0 and not issues,(issues,err)
        x,z,my,fov,aspect=coords
        if a:
            assert abs(x-a['x'])+abs(z-a['z'])+abs(my+a['y'])<.004,coords
        expected=360/math.pi*math.atan(target[4]*min(1.035,math.sqrt(.75/aspect),1.19/aspect))
        assert abs(fov-expected)<.0001,(fov,expected)
        def raster(data,tag):
            png=base64.b64decode(data)
            (out/('light-'+scene+'-'+tag+'.png')).write_bytes(png)
            return np.asarray(Image.open(io.BytesIO(png)).convert('RGB'),dtype='i2')
        diff=(raster(before,'before')-raster(after,'after')).mean(axis=2)
        print(scene,'FOV',round(fov,3),'darker',int((diff>1).sum()),'lighter',int((diff<-1).sum()),
              'area',round(float((np.abs(diff)>1).mean()),3),flush=True)
        # Open paving becomes lighter, sheltered areas under the wheels darker.
        # The roofs and upper façades must be unchanged.
        assert diff.max()>5 and 20<(np.abs(diff)>1).sum()<.67*diff.size,(scene,diff.min(),diff.max())
        assert np.mean(np.abs(diff[:len(diff)//6])>1)<.005,scene
    print('Street shader, coordinates and lens PASS')
finally:
    page.close()
    p.stop()
