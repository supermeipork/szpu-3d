// Large road meshes span more than 2 km. With a single signed 16-bit volume,
// vertical increments exceed 31 mm, enough to bury 5 mm of lane paint.
// Keep positions for these surfaces in float32, in the same order as the
// other attributes. The remainder of the GLB retains the standard high preset.
import { NodeIO, PropertyType } from '@gltf-transform/core'
import {
  ALL_EXTENSIONS,
  EXTMeshoptCompression,
} from '@gltf-transform/extensions'
import { reorder, quantize, dedup } from '@gltf-transform/functions'
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer'
import { woodlandBatches } from './instanced_woods.mjs'
import { stat } from 'node:fs/promises'
import assert from 'node:assert/strict'

await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready])
const io = new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({
    'meshopt.encoder': MeshoptEncoder,
    'meshopt.decoder': MeshoptDecoder,
  })
const doc = await io.read('build/east-textures.glb')
await doc.transform(
  dedup({ propertyTypes: [PropertyType.TEXTURE] }),
  reorder({ encoder: MeshoptEncoder, target: 'size' }),
)
const exact = []
for (const node of doc.getRoot().listNodes()) {
  if (
    !/^(道路 · 人行步道|地形基底|生活区 · 路缘与标线|生活区 · 坡道铺装|生活区 · 随坡边沟|生活区 · 随坡树下草本) · /.test(
      node.getName(),
    )
  )
    continue
  const [prim] = node.getMesh().listPrimitives()
  const pos = prim.getAttribute('POSITION')
  assert(pos.getArray() instanceof Float32Array)
  exact.push({
    prim,
    node,
    xyz: pos.getArray().slice(),
    t: node.getTranslation().slice(),
    rot: node.getRotation().slice(),
    s: node.getScale().slice(),
  })
}
assert(exact.length >= 9)
await doc.transform(
  quantize({
    pattern: /^(POSITION|TEXCOORD|JOINTS|WEIGHTS|COLOR)(_\d+)?$/,
    quantizeNormal: 8,
    quantizePosition: 16,
    quantizeColor: 8,
  }),
)
for (const { prim, node, xyz, t, s, rot } of exact) {
  const quant = prim.getAttribute('POSITION')
  assert.equal(quant.getCount() * 3, xyz.length)
  const q = quant.getArray(),
    mov = node.getTranslation(),
    scale = node.getScale()
  let e = 0
  for (let j = 0; j < xyz.length; j++) {
    const a = j % 3
    const diff = xyz[j] * s[a] + t[a] - (q[j] / 32767) * scale[a] - mov[a]
    e = Math.max(e, Math.abs(diff))
  }
  assert(e < 0.032, node.getName() + ' position mismatch ' + e)
  quant.setNormalized(false).setArray(xyz)
  node.setTranslation(t).setRotation(rot).setScale(s)
  console.log(
    node.getName(),
    xyz.length / 3,
    'vertices. Recovered up to',
    (e * 1000).toFixed(2),
    'mm',
  )
}
woodlandBatches(doc)
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({
  method: EXTMeshoptCompression.EncoderMethod.FILTER,
})
const path = 'build/east-precise.glb'
await io.write(path, doc)
const size = (await stat(path)).size
assert(size < 25 * 1024 * 1024)
console.log(path, size, 'bytes')
