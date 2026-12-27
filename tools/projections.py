"""WebGL camera check, including projection boundaries and the neutral pose."""
from browse import *
import json,base64,math
from pathlib import Path
from PIL import Image
import numpy as np
import io

out=Path("build/projected")
out.mkdir(parents=True,exist_ok=True)
size(1116,700)
visit("http://127.0.0.1:5281/tools/lens.html")
tests=[item['slug'] for item in page.evaluate('catalog')] if '--all' in sys.argv else sys.argv[1:]
for i,station in enumerate(page.evaluate("catalog")):
    slug=station['slug']
    if tests and slug not in tests:continue
    if i:page.evaluate("(i)=>photo.load(catalog[i])",i)
    def sample(name,expr,webp=False):
        img=page.evaluate("""([expr,mode])=>{
          photo.size();eval(expr)
          return photo.el.toDataURL(mode?'image/webp':'image/png',.91).split(',')[1]
        }""",[expr,webp])
        p=out/(slug+'-'+name+('.webp' if webp else '.png'))
        p.write_bytes(base64.b64decode(img))
        return Image.open(p)
    if tests:
        size(920,576)
        assert page.evaluate("photo.mesh.geometry.getAttribute('_view_depth')?.count")==station["vertices"]
        sample('normal','photo.reset(true)')
        for k,params in enumerate([[.5,.65,1,1,-1],[.522,.51,1,-1,1],[.21,.74,2.11,-1,1],[1,1,4,1,1],[0,0,1.003,-1,1]]):
            a=np.asarray(sample('move'+str(k),'photo.restore('+str(params)+')').convert('RGB'))
            assert not any((edge.max(axis=1)==0).mean()>.2 for edge in [a[0,:],a[-1,:],a[:,0],a[:,-1]]), (slug,k)
            assert page.evaluate("photo.mesh.material.uniforms.movingCamera.value"),(slug,k)
        # The optional vertex attribute must actually affect the shifted
        # projection. A missing GLTF attribute silently reads as zero.
        variant=page.evaluate("""()=>{
          function snap(active){
            photo.mesh.material.uniforms.movingCamera.value=active
            photo.renderer.render(photo.scene,photo.camera)
            return photo.el.toDataURL('image/png')
          }
          return snap(false)!==snap(true)
        }""")
        assert variant,slug
    size(station['width'],station['height'])
    a=sample('true','photo.reset(true);photo.draw(true)')
    assert not page.evaluate('photo.mesh.material.uniforms.movingCamera.value')
    # Measure reproduction error at the unshifted sensor, before webp encoding.
    with np.load('build/fields/'+slug+'.npz') as data:
        ref=Image.open(data['photo'].item()).convert("RGB")
    delta=np.abs(np.asarray(a.convert('RGB'),dtype='i2')-np.asarray(ref,dtype='i2'))
    print(slug,round(delta.mean(),3),delta.max(),np.percentile(delta,99.8),flush=True)
    assert delta.mean()<2.8,(slug,delta.mean())
    size(1308,round(1308*station['height']/station['width']))
    sample('preview','photo.draw(true)',True)
    size(320,201)
    sample('thumb','photo.reset(true)',True)
page.close()
p.stop()
