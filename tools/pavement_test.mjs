// Run the real navigation code against both obstacle and grade rasters.
// These tests concern consistency with the Blender model, not field accuracy.
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import sharp from 'sharp'
import { Vector3, Euler } from 'three'
import { Walk } from '../src/ground.js'
import { makeRoute } from '../src/routes.js'
import { footLayer } from '../src/pavement.js'

globalThis.matchMedia = () => ({ matches: false })
globalThis.document = { querySelector: () => ({}) }
const { Follow } = await import('../src/follow.js')
const paths = JSON.parse(readFileSync('build/paths.json'))
const root = process.argv[2] || 'public'
const [ground, relief] = await Promise.all(
  ['walk', 'grade'].map((k) =>
    sharp(root + '/models/east-' + k + '.png')
      .greyscale()
      .raw()
      .toBuffer({ resolveWithObject: true }),
  ),
)
function grade(x, y) {
  let n = relief.info.width,
    u = n / 2 + x,
    v = n / 2 - y,
    i = Math.floor(u),
    j = Math.floor(v)
  u -= i
  v -= j
  let a = j * n + i,
    d = relief.data
  return (
    0.05 *
    ((1 - u) * (1 - v) * d[a] +
      u * (1 - v) * d[a + 1] +
      (1 - u) * v * d[a + n] +
      u * v * d[a + 1 + n])
  )
}
const camera = { position: new Vector3(), rotation: new Euler() }
const w = Object.create(Walk.prototype)
Object.assign(w, {
  n: ground.info.width,
  map: ground.data,
  world: { relief: { height: grade }, camera },
  keys: new Set(),
  axes: [0, 0],
})
const follow = Object.create(Follow.prototype)
Object.assign(follow, {
  walk: w,
  track: { style: { setProperty() {} }, setAttribute() {} },
})
const maxAbs = (values) => Math.max(...values.map(Math.abs))
const step = (values) => values.slice(1).map((h, i) => h - values[i])
for (const [slug, r] of Object.entries(paths)) {
  const f = makeRoute(slug)
  follow.route = f
  const errors = [],
    yValues = [],
    raw = [],
    filtered = []
  for (let i = 0; i < r.frames.length; i++) {
    const t = i / (r.frames.length - 1)
    follow.frame(t)
    const [x, y, z, yaw, pitch] = r.frames[i]
    const p = camera.position
    errors.push(
      Math.max(
        p.distanceTo(new Vector3(x, z, -y)),
        Math.abs(yaw - camera.rotation.y),
        Math.abs(pitch - camera.rotation.x),
      ),
    )
    assert(w.z === w.height(w.x, w.y) && w.z < 1.82)
    yValues.push(p.y)
    raw.push(1.66 + grade(w.x, w.y) + w.z)
    filtered.push(1.66 + grade(w.x, w.y) + footLayer(w))
  }
  const worst = maxAbs(errors)
  console.log(
    slug,
    r.frames.length,
    'positions and angles, max difference',
    worst.toFixed(8),
    'step change (mm) raw/free/rail',
    ...[raw, filtered, yValues].map((values) =>
      (1000 * maxAbs(step(step(values)))).toFixed(2),
    ),
  )
  assert(worst < 1e-6)
  assert(maxAbs(step(step(filtered))) < 0.005)
  assert(maxAbs(step(step(yValues))) < 0.0011)
}

// Drive from the centre towards the same kerbs facing either way, then
// continue pushing at a bicycle corral or a tree. Neither is a terrain sample.
for (const [x, y, dir, steps] of [
  [25, 253, 1, 155],
  [25, 259, 1, 155],
  [27, 281, -1, 145],
  [-192, 193, -1, 116],
  [-199, 203, 1, 168],
  [-206, 217, 1, 155],
]) {
  Object.assign(w, {
    x,
    y,
    z: w.height(x, y),
    yaw: 0,
    pitch: 0,
    last: 10,
    axes: [dir, 0],
  })
  w.eyeLayer = footLayer(w)
  const raw = [],
    smooth = []
  for (let i = 1; i <= steps; i++) {
    w.update(10 + (i * 1000) / 60)
    raw.push(w.z)
    smooth.push(camera.position.y - 1.66 - grade(w.x, w.y))
    assert(w.z <= 0.46 && w.z === w.height(w.x, w.y) && w.y === y)
  }
  console.log(
    'Kerb at',
    x,
    y,
    'max height step (mm) raw/free',
    (1000 * maxAbs(step(raw))).toFixed(2),
    (1000 * maxAbs(step(smooth))).toFixed(2),
    'stopped at',
    w.x.toFixed(2),
  )
  assert(maxAbs(step(raw)) >= 0.039)
  assert(maxAbs(step(smooth)) < 0.016)
  assert(
    Math.abs(w.x - x) > 2.95 && Math.abs(w.x - x) < (steps * 3.1) / 60 - 0.1,
  )
  assert(w.height(w.x + dir * 0.15, w.y) > 1.82)
  assert(maxAbs(step(smooth.slice(-4))) < 1e-7)
}
console.log('PAVEMENT PASS')
