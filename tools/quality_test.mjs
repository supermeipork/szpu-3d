import { AmbientPass } from '../src/ambient.js'
import assert from 'node:assert/strict'
import { MotionQuality } from '../src/quality.js'
let now = 0
const q = new MotionQuality()
function run(count, ms, fromRest = false) {
  let switches = 0
  for (let i = 0; i < count; i++) {
    const old = q.scale
    now += Array.isArray(ms) ? ms[i % ms.length] : ms
    const next = q.sample(now, i !== 0 || !fromRest)
    if (next !== old) switches++
    assert(next >= 0.56 && next <= 1.24)
  }
  return switches
}
assert.equal(q.scale, 1)
assert.equal(run(55, [72, 18, 24, 22, 36], true), 0)
assert.equal(run(45, [5000, 25, 31, 33]), 0)
assert.equal(run(52, 76), 3)
assert.equal(q.scale, 0.56)
assert.equal(run(20, 24, true), 0)
assert.equal(run(360, 16.67), 5)
assert.equal(q.scale, 1.24)
assert.equal(run(120, 23), 0)
assert.equal(run(120, 33.34), 0)
assert.equal(run(36, 96), 5)
assert.equal(q.scale, 0.56)
assert.equal(run(174, 23), 3)
assert.equal(q.scale, 1)
assert.equal(run(80, [60, 58, 20, 21, 19, 23, 21]), 0)
console.log(
  'MOTION PASS Slow periods scale down, fast periods recover, sporadic long frames do not reduce quality.',
)

let size = [624, 1350]
const filter = new AmbientPass({
  extensions: { has: () => true },
  capabilities: { maxSamples: 4 },
  getDrawingBufferSize: (v) => v.set(...size),
})
for (const [width, height, mobile] of [
  [624, 1350, true],
  [2620, 1590, false],
  [1480, 850, false],
]) {
  size = [width, height]
  filter.resize(mobile, true)
  const base = filter.base
  const live = filter.ambient
  assert.equal(base.samples, 0)
  assert.equal(live.width, Math.ceil(width * 0.48))
  filter.resize(mobile, true)
  assert.equal(filter.base, base)
  assert.equal(filter.ambient, live)
  filter.resize(mobile, false)
  assert.equal(filter.base === base, mobile || width * height > 2400000)
  assert.equal(filter.ambient.width, Math.ceil(width * (mobile ? 0.67 : 0.84)))
  assert.notEqual(filter.ambient, live)
  assert.equal(filter.ambient.texture, filter.uniforms.ambient.value)
  assert.equal(filter.base.texture, filter.uniforms.lit.value)
  assert.equal(filter.base.depthTexture, filter.uniforms.sceneDepth.value)
}
console.log(
  'AMBIENT PASS Restore the static pass independently on mobile, large and multisampled targets.',
)
