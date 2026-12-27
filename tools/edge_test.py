"""Compare the mobile screen resolve to a fresh 4-sample spatial reference.

Only the final composition pass changes between the raw and resolved screen.
A second render with twice the linear dimensions estimates pixel coverage.
"""
from pathlib import Path
import base64,json,sys,math,io
from PIL import Image
import numpy as np

keys=json.loads(Path('src/angles.json').read_text())
out=Path('build/resolve-test')
out.mkdir(exist_ok=True)
requested=[k for k in sys.argv[1:] if k in keys] or list(keys)


def save():
    from browse import page,p,size
    issues=[]
    page.on('pageerror',lambda e:issues.append(str(e)))
    page.on('console',lambda e:issues.append(e.text[:720]) if e.type=='error' else None)
    try:
        page.set_default_timeout(200000)
        size(552,414)
        page.goto('http://127.0.0.1:5281/tools/render.html',wait_until='domcontentloaded')
        page.wait_for_selector("body[data-ready=true]")
        page.evaluate("""async()=>{
            const {Walk}=await import('/src/ground.js')
            w.walk=new Walk(w,Object.assign(document.createElement('div'),{innerHTML:'<i></i>'}))
            await w.walk.load('east')
        }""")
        for k in requested:
            data=keys[k]
            pos=[data[q] for q in ('x','y','yaw','pitch')]+[18/18.9,data['z']]
            before,after,ref,err=page.evaluate("""target=>{
              w.walk.enter(0,target)
              w.dirty=true
              w.renderer.setPixelRatio(1)
              w.update(performance.now())
              const post=w.post
              function read(s){
                post.uniforms.edgeGain.value=s
                w.renderer.render(post.scene,post.camera)
                return w.el.toDataURL('image/png').split(',')[1]
              }
              if(!w.mobile||post.base.samples||post.uniforms.edgeGain.value!==1)throw Error('expected mobile pass')
              const a=read(0),b=read(1)
              w.renderer.setPixelRatio(2)
              post.draw(w,false)
              const ref=read(0)
              return [a,b,ref,w.renderer.getContext().getError()]
            }""",pos)
            assert not err and not issues,(err,issues)
            for name,shot in zip(('before','after','ref'),[before,after,ref]):
                (out/(k+'-'+name+'.png')).write_bytes(base64.b64decode(shot))
            print('Edges rendered',k,flush=True)
    finally:
        page.close()
        p.stop()


def evaluate():
    old=new=filtered=plain=0
    for k in requested:
        def load(s):
            return np.asarray(Image.open(out/(k+'-'+s+'.png')).convert('RGB'),dtype='f')/255
        a,b,r=map(load,('before','after','ref'))
        assert a.shape==b.shape==(414,552,3)
        assert r.shape==(828,1104,3)
        # Integrate each four-pixel group in approximately linear light.
        ref=np.mean((r**2.2).reshape(a.shape[0],2,a.shape[1],2,3),axis=(1,3))**(1/2.2)
        lum=ref@np.array([.2126,.7152,.0722],dtype='f')
        dif=np.maximum(abs(np.diff(lum,axis=0,prepend=lum[:1,:])),abs(np.diff(lum,axis=1,prepend=lum[:,:1])))
        sharp=(dif>.077)|(np.roll(dif,-1,0)>.077)|(np.roll(dif,-1,1)>.077)
        flat=dif<.012
        ra=(ref-a)**2
        rb=(ref-b)**2
        before=np.mean(ra[sharp])
        after=np.mean(rb[sharp])
        print(k,'RMS at edges',round(255*math.sqrt(before),3),round(255*math.sqrt(after),3),
              'all pixels',round(255*math.sqrt(ra.mean()),3),round(255*math.sqrt(rb.mean()),3),
              'flat',round(255*math.sqrt(ra[flat].mean()),3),round(255*math.sqrt(rb[flat].mean()),3))
        old+=before;new+=after;filtered+=rb.mean();plain+=ra.mean()
        assert np.count_nonzero(a!=b)>2000
        assert after<before*1.02 and rb.mean()<ra.mean()*1.02
    print('Overall RMS reduction % edges / full',round(100*(1-math.sqrt(new/old)),2),round(100*(1-math.sqrt(filtered/plain)),2))
    assert new<old*.95 and filtered<plain
    print('EDGE PASS')

if '--read' not in sys.argv:save()
evaluate()
