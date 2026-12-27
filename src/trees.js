import * as T from 'three'
import { lampReceivers } from './evening.js'
import { asset } from './asset.js'

// The root, trunk and crown have independent quantization boxes. Group them
// by stable Blender plant ID, retaining each decoded world matrix as-is.
export async function treeAtlas(key) {
  if (key !== 'east') return null
  const tex = await new T.TextureLoader().loadAsync(asset('/models/canopy.webp'))
  tex.colorSpace = T.SRGBColorSpace
  return tex
}

function distantCrowns(root, atlas, total, shared) {
  const g = new T.PlaneGeometry(1, 1)
  const select=new T.InstancedBufferAttribute(new Float32Array(total * 2), 2)
  g.setAttribute('photo', select)
  function tile(shader) {
    shader.vertexShader='attribute vec2 photo;\n'+shader.vertexShader.replace(
      '#include <uv_vertex>',
      '#include <uv_vertex>\n vMapUv = (photo + .016 + vMapUv*.968)*.25;'
    )
  }
  const m=new T.MeshLambertMaterial({map:atlas, alphaTest:.38, side:T.DoubleSide})
  m.name='canopy'
  m.onBeforeCompile=shader=>{
    tile(shader)
    shader.uniforms.timeMode=shared.timeMode
    shader.fragmentShader='uniform float timeMode;\n'+shader.fragmentShader
      .replace('#include <normal_fragment_begin>',
        '#include <normal_fragment_begin>\n normal = mat3(viewMatrix)*normalize(vec3(.16,1.,.12));'
      ).replace('#include <opaque_fragment>', `
        // A crown is roughly spherical, independent of the view-facing quad.
        // Preserve the baked light direction while receiving real building shade.
        vec3 leaf=outgoingLight*.331+diffuseColor.rgb*mix(.132,.026,smoothstep(1.,2.,timeMode));
        float lum=dot(leaf,vec3(.2126,.7152,.0722));
        outgoingLight=mix(leaf,vec3(lum),.14);
        #include <opaque_fragment>
      `)
  }
  const d=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking, map:atlas, alphaTest:.54, side:T.DoubleSide})
  d.onBeforeCompile=tile
  const obj=new T.InstancedMesh(g,m,total)
  obj.customDepthMaterial=d
  obj.name='行道树 · 远景'
  obj.castShadow=obj.receiveShadow=true
  obj.frustumCulled=false
  root.add(obj)
  return {obj,select}
}

export function assembleAvenue(root,atlas,shared) {
  if(!atlas) return null
  root.updateMatrixWorld(true)
  const parts = new Map(), trees = new Map(), original = []
  const materials=new Map()
  function material(src) {
    const name=src.name
    if(materials.has(name)) return materials.get(name)
    const leaf=name==='spray'
    const m=new T.MeshLambertMaterial({
      map:src.map, side:T.DoubleSide, vertexColors:true, alphaTest:leaf?.34:0,
    })
    m.name=name
    if(m.map) {
      m.map.colorSpace=T.SRGBColorSpace
      m.map.anisotropy=leaf?2:4
    }
    m.onBeforeCompile=shader=>{
      shader.uniforms.timeMode=shared.timeMode
      shader.fragmentShader='uniform float timeMode;\n'+shader.fragmentShader
      if(name==='lime') shader.fragmentShader=shader.fragmentShader.replace(
        '#include <color_fragment>',
        '#include <color_fragment>\n diffuseColor.rgb=vec3(.53,.549,.55)+diffuseColor.rgb*.79;'
      )
      if(leaf) shader.fragmentShader=shader.fragmentShader.replace(
        '#include <opaque_fragment>',
        'outgoingLight=mix(outgoingLight,vec3(dot(outgoingLight,vec3(.2126,.7152,.0722))),.12)*vec3(1.04,.997,1.09);\n'+
        'outgoingLight+=diffuseColor.rgb*mix(vec3(.19,.22,.19),vec3(.014,.026,.05),smoothstep(1.,2.,timeMode));\n#include <opaque_fragment>'
      )
      if(!leaf)lampReceivers(shader,shared)
    }
    m.customProgramCacheKey=()=>name
    materials.set(name,m)
    return m
  }
  root.traverse(n=>{
    if(!n.isMesh || !n.name.startsWith('植株') || !['bark','lime','spray'].includes(n.material.name)) return
    const [group,variant]=n.name.split('·')
    if(!parts.has(n.geometry)) parts.set(n.geometry,{n:0,mat:material(n.material)})
    const link=parts.get(n.geometry)
    const painted=n.material.name==='lime'
    if(painted)n.geometry.computeBoundingBox()
    for(let i=0;i<(n.isInstancedMesh?n.count:1);i++){
      const id=n.isInstancedMesh?(n.userData.plants?.[i]??variant+'_'+i):group
      if(!trees.has(id))trees.set(id,{meshes:[],variant:Number(variant)%4})
      const t=trees.get(id)
      const matrix=new T.Matrix4()
      if(n.isInstancedMesh)n.getMatrixAt(i,matrix)
      matrix.premultiply(n.matrixWorld)
      link.n++
      t.meshes.push([link,matrix])
      if(painted) {
        // Tree paint ends at 1.19 metres and the flared roots start below grade.
        const box=n.geometry.boundingBox
        const scale=new T.Vector3().setFromMatrixScale(matrix)
        const sizeY=(box.max.y-box.min.y)*scale.y/1.44
        const sizeX=scale.x/scale.y*sizeY
        t.center=new T.Vector3().setFromMatrixPosition(matrix)
        t.center.y+=box.min.y*scale.y+5.95*sizeY
        t.height=sizeY*17
        t.width=sizeX*17
      }
    }
    original.push(n)
  })
  for(const n of original){
    n.removeFromParent()
    if(n.isInstancedMesh)n.dispose()
  }
  for(const src of new Set(original.map(n=>n.material))) src.dispose()
  for(const [geo,part] of parts) {
    const obj=part.obj=new T.InstancedMesh(geo,part.mat,part.n)
    obj.name='行道树 · 近景 '+part.mat.name
    obj.receiveShadow=obj.castShadow=true
    obj.frustumCulled=false
    root.add(obj)
  }
  const {obj:far,select}=distantCrowns(root,atlas,trees.size,shared)
  const temp=new T.Object3D(), delta=new T.Vector3()
  const previous=new T.Vector3(9000,-9000,0)
  const sites=Array.from(trees.values()).filter(t=>t.center)
  for(const site of sites){
    const {x,z}=site.center
    const n=Math.abs(Math.sin(x*122.37+z*7.61)*4539.37)%1
    const t=Math.sin(x*.12-z*.077)
    const l=.79+n*.28+t*.109
    site.tint=new T.Color().setRGB(l*(.88+.46*n),l*(.865+.069*t),l*(.84+.31*(1-n)))
  }
  far.setColorAt(0,new T.Color())
  const oldAxis=new T.Vector3()
  let oldReach,oldCone
  return (eye,reach,dir=null,cone=0) => {
    if(eye.distanceToSquared(previous)<3 && reach===oldReach && oldCone===cone &&
       (dir?oldAxis.dot(dir)>.996:oldAxis.lengthSq()===0))return
    previous.copy(eye)
    oldReach=reach
    oldCone=cone
    if(dir)oldAxis.copy(dir)
    else oldAxis.set(0,0,0)
    far.count=0
    for(const part of parts.values()) part.obj.count=0
    for(const tree of sites) {
      const {center,height,width}=tree
      const distSq=delta.subVectors(center,eye).lengthSq()
      // Keep trunks behind the camera when their shadow can reach the user.
      // Beyond that, crowns still contribute a shadow from the far atlas.
      const view = !dir || distSq<19*19 || delta.dot(dir)>cone*Math.sqrt(distSq)-9
      if(distSq<reach*reach && view) {
        for(const [part,matrix] of tree.meshes)
          part.obj.setMatrixAt(part.obj.count++,matrix)
      } else {
        delta.negate().normalize()
        const level=Math.min(3,Math.max(0,Math.round(Math.asin(delta.y)*6/Math.PI)))
        temp.position.copy(center)
        temp.rotation.set(-Math.asin(delta.y),Math.atan2(delta.x,delta.z),0,'YXZ')
        temp.scale.set(width,T.MathUtils.lerp(height,width,Math.max(0,delta.y)**2),1)
        temp.updateMatrix()
        select.setXY(far.count,tree.variant,level)
        far.setColorAt(far.count,tree.tint)
        far.setMatrixAt(far.count++,temp.matrix)
      }
    }
    far.instanceColor.needsUpdate=select.needsUpdate=far.instanceMatrix.needsUpdate=true
    for(const {obj} of parts.values()) obj.instanceMatrix.needsUpdate=true
  }
}
