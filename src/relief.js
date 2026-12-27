import { asset } from './asset.js'
import { Texture, LinearFilter, ClampToEdgeWrapping } from 'three'

// The elevation field is sampled in model metres. The obstacle map stores
// height *above* it: a kerb and a bridge stay walkable up on both hills.
export async function loadRelief(key) {
  if (key !== 'east') return null
  const image = new Image()
  image.src = asset('/models/east-grade.png')
  await image.decode()
  const size = image.naturalWidth
  const half = size / 2
  const canvas = document.createElement('canvas')
  canvas.width = size
  canvas.height = size
  const ctx = canvas.getContext('2d')
  ctx.drawImage(image, 0, 0)
  const values = new Uint8Array(size * size)
  const rgba = ctx.getImageData(0, 0, size, size).data
  for (let i = 0; i < values.length; ++i) values[i] = rgba[i * 4]
  canvas.width = canvas.height = 1
  const texture = new Texture(image)
  texture.minFilter = texture.magFilter = LinearFilter
  texture.wrapS = texture.wrapT = ClampToEdgeWrapping
  texture.generateMipmaps = false
  texture.needsUpdate = true
  return {
    texture,
    height(x, y) {
      const i = Math.floor(x), j = Math.floor(-y)
      if (i < -half || j < -half || i >= half-1 || j >= half-1) return 0
      const u = x - i, v = -y - j
      const a = (j + half) * size + i + half
      const lower = values[a] + u * (values[a + 1] - values[a])
      const upper = values[a + size] + u * (values[a + size + 1] - values[a + size])
      return (lower + v*(upper - lower)) * .05
    }
  }
}
