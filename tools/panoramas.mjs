// Build the look-around assets from the camera bookmarks and independent
// Cycles equirectangular passes. Keep the HTML route and camera index aligned.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import sharp from 'sharp'
import { chapters } from '../src/film.js'
const paths = JSON.parse(readFileSync('build/paths.json', 'utf8'))
const directory = 'public/around/'
const entries = {}
const pending = process.argv.includes('--ready')
const posesOnly = process.argv.includes('--poses')
mkdirSync(directory, { recursive: true })
sharp.concurrency(2)
for (const [i, s] of chapters.entries()) {
  const key = s.slug + (i % 4)
  const { frames, chapters: stops } = paths[s.slug]
  const { index } = stops[i % 4]
  assert.equal(stops[i % 4].short, s.short)
  assert.equal(
    index,
    s.t > 0.995 ? frames.length - 1 : Math.round(s.t * (frames.length - 1)),
  )
  const [x, y, z, yaw, pitch] = frames[index]
  entries[key] = {
    index,
    x,
    y,
    z,
    yaw,
    pitch,
    progress: index / (frames.length - 1),
  }
  if (posesOnly) continue
  const source =
    'build/panorama/' + s.slug + '-' + String(index).padStart(4, '0') + '.png'
  if (pending && !existsSync(source)) continue
  const { width, height } = await sharp(source).metadata()
  assert.equal(width, 6144)
  assert.equal(height, 3072)
  for (const [variant, size, quality] of [
    ['', width, 92],
    ['-compact', 3072, 90],
    ['-quick', 1024, 83],
  ]) {
    const dest = directory + key + variant + '.webp'
    if (pending && existsSync(dest)) continue
    let image = sharp(source)
    if (size < width) image = image.resize(size)
    const info = await image
      .webp({ quality, effort: 5, smartSubsample: true })
      .toFile(dest)
    assert.equal(info.width, size)
    assert(info.size < 25 * 1024 * 1024)
    console.log(s.name, dest, info.width, info.height, info.size)
  }
}
assert.equal(Object.keys(entries).length, 8)
const encode = JSON.stringify(entries, null, 2) + '\n'
if (
  !existsSync('src/angles.json') ||
  readFileSync('src/angles.json', 'utf8') !== encode
) {
  writeFileSync('src/angles.json', encode)
}
