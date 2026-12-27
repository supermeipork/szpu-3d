"""Bake small on-site panoramas for plaza steel, glass panes and booth windows.

Use the same decoded meshes, vegetation, sunlight, textures and grading as in the
WebGL model. Reproject the six linear cubemap faces into a single sRGB atlas.
"""
from browse import *
from pathlib import Path
import base64, json

sites=json.loads(Path('src/probes.json').read_text())
assert len(sites)==8
size(768,768)
visit("http://127.0.0.1:5281/tools/render.html")
try:
    page.evaluate("""() => {
      const T=window.T
      w.shared.mirrorReady.value=w.shared.probeReady.value=0
      if(w.shared.glassReady)w.shared.glassReady.value=0
      window.probes=[]
      window.take=({position,face,minZ})=>{
        const target=new T.WebGLCubeRenderTarget(face,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter})
        const d=new T.CubeCamera(minZ,14900,target)
        d.position.set(...position)
        w.camera.position.copy(d.position)
        w.sky.position.copy(d.position)
        w.focusSun()
        w.avenue?.(d.position,49)
        w.cycles?.(d.position)
        w.details?.(d.position,false)
        w.woods?.(null)
        w.renderer.shadowMap.needsUpdate=true
        d.update(w.renderer,w.scene)
        probes.push(target)
      }
      window.compose=([columns,rows,side])=>{
        const camera=new T.OrthographicCamera(-1,1,1,-1,0,2)
        camera.position.z=1
        const scene=new T.Scene()
        const uniforms={tile:{value:null}}
        const mat=new T.ShaderMaterial({
          uniforms,
          vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
          fragmentShader:`uniform samplerCube tile;
            varying vec2 v;
            void main(){
              float t=(v.x-.5)*6.2831853;
              float p=(v.y-.5)*3.14159265;
              vec3 dir=vec3(sin(t)*cos(p),sin(p),cos(t)*cos(p));
              gl_FragColor=textureCube(tile,dir);
              #include <colorspace_fragment>
            }`
        })
        scene.add(new T.Mesh(new T.PlaneGeometry(2,2),mat))
        const r=w.renderer
        r.setPixelRatio(1)
        r.setSize(columns*side,rows*side/2)
        r.autoClear=false
        r.clear()
        for(const [i,v] of probes.entries()){
          r.setViewport((i%columns)*side,Math.floor(i/columns)*side/2,side,side/2)
          uniforms.tile.value=v.texture
          r.render(scene,camera)
        }
        const image=w.el.toDataURL('image/webp',.94).split(',')[1]
        r.autoClear=true
        r.setViewport(0,0,columns*side,rows*side/2)
        probes.forEach(o=>o.dispose())
        probes=[]
        mat.dispose()
        return image
      }
    }""")
    for name,points,face,shape,minZ in [
        ('probes',[[225,2.19,-5.5],[354,10.62,-5.5]],256,[1,2,768],1.15),
        ('glass',sites,320,[2,4,1024],.21)]:
        if sys.argv[1:] and name not in sys.argv[1:]:continue
        for i,pos in enumerate(points):
            page.evaluate("p=>take(p)",dict(position=pos,face=face,minZ=minZ))
            print(name,i+1,len(points),pos,flush=True)
        raw=page.evaluate("shape=>compose(shape)",shape)
        out=Path("build/east-"+name+".webp")
        out.write_bytes(base64.b64decode(raw))
        print(out,out.stat().st_size,flush=True)
finally:
    page.close()
    p.stop()

