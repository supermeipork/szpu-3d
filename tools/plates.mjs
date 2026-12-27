// Produce browser encodings of pure Cycles renders next to the unmodified
// JPEG records in the self-contained photo GLBs. No compositing or rewarping.
import sharp from 'sharp'
import { readFileSync, mkdirSync, existsSync } from 'node:fs'
import assert from 'node:assert/strict'
const plates = JSON.parse(readFileSync('src/plates.json'))
const catalog = JSON.parse(readFileSync('src/catalog.json'))
mkdirSync('public/pairs', { recursive: true })
sharp.concurrency(1)
for (const [key, { caption }] of Object.entries(plates)) {
  const { width, height } = catalog.find((s) => s.slug === key)
  const source = 'delivery/西丽湖-' + caption + '.png'
  if (process.argv.includes('--partial') && !existsSync(source)) continue
  const img = sharp(source)
  const info = await img.metadata()
  assert.deepEqual([info.width, info.height], [width, height])
  const output = 'public/pairs/' + key + '.webp'
  const result = await img
    .webp({ quality: 94, effort: 5, smartSubsample: true })
    .toFile(output)
  assert(result.size > 50000)
  console.log('Model', key, width, height, result.size)
}
