// Sample the same distance-parameterised route as the live WebGL camera.
// Retain the planar camera coordinates down to a millimetre for handover.
import sharp from 'sharp'
import { chapters } from '../src/film.js'
import { writeFileSync } from 'node:fs'
import { approaches, makeRoute } from '../src/routes.js'
const raster = async (id, scale, unit) => {
  const { data, info } = await sharp('public/models/east-' + id + '.png')
    .greyscale()
    .raw()
    .toBuffer({ resolveWithObject: true })
  const n = info.width
  return (x, y) => {
    const u = n / 2 + x * scale,
      v = n / 2 - y * scale,
      i = Math.floor(u),
      j = Math.floor(v),
      a = u - i,
      b = v - j
    const offset = i + j * n
    const mix = (v, w) => v + (w - v) * a
    const low = mix(data[offset], data[offset + 1]),
      high = mix(data[offset + n], data[offset + n + 1])
    return unit * (low + (high - low) * b)
  }
}
const surface = await raster('walk', 2, 0.01),
  grade = await raster('grade', 1, 0.05)
const fps = Number(process.env.FPS) || 24
const paths = {}
for (const name of Object.keys(approaches)) {
  const route = makeRoute(name),
    count = Math.round(route.duration * fps)
  const frames = []
  for (let i = 0; i < count; i++) {
    const t = i / (count - 1),
      [x, y, yaw, pitch] = route.sample(t)
    let ground = 0,
      weights = 0
    for (let j = -8; j <= 8; j++) {
      const [a, b] = route.sample(t + (j * 0.11) / route.distance)
      const weight = Math.exp(-0.048 * j * j)
      if (surface(a, b) > 1.82)
        throw Error('Blocked access at ' + name + ' ' + [a, b])
      ground += weight * (surface(a, b) + grade(a, b))
      weights += weight
    }
    frames.push(
      [x, y, ground / weights + 1.66, yaw, pitch].map(
        (n) => Math.round(n * 1e6) / 1e6,
      ),
    )
  }
  const stops = chapters
    .filter((c) => c.slug === name)
    .map((c) => ({
      ...c,
      index: c.t > 0.995 ? count - 1 : Math.round((count - 1) * c.t),
    }))
  paths[name] = {
    fps,
    frames,
    distance: route.distance,
    name: approaches[name].label,
    chapters: stops,
  }
  console.log(paths[name].name, frames.length, frames[0], frames.at(-1))
}
writeFileSync('build/paths.json', JSON.stringify(paths))
