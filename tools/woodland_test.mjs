// Independently compare the locations, spans and orientations of every
// EXT_mesh_gpu_instancing crown to those of the Blender objects. The same
// topology must be visible from a drone, from the lake and from ground level.
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { MeshoptDecoder } from 'meshoptimizer'
import { Box3,Vector3,Matrix4,Quaternion } from 'three'

const raw=readFileSync('build/east.glb')
const source=JSON.parse(raw.subarray(20,20+raw.readUInt32LE(12)))
const {woodland}=JSON.parse(readFileSync('build/east-land.json','utf8'))
const geo=source.meshes.filter(m=>m.name.startsWith('山林树冠母本'))
assert.equal(geo.length,11)
assert.equal(woodland.length,source.nodes.filter(n=>/^山林\d+·\d+$/.test(n.name)).length)
const bounds=(min,max)=>new Box3(new Vector3(...min),new Vector3(...max))
const shape=new Map(geo.map(m=>{
  const {min,max}=source.accessors[m.primitives[0].attributes.POSITION]
  return [m.name,bounds(min,max)]
}))
const expected=new Map()
const axis=new Vector3(0,1,0)
for(const [x,y,z,r,h,a,t] of woodland){
  // Quantized bounds are centred at the transformed mesh centre. This
  // point (not the trunk) is what the spatial batches are built around.
  const matrix=new Matrix4().compose(new Vector3(x,z,-y),new Quaternion().setFromAxisAngle(axis,a),new Vector3(r,h,r))
  const obj=geo.find(m=>m.name.startsWith('山林树冠母本'+String(t).padStart(2,'0')))
  const centre=shape.get(obj.name).getCenter(new Vector3()).applyMatrix4(matrix)
  const tile=t<7 ? 640:1216
  const id=[t,Math.floor(centre.x/tile),Math.floor(centre.z/tile)].join('_')
  const list=expected.get(id)||[]
  list.push(matrix)
  expected.set(id,list)
}
await MeshoptDecoder.ready
const doc=await new NodeIO().registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({'meshopt.decoder':MeshoptDecoder}).read('public/models/east.glb')
let checked=0,error=0,all=0,draws=0
for(const node of doc.getRoot().listNodes()){
  const batch=node.getExtension('EXT_mesh_gpu_instancing')
  if(!batch||!node.getName().startsWith('林地_'))continue
  const id=node.getName().replace('林地_','')
  const mats=expected.get(id)
  assert(mats)
  const mesh=node.getMesh()
  const original=shape.get(mesh.getName())
  assert(original,mesh.getName())
  const prim=mesh.listPrimitives()[0]
  const p=prim.getAttribute('POSITION')
  const lo=p.getMinNormalized([]),hi=p.getMaxNormalized([])
  const t=batch.getAttribute('TRANSLATION'),s=batch.getAttribute('SCALE'),r=batch.getAttribute('ROTATION')
  assert.equal(t.getCount(),mats.length)
  const box=bounds(lo,hi)
  const center=original.getCenter(new Vector3())
  const small=box.getCenter(new Vector3())
  const centres=mats.map(m=>center.clone().applyMatrix4(m))
  let taken=new Set()
  draws++
  for(let i=0;i<mats.length;i++){
    const got=new Matrix4().compose(new Vector3(...t.getElement(i,[])),new Quaternion(...r.getElement(i,[])),new Vector3(...s.getElement(i,[])))
    const loc=small.clone().applyMatrix4(got)
    let nearest=-1, best=Infinity
    for(let j=0;j<centres.length;j++){
      let d=centres[j].distanceToSquared(loc)
      if(d<best){nearest=j;best=d}
    }
    assert(!taken.has(nearest),'duplicate crown')
    taken.add(nearest)
    for(const u of [new Vector3(0,0,0),new Vector3(1,1,1),new Vector3(0,1,1)]){
      const a=original.min.clone()
      a.add(original.getSize(new Vector3()).multiply(u)).applyMatrix4(mats[nearest])
      const b=box.min.clone().add(box.getSize(new Vector3()).multiply(u)).applyMatrix4(got)
      error=Math.max(error,a.distanceTo(b))
    }
    checked++
    all+=prim.getIndices().getCount()/3
  }
  expected.delete(id)
}
console.log('Woodland',checked,'canopies',draws,'batches',all,'triangles before culling, maximum error',Math.round(error*10000)/10,'mm')
assert.equal(expected.size,0)
assert.equal(checked,woodland.length)
assert(error < .005)

