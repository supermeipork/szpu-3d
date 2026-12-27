// Assemble the native camera render in its original raster coordinates.
// Test the shared guard bands before committing an image for use in the site.
import sharp from 'sharp'
import { readFileSync, existsSync, renameSync } from 'node:fs'
import assert from 'node:assert/strict'
sharp.concurrency(1)
const root = 'build/panorama/'
const dir = root + 'regions/'
const paths = JSON.parse(readFileSync('build/paths.json'))
const regions = JSON.parse(readFileSync(dir + 'tiles.json'))
const pending = process.argv.includes('--ready')
const set = process.argv.slice(2).filter((x) => x !== '--ready')
const dim = 6144
for (const [key, path] of Object.entries(paths)) {
  if (set.length && !set.includes(key)) continue
  for (const { index } of path.chapters) {
    const tag = key + '-' + String(index).padStart(4, '0')
    const output = root + tag + '.png'
    if (existsSync(output)) continue
    const tiles = regions.map((r, i) => ({
      ...r,
      file: dir + tag + '-' + i + '.png',
    }))
    if (pending && tiles.some((t) => !existsSync(t.file))) continue
    let coverage = 0
    const layers = []
    for (const { x, y, ox, oy, w, h, step, file } of tiles) {
      const image = sharp(file)
      const info = await image.metadata()
      assert.equal(info.width, w)
      assert.equal(info.height, h)
      for (const [dx, dy] of [
        [0, -step],
        [-step, 0],
      ]) {
        const prev = tiles.find((p) => p.x === x + dx && p.y === y + dy)
        if (!prev) continue
        const read = (path, xx, yy) =>
          sharp(path)
            .extract({
              left: x - xx - (dx ? 10 : 0),
              top: y - yy - (dy ? 10 : 0),
              width: dx ? 20 : step,
              height: dy ? 20 : step,
            })
            .greyscale()
            .raw()
            .toBuffer()
        const a = await read(file, ox, oy),
          b = await read(prev.file, prev.ox, prev.oy)
        let err = 0
        for (let n = 0; n < a.length; n++) err += Math.abs(a[n] - b[n])
        err /= a.length
        assert(
          err < 7,
          tag + ' guard band mismatch at ' + x + ',' + y + ': ' + err,
        )
      }
      coverage += step * step
      const pixels = await image
        .extract({ left: x - ox, top: y - oy, width: step, height: step })
        .raw()
        .toBuffer()
      layers.push({
        input: pixels,
        raw: { width: step, height: step, channels: 3 },
        left: x,
        top: y,
      })
    }
    assert.equal(coverage, (dim * dim) / 2)
    const temp = root + '.' + tag + '-assembled.png'
    await sharp({
      create: {
        width: dim,
        height: dim / 2,
        channels: 3,
        background: '#000000',
      },
    })
      .composite(layers)
      .removeAlpha()
      .png({ compressionLevel: 2 })
      .toFile(temp)
    renameSync(temp, output)
    console.log('PANORAMA', tag)
  }
}
