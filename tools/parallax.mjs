// Preserve the calibrated 3D surface, camera and original JPEG verbatim.
// Fit one additional depth per vertex to keep small camera translations from
// turning silhouettes inside out. Designed for the projection in photograph.js.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { strict as assert } from 'node:assert'
import { baselineFor, verticalTravel } from '../src/parallax.js'

const catalog = JSON.parse(readFileSync('src/catalog.json'))
const dest = process.argv.includes('--publish')
  ? 'public/survey'
  : 'build/bounded'
mkdirSync(dest, { recursive: true })
const selection = process.argv.slice(2).filter((k) => !k.startsWith('--'))
const threshold = 0.235
let sum = 0,
  folds = 0
const reports = []
function solve(camera, xyz, tri) {
  const n = xyz.length / 3,
    f = camera.lens / 36
  const x = new Float64Array(n),
    y = x.slice(),
    initial = x.slice()
  for (let j = 0; j < n; j++) {
    const d = -xyz[j * 3 + 2]
    initial[j] = camera.near / d
    x[j] = (xyz[j * 3] * f) / d
    y[j] = (-xyz[j * 3 + 1] * f * camera.width) / (d * camera.height)
  }
  const q = initial.slice()
  const floor = camera.near / camera.far
  const rows = (2 * tri.length) / 3
  const A = new Float64Array(rows),
    B = A.slice(),
    C = A.slice(),
    step = A.slice()
  const travel = baselineFor(camera.slug)
  // For each triangle the signed area ratio is 1 minus the dot product of
  // sensor motion and the gradient of normalized inverse depth. Constrain
  // the two diagonals; their opposites have exactly the opposite sign.
  for (let t = 0, r = 0; t < tri.length; t += 3) {
    const i = tri[t],
      j = tri[t + 1],
      k = tri[t + 2]
    const ax = x[j] - x[i],
      ay = y[j] - y[i],
      bx = x[k] - x[i],
      by = y[k] - y[i]
    const det = ax * by - ay * bx
    assert(Math.abs(det) > 1e-12)
    for (const v of [-verticalTravel, verticalTravel]) {
      const b = (travel * (by - bx * v)) / det,
        c = (travel * (ax * v - ay)) / det
      A[r] = -b - c
      B[r] = b
      C[r] = c
      step[r] = 1 / (A[r] * A[r] + b * b + c * c)
      r++
    }
  }
  function measure(data) {
    let worst = 0,
      reverse = 0
    for (let t = 0, r = 0; t < tri.length; t += 3) {
      const i = tri[t],
        j = tri[t + 1],
        k = tri[t + 2]
      const delta = (s) =>
        Math.abs(A[s] * data[i] + B[s] * data[j] + C[s] * data[k])
      const shear = Math.max(delta(r), delta(r + 1))
      if (shear >= 1) reverse++
      worst = Math.max(worst, shear)
      r += 2
    }
    return [worst, reverse]
  }
  const [raw, risks] = measure(initial)
  folds += risks
  sum += tri.length / 3
  // Cyclic orthogonal projections onto the feasible slabs; alternate the
  // traversal order to avoid bias along the mesh's scan order.
  let loops = 0
  for (; loops < 2800; loops++) {
    let peak = 0
    const dir = loops % 2 === 0 ? 1 : -1
    for (
      let row = dir === 1 ? 0 : rows - 1;
      row >= 0 && row < rows;
      row += dir
    ) {
      const t = 3 * (row >> 1),
        i = tri[t],
        j = tri[t + 1],
        k = tri[t + 2]
      const u = A[row] * q[i] + B[row] * q[j] + C[row] * q[k]
      if (Math.abs(u) <= threshold) continue
      const offset = (u - (u < 0 ? -threshold : threshold)) * step[row]
      q[i] -= offset * A[row]
      q[j] -= offset * B[row]
      q[k] -= offset * C[row]
      peak = Math.max(peak, Math.abs(u))
    }
    for (let i = 0; i < n; i++) q[i] = Math.max(floor, Math.min(1, q[i]))
    if (peak < 0.241) break
  }
  const depth = new Float32Array(n)
  let error = 0,
    mae = 0
  for (let i = 0; i < n; i++) {
    depth[i] = camera.near / q[i]
    q[i] = camera.near / depth[i]
    error += (q[i] - initial[i]) ** 2
    mae += Math.abs(q[i] - initial[i]) / n
  }
  const [worst, after] = measure(q)
  const report = {
    key: camera.slug,
    faces: tri.length / 3,
    loops,
    before: risks,
    after,
    raw: +raw.toFixed(4),
    bounded: +worst.toFixed(5),
    rms: +Math.sqrt(error / n).toFixed(6),
    mae: +mae.toFixed(6),
  }
  console.log(
    report.key,
    loops,
    risks,
    '->',
    after,
    'max delta',
    report.raw,
    '->',
    report.bounded,
    'mae',
    report.mae,
  )
  reports.push(report)
  assert(worst < 0.27 && after === 0, 'Unable to fit ' + camera.slug)
  return depth
}
for (const item of catalog) {
  if (selection.length && !selection.includes(item.slug)) continue
  const name = item.slug + '.glb'
  const src = readFileSync('public/survey/' + name),
    n = src.readUInt32LE(12)
  const gltf = JSON.parse(src.subarray(20, 20 + n))
  let data = src.subarray(28 + n)
  const prim = gltf.meshes[0].primitives[0],
    attr = prim.attributes
  function bytes(i) {
    const v = gltf.bufferViews[i]
    return data.subarray(v.byteOffset, v.byteOffset + v.byteLength)
  }
  function array(index, T) {
    const d = bytes(gltf.accessors[index].bufferView)
    return new T(d.buffer, d.byteOffset, d.byteLength / T.BYTES_PER_ELEMENT)
  }
  const values = solve(
    item,
    array(attr.POSITION, Float32Array),
    array(prim.indices, Uint16Array),
  )
  if (attr._VIEW_DEPTH !== undefined) {
    assert.equal(attr._VIEW_DEPTH, gltf.accessors.length - 1)
    assert.equal(gltf.accessors.pop().bufferView, gltf.bufferViews.length - 1)
    data = data.subarray(0, gltf.bufferViews.pop().byteOffset)
  }
  const view = gltf.bufferViews.length
  assert.equal(data.length % 4, 0)
  gltf.bufferViews.push({
    buffer: 0,
    byteOffset: data.length,
    byteLength: values.byteLength,
    target: 34962,
  })
  attr._VIEW_DEPTH = gltf.accessors.length
  gltf.accessors.push({
    bufferView: view,
    componentType: 5126,
    count: values.length,
    type: 'SCALAR',
  })
  const extra = Buffer.from(values.buffer)
  gltf.buffers[0].byteLength = data.length + extra.byteLength
  const desc = Buffer.from(JSON.stringify(gltf))
  const body = Buffer.concat([
    desc,
    Buffer.alloc((4 - (desc.length % 4)) % 4, 32),
  ])
  const header = Buffer.alloc(20)
  header.write('glTF')
  header.writeUInt32LE(2, 4)
  header.writeUInt32LE(28 + body.length + data.length + extra.byteLength, 8)
  header.writeUInt32LE(body.length, 12)
  header.write('JSON', 16)
  const chunk = Buffer.alloc(8)
  chunk.writeUInt32LE(gltf.buffers[0].byteLength)
  chunk.write('BIN', 4)
  writeFileSync(
    dest + '/' + name,
    Buffer.concat([header, body, chunk, data, extra]),
  )
}
assert(reports.length > 0)
if (!selection.length) {
  writeFileSync(
    'build/survey-dilation.json',
    JSON.stringify(reports, null, 2) + '\n',
  )
  console.log(
    'BOUND PASS',
    reports.length,
    'views',
    sum,
    'faces',
    folds,
    'susceptible to folding before fit',
  )
}
