// Inspect the packed GLB directly. Each pane must keep the same light
// state on all vertices, even when the vertex order has been optimized.
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { MeshoptDecoder } from 'meshoptimizer'
import * as T from 'three'
import { assignWindows } from '../src/windows.js'
import { roomField } from '../src/evening.js'

const folder = process.argv[2] || 'public'
const buf = readFileSync(folder + '/models/east.glb')
const size = buf.readUInt32LE(12),
  start = 28 + size
const data = JSON.parse(buf.subarray(20, 20 + size))
await MeshoptDecoder.ready
const cache = new Map()
function attribute(i) {
  const info = data.accessors[i]
  const v = data.bufferViews[info.bufferView]
  let out = cache.get(v)
  if (!out) {
    const ext = v.extensions?.EXT_meshopt_compression
    if (!ext)
      out = buf.subarray(
        start + (v.byteOffset || 0),
        start + (v.byteOffset || 0) + v.byteLength,
      )
    else {
      out = new Uint8Array(v.byteLength)
      MeshoptDecoder.decodeGltfBuffer(
        out,
        ext.count,
        ext.byteStride,
        buf.subarray(
          start + ext.byteOffset,
          start + ext.byteOffset + ext.byteLength,
        ),
        ext.mode,
        ext.filter,
      )
    }
    cache.set(v, out)
  }
  const ArrayType = {
    5122: Int16Array,
    5123: Uint16Array,
    5125: Uint32Array,
    5126: Float32Array,
  }[info.componentType]
  const components = info.type === 'SCALAR' ? 1 : 3
  const stride = v.byteStride
    ? v.byteStride / ArrayType.BYTES_PER_ELEMENT
    : components
  const a = new ArrayType(
    out.buffer,
    out.byteOffset + (info.byteOffset || 0),
    stride * info.count,
  )
  if (stride === components)
    return new T.BufferAttribute(a, components, info.normalized)
  return new T.InterleavedBufferAttribute(
    new T.InterleavedBuffer(a, stride),
    components,
    0,
    info.normalized,
  )
}
const rooms = []
const summary = {
  total: 0,
  rails: 0,
  active: 0,
  twin: 0,
  others: 0,
  litFaces: 0,
}
for (const node of data.nodes) {
  const prim = data.meshes[node.mesh]?.primitives[0]
  if (!prim || data.materials[prim.material].name !== 'glass') continue
  const mesh = new T.Mesh()
  mesh.name = node.name.replaceAll(' ', '_')
  if (node.translation) mesh.position.fromArray(node.translation)
  if (node.rotation) mesh.quaternion.fromArray(node.rotation)
  if (node.scale) mesh.scale.fromArray(node.scale)
  const g = mesh.geometry
  g.setAttribute('position', attribute(prim.attributes.POSITION))
  g.setIndex(attribute(prim.indices))
  const stats = assignWindows(mesh, rooms)
  const included = /柳园|均园/.test(node.name) && !node.name.includes('餐厅')
  assert.equal(Boolean(stats), included)
  if (!stats) continue
  const attr = g.attributes.windowState
  assert.equal(attr.count, g.attributes.position.count)
  for (let j = 0; j < g.index.count; j += 3) {
    const a = g.index.getX(j),
      b = g.index.getX(j + 1),
      c = g.index.getX(j + 2)
    for (const key of ['getZ', 'getW']) {
      assert(attr[key](a) === attr[key](b) && attr[key](b) === attr[key](c))
    }
    if (attr.getZ(a) > 0) summary.litFaces++
  }
  for (const k of ['active', 'total', 'rails']) summary[k] += stats[k]
  summary[node.name.startsWith('14') ? 'twin' : 'others'] += stats.active
  assert.deepEqual(stats, assignWindows(mesh))
  assert.deepEqual(attr.array, g.attributes.windowState.array)
  console.log(node.name, stats.total, stats.active, 'excluded', stats.rails)
}
console.log('Residence windows', summary)
assert(
  summary.total > 1400 &&
    summary.active < summary.total &&
    summary.twin > 530 &&
    summary.others > 300,
)
assert(summary.litFaces >= summary.active * 2)
assert.equal(rooms.length, summary.active)
const field = roomField(rooms).image
const { width, height, depth, data: illumination } = field
assert.equal(illumination.length, width * height * depth)
const energy = [[], []]
for (const [x, y, z, power] of rooms) {
  const willow = x > -104 && y > 240
  const i = Math.floor((x + (willow ? 104 : 224)) * (willow ? 0.8 : 2 / 3))
  const j = Math.floor((y - (willow ? 240 : 90)) * (willow ? 0.8 : 2 / 3))
  const k = Math.floor(z) + (willow ? 0 : 108)
  const id = (k * height + j) * width + i
  assert(
    i > 0 && j > 0 && i < width - 1 && j < height - 1 && k > 0 && k < depth - 1,
  )
  assert(illumination[id] > Math.min(power, 255) * 0.48, [
    x,
    y,
    z,
    i,
    j,
    k,
    power,
    illumination[id],
  ])
  energy[+willow].push(illumination[id])
}
assert(
  !illumination
    .subarray(width * height * 104, width * height * 108)
    .some((v) => v > 0),
)
assert(energy[0].length > 500 && energy[1].length > 500)
assert.deepEqual(illumination, roomField(rooms).image.data)
console.log(
  'Indirect light, fixture samples',
  energy.map((e) => e.length),
)
console.log('WINDOWS PASS')
