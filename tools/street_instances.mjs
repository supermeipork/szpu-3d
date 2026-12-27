// Compare the mobile model to Blender's unquantized, unbatched export.
// Check transformed corners as well as centres, so a rotation or tilt cannot
// silently change while leaving the centre of a tree or bicycle in place.
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { MeshoptDecoder } from 'meshoptimizer'
import { Vector3,Matrix4,Quaternion } from 'three'

const raw=readFileSync('build/east.glb')
const root=JSON.parse(raw.subarray(20,20+raw.readUInt32LE(12)))
const pending=new Map()
const trees=new Set()
const cycleIDs=new Set()
assert.equal(root.nodes.length,root.scenes[0].nodes.length)
for (const n of root.nodes) {
  const mesh=root.meshes[n.mesh]
  if(!mesh) continue
  if(!n.name.startsWith('植株')&&root.materials[mesh.primitives[0].material].name!=='cycle')continue
  assert(!pending.has(n.name))
  const box=root.accessors[mesh.primitives[0].attributes.POSITION]
  const matrix=new Matrix4().compose(new Vector3(...n.translation||[0,0,0]),new Quaternion(...n.rotation||[0,0,0,1]),new Vector3(...n.scale||[1,1,1]))
  pending.set(n.name,{...box,matrix,name:mesh.name})
}
await MeshoptDecoder.ready
const doc=await new NodeIO().registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({'meshopt.decoder':MeshoptDecoder}).read('public/models/east.glb')
let count=0,groups=0,worst=0
for (const n of doc.getRoot().listNodes()){
  const batch=n.getExtension('EXT_mesh_gpu_instancing')
  if(!batch||n.getName().startsWith('林地_'))continue
  const [prefix,variant,part]=n.getName().split('·')
  const plant=prefix==='植株组'
  const mesh=n.getMesh()
  const ids=plant?n.getExtras().plants:n.getExtras().bicycles
  const pos=mesh.listPrimitives()[0].getAttribute('POSITION')
  const lo=pos.getMinNormalized([]),hi=pos.getMaxNormalized([])
  const t=batch.getAttribute('TRANSLATION'),s=batch.getAttribute('SCALE'),r=batch.getAttribute('ROTATION')
  assert.equal(t.getCount(),ids.length)
  const mat=new Matrix4().fromArray(n.getWorldMatrix())
  groups++
  for(let i=0;i<ids.length;i++){
    const name=plant?['植株'+String(ids[i]).padStart(4,'0'),variant,part].join('·'):ids[i]
    const src=pending.get(name)
    assert(src,name)
    assert.equal(mesh.getName(),src.name)
    const dst=new Matrix4().compose(new Vector3(...t.getElement(i,[])),new Quaternion(...r.getElement(i,[])),new Vector3(...s.getElement(i,[]))).premultiply(mat)
    for(const f of [0,.5,1]){
      const v=new Vector3(...src.min).lerp(new Vector3(...src.max),f).applyMatrix4(src.matrix)
      const w=new Vector3(...lo).lerp(new Vector3(...hi),f).applyMatrix4(dst)
      worst=Math.max(worst,v.distanceTo(w))
    }
    pending.delete(name)
    if(plant)trees.add(ids[i])
    else cycleIDs.add(ids[i])
    count++
  }
}
console.log(trees.size,'avenue trees',cycleIDs.size,'bicycles',count,'transforms in',groups,'batches, largest error',(worst*1000).toFixed(3),'mm')
assert.equal(pending.size,0)
assert.equal(count,trees.size*3+cycleIDs.size)
assert.equal(cycleIDs.size,236)
assert.equal(groups,30)
assert(worst<.001)

