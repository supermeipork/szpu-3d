// Same camera as the equirectangular panorama, with the original walk lens.
// These are independent 96-sample renders, never a crop of the sphere.
import { readFileSync, mkdirSync } from 'node:fs'
import assert from 'node:assert/strict'
import sharp from 'sharp'

const cameras = JSON.parse(readFileSync('src/angles.json'))
const labels = {
  willow0: '柳园上坡',
  willow1: '柳园单车',
  willow2: '柳园岗亭',
  willow3: '崇理书院入口',
  jun0: '均园上坡',
  jun1: '均园单车',
  jun2: '均园岗亭',
  jun3: '均园宿舍',
}
assert.deepEqual(Object.keys(labels), Object.keys(cameras))
const source = process.argv[2] || 'delivery'
mkdirSync('public/around', { recursive: true })
sharp.concurrency(1)
sharp.cache(false)
for (const [key, label] of Object.entries(labels)) {
  const frame = source + '/西丽湖-' + label + '.png'
  const { width, height } = await sharp(frame).metadata()
  assert.equal(width, 2560, frame)
  assert.equal(height, 1920, frame)
  const path = 'public/around/' + key + '-detail.webp'
  const { size } = await sharp(frame)
    .webp({ quality: 95, effort: 5, smartSubsample: true })
    .toFile(path)
  console.log(key, label, width + '×' + height, size)
}
