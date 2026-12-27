// Independent test. Project world directions to equirectangular texels and
// compare each centre camera to the matching Cycles perspective frame.
import sharp from 'sharp'
import { readFileSync, existsSync } from 'node:fs'
import assert from 'node:assert/strict'
const cameras = JSON.parse(readFileSync('src/angles.json'))
const W = 480,
  H = 360
sharp.concurrency(1)
const toRGB = (path, width, height) =>
  sharp(path).resize(width, height).raw().toBuffer()
const partial = process.argv.includes('--ready')
let count = 0
for (const [key, { index, yaw, pitch }] of Object.entries(cameras)) {
  const slug = key.slice(0, -1)
  const frame =
    'build/runs/' + slug + '-' + String(index).padStart(4, '0') + '.png'
  const full = 'public/around/' + key + '.webp'
  if (partial && (!existsSync(full) || !existsSync(frame))) continue
  const sw = 3072,
    sh = 1536
  const ref = await toRGB(frame, W, H),
    scene = await toRGB(full, sw, sh)
  function measure(centre = 0, sign = 1, vert = -1) {
    let total = 0,
      incorrect = 0
    const c = Math.cos(pitch),
      s = Math.sin(pitch),
      a = Math.cos(yaw),
      b = Math.sin(yaw)
    for (let j = 0; j < H; j++) {
      const sy = ((H / 2 - j - 0.5) * 36) / (18.9 * W)
      for (let i = 0; i < W; i++) {
        const sx = ((i + 0.5 - W / 2) * 36) / (18.9 * W)
        const x = a * sx - b * c + b * sy * s,
          y = b * sx + a * c - a * s * sy,
          z = s + c * sy
        const u =
          (0.5 + centre + (sign * Math.atan2(x, y)) / (2 * Math.PI) + 1) % 1
        const v = 0.5 + (vert * Math.atan2(z, Math.hypot(x, y))) / Math.PI
        const p = (Math.floor(v * sh) * sw + Math.floor(u * sw)) * 3
        const q = (j * W + i) * 3
        let err = 0
        for (let k = 0; k < 3; k++)
          err += Math.abs(scene[p + k] - ref[q + k]) / 3
        total += err
        if (err > 26) incorrect++
      }
    }
    return [total / (W * H), incorrect / (W * H)]
  }
  const [mae, fraction] = measure()
  console.log(
    key,
    'RGB error',
    mae.toFixed(3),
    'over 26',
    (fraction * 100).toFixed(2) + '%',
  )
  if (mae > 10 && process.argv.includes('--diagnostic')) {
    for (const d of [0, 0.25, 0.5, 0.75])
      for (const s of [-1, 1])
        for (const v of [-1, 1]) console.log(d, s, v, measure(d, s, v))
  }
  assert(
    mae < 10 && fraction < 0.11,
    key + ' orientation or rendering mismatch',
  )
  count++
}
if (!partial) assert.equal(count, 8)
