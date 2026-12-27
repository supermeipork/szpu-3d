// Pack linked Blender crown objects into spatial groups. This preserves the
// real offsets from quantization and lets WebGL cull hillside tiles. The
// roadside trees and bikes retain their individual IDs for finer culling.
import { EXTMeshGPUInstancing } from '@gltf-transform/extensions'
import assert from 'node:assert/strict'

export function woodlandBatches(doc) {
  const root=doc.getRoot()
  const clusters=new Map()
  const scene=root.listScenes()[0], buffer=root.listBuffers()[0]
  const types=new Set()
  let total=0
  for(const node of root.listNodes()) {
    if(!/^山林\d+·\d+$/.test(node.getName())) continue
    const [x,,z]=node.getWorldTranslation()
    const type=Number(node.getName().split('·')[1])
    const mesh=node.getMesh()
    types.add(type)
    assert(mesh.getName().startsWith('山林树冠母本'))
    const tile=type<7 ? 640:1216
    const group=[type,Math.floor(x/tile),Math.floor(z/tile)].join('_')
    const nodes=clusters.get(group)||[]
    if (nodes.length) assert(nodes[0].getMesh()===mesh)
    nodes.push(node)
    total++
    clusters.set(group,nodes)
  }
  assert(total>3500 && types.size===11,'Expected the linked woodland meshes')
  const ext=doc.createExtension(EXTMeshGPUInstancing).setRequired(true)
  function pack(name,nodes,extra) {
    const instanced=ext.createInstancedMesh()
    for(const [attr,n,read] of [
      ['TRANSLATION',3,t=>t.getWorldTranslation()],
      ['ROTATION',4,t=>t.getWorldRotation()],
      ['SCALE',3,t=>t.getWorldScale()],
    ]){
      const values=new Float32Array(nodes.length*n)
      for(let i=0;i<nodes.length;i++){
        const v=read(nodes[i])
        assert(v.every(Number.isFinite))
        values.set(v,i*n)
      }
      const data=doc.createAccessor().setType('VEC'+n).setBuffer(buffer).setArray(values)
      instanced.setAttribute(attr,data)
    }
    const cluster=doc.createNode(name)
      .setMesh(nodes[0].getMesh())
      .setExtension('EXT_mesh_gpu_instancing',instanced)
    if(extra)cluster.setExtras(extra)
    scene.addChild(cluster)
    for(const n of nodes)n.dispose()
  }
  for(const [id,nodes] of clusters) pack('林地_'+id,nodes)
  console.log('Forest canopies',total,'packed in',clusters.size,'instance groups')

  const streets=new Map()
  const plants=new Map()
  for(const node of root.listNodes()){
    const plant=/^植株(\d+)·(\d+)·(bark|lime|spray)$/.exec(node.getName())
    const mesh=node.getMesh()
    if(!mesh)continue
    const cycle=mesh.listPrimitives()[0].getMaterial()?.getName()==='cycle'
    if(!plant&&!cycle)continue
    const key=plant?'植株组·'+plant[2]+'·'+plant[3]:'单车组·'+mesh.getName()
    const items=streets.get(key)||[]
    if(items.length)assert.equal(items[0].node.getMesh(),mesh)
    items.push({node,id:plant?Number(plant[1]):node.getName()})
    streets.set(key,items)
  }
  let cycles=0
  for(const [key,items] of streets){
    const trees=key.startsWith('植株组')
    if(trees)items.sort((a,b)=>a.id-b.id)
    const ids=items.map(t=>t.id)
    if(trees){
      const variant=key.split('·')[1]
      if(plants.has(variant))assert.deepEqual(ids,plants.get(variant))
      else plants.set(variant,ids)
    }else cycles+=ids.length
    pack(key,items.map(t=>t.node),trees?{plants:ids}:{bicycles:ids})
  }
  assert.equal(plants.size,6)
  assert.equal(cycles,236)
  console.log('Avenue trees',Array.from(plants.values()).flat().length,'and bicycles',cycles,'in',streets.size,'instance groups')
}

