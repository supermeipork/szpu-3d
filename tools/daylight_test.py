"""Compare daylight on matching parts of Cycles and the real-time walk.
Mark visible materials in an extra test-only pass. No photo processing and
no texture baked from reference images: the source stays the 3D mesh.
"""
from pathlib import Path
import base64, json, sys
from PIL import Image
import numpy as np

folder=Path('build/prelight-study' if '--before' in sys.argv else 'build/daylight')
folder.mkdir(exist_ok=True,parents=True)
angles=json.loads(Path('src/angles.json').read_text())
labels=['柳园上坡','柳园单车','柳园岗亭','崇理书院入口','均园上坡','均园单车','均园岗亭','均园宿舍']
names={0:'wall',1:'grass',2:'window',3:'metal',5:'asphalt',6:'pavers',14:'booth',17:'white',18:'yellow',19:'sills'}
sources=Path(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1]!='--read' else Path('delivery')
keys=[k for k in sys.argv[2:] if k in angles] or list(angles)
def sample():
    from browse import page,p,size
    issues=[]
    page.on('pageerror',lambda e:issues.append(str(e)))
    page.on('console',lambda e:issues.append(e.text[:450]) if e.type=='error' else None)
    page.set_default_timeout(172000)
    try:
        size(720,540)
        page.goto('http://127.0.0.1:5281/tools/render.html',wait_until='domcontentloaded')
        page.wait_for_selector("body[data-ready=true]")
        page.evaluate(r"""async()=>{
          const {Walk}=await import('/src/ground.js')
          w.walk=new Walk(w,Object.assign(document.createElement('div'),{innerHTML:'<i></i>'}))
          await w.walk.load('east')
          const materials=new Set()
          window.study={value:0}
          w.model.traverse(mesh=>{
            const m=mesh.material
            if(!m?.defines?.styleId||materials.has(m))return
            materials.add(m)
            const compile=m.onBeforeCompile
            m.onBeforeCompile=(shader,...rest)=>{
              compile(shader,...rest)
              shader.uniforms.study=window.study
              shader.fragmentShader='uniform float study;\n'+shader.fragmentShader.replace('#include <dithering_fragment>',`
                if(study>.5){
                  float mat=styleId;
                  if(styleId==0.&&abs(normW.y)>.88){
                    mat=19.;
                    if(above<.171&&above>.082&&diffuseColor.r>.38)mat=diffuseColor.b<.37?18.:17.;
                  }
                  vec3 albedo=max(diffuseColor.rgb,vec3(.004));
                  vec3 sunTerm=reflectedLight.directDiffuse/albedo;
                  float direct=clamp(dot(sunTerm,vec3(.25,.6,.15))*.77,0.,1.);
                  gl_FragColor=vec4((mat*10.+14.)/255.,91./255.,direct,1.);
                }`)
            }
            m.needsUpdate=true
          })
        }""")
        for key in keys:
            state=page.evaluate("""a=>{
              w.walk.enter(0,[a.x,a.y,a.yaw,a.pitch,18/18.9,a.z])
              w.dirty=true
              w.update(performance.now())
              const normal=w.el.toDataURL('image/png').split(',')[1]
              study.value=1
              w.renderer.setRenderTarget(null)
              w.renderer.render(w.scene,w.camera)
              const labels=w.el.toDataURL('image/png').split(',')[1]
              study.value=0
              return [normal,labels,w.renderer.getContext().getError()]
            }""",angles[key])
            assert not issues and state[2]==0,(state[2],issues)
            for kind,b64 in zip(('lit','id'),state):
                (folder/(key+'-'+kind+'.png')).write_bytes(base64.b64decode(b64))
            print('Calibrated view',key,flush=True)
    finally:
        page.close()
        p.stop()

def compare():
    groups={}
    for key in keys:
        image=sources/('西丽湖-'+labels[list(angles).index(key)]+'.png')
        if not image.is_file():continue
        a=np.asarray(Image.open(folder/(key+'-lit.png')).convert('RGB'))
        m=np.asarray(Image.open(folder/(key+'-id.png')).convert('RGB'))
        b=np.asarray(Image.open(image).convert("RGB").resize((a.shape[1],a.shape[0]),Image.Resampling.LANCZOS))
        for n,name in names.items():
            mask=(m[:,:,0]==14+10*n)&(m[:,:,1]==91)
            if n in [0,5,6]:
                for k in [1,-1]:
                    mask &= np.roll(mask,k,axis=0)&np.roll(mask,k,axis=1)
            for law,sel in [('sky',m[:,:,2]<12),('sun',m[:,:,2]>72)]:
                bits=mask&sel
                if bits.sum()<45:continue
                record=np.column_stack([a[bits],b[bits]])
                groups.setdefault(name+'-'+law,[]).append(record)
    for name,sets in sorted(groups.items()):
        values=np.concatenate(sets).astype('f')
        a,b=values[:,:3],values[:,3:]
        def summary(arr):
            return [int(round(v)) for v in np.median(arr,0)]+[round(float(np.mean(arr)))]
        print(name,len(values),summary(a),'cycles',summary(b),'MAE',round(float(np.abs(a-b).mean()),2))
    assert groups,'No groups found'
if '--read' not in sys.argv:sample()
compare()
