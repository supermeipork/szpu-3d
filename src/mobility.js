import * as T from 'three'
import { lampReceivers } from './evening.js'
import { MeshoptSimplifier as simplify } from 'meshoptimizer/simplifier'

// Only transfer the full resolution set. Far parking rows reuse the original
// paint, transforms, normals and positions, with a shorter triangle list.
export const cycleSupport = simplify.supported ? simplify.ready : Promise.resolve()
function simpler(source) {
  if (!simplify.supported || !source.index) return source
  const p=source.attributes.position, coords = new Float32Array(3*p.count)
  for(let i=0;i<p.count;i++){
    coords[3*i]=p.getX(i)
    coords[3*i+1]=p.getY(i)
    coords[3*i+2]=p.getZ(i)
  }
  const [indices] = simplify.simplify(new Uint32Array(source.index.array), coords,3, 870*3,.012,['Permissive','Prune'])
  if(!indices.length) return source
  const g=new T.BufferGeometry()
  for(const [name,attr] of Object.entries(source.attributes))g.setAttribute(name,attr)
  g.setIndex(new T.BufferAttribute(new Uint16Array(indices),1))
  g.boundingBox=source.boundingBox
  g.boundingSphere=source.boundingSphere
  return g
}

// Batch linked bicycles by geometry. Keep nearby bikes in every direction
// for contact shadows, then restrict detail to the visible side of the street.
export function assembleCycles(root,shared) {
  root.updateMatrixWorld(true)
  const groups = new Map(), remove = []
  root.traverse(n=>{
    if (!n.isMesh || n.material.name !== 'cycle') return
    if (!groups.has(n.geometry)) groups.set(n.geometry, [])
    const entries=groups.get(n.geometry)
    for(let i=0;i<(n.isInstancedMesh?n.count:1);i++){
      const matrix=new T.Matrix4()
      if(n.isInstancedMesh)n.getMatrixAt(i,matrix)
      matrix.premultiply(n.matrixWorld)
      entries.push({matrix,center:new T.Vector3().setFromMatrixPosition(matrix)})
    }
    remove.push(n)
  })
  if (!remove.length) return null
  for (const n of remove) {
    n.removeFromParent()
    if(n.isInstancedMesh)n.dispose()
  }
  for (const m of new Set(remove.map(n=>n.material))) m.dispose()
  const mat = new T.MeshStandardMaterial({vertexColors:true,roughness:.53,metalness:.23,side:T.DoubleSide})
  mat.name = 'cycle'
  mat.onBeforeCompile=shader=>lampReceivers(shader,shared)
  const batches = []
  function batch(geometry,n,name){
    const obj=new T.InstancedMesh(geometry,mat,n)
    obj.name = '自行车 · '+name
    obj.receiveShadow=obj.castShadow=true
    obj.frustumCulled=false
    obj.count=0
    obj.instanceMatrix.setUsage(T.DynamicDrawUsage)
    root.add(obj)
    return obj
  }
  for (const [geometry,entries] of groups) {
    batches.push({near:batch(geometry,entries.length,'近景'),far:batch(simpler(geometry),entries.length,'街景'),entries})
  }
  const v=new T.Vector3()
  return (eye,dir=null,cone=0,quick=false) => {
    const limit = (quick ? 67 : 113)**2
    const capture = (quick ? 15 : 32)**2
    for(const {near,far,entries} of batches){
      near.count=far.count=0
      for(const {matrix,center} of entries){
        const dist=v.subVectors(center,eye).lengthSq()
        if(dist>limit || (dir && dist>12*12 && v.dot(dir)<cone*Math.sqrt(dist)-3.5))continue
        const obj=dist<capture && (!dir||dist<36||v.dot(dir)>-2)?near:far
        obj.setMatrixAt(obj.count++,matrix)
      }
      for(const obj of [near,far]){
        obj.visible=!!obj.count
        if(obj.visible)obj.instanceMatrix.needsUpdate=true
      }
    }
  }
}
