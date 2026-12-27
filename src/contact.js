import {
  DataTexture,
  RedFormat,
  LinearFilter,
  LinearMipmapLinearFilter,
  UnsignedByteType,
} from 'three'
import { asset } from './asset.js'

// Extract the single channel in strips, avoiding a second frame-sized RGBA
// buffer. Map orientation matches readback from a canvas (north at the top).
export async function roadLight(id, limit) {
  if (id !== 'east' || navigator.connection?.saveData || limit < 1536)
    return null
  return mask('/models/east-contact.png', 3072, limit)
}

export async function roadLamps(limit) {
  if (navigator.connection?.saveData || limit < 1536) return null
  return mask('/models/east-lamps.png', 1536, limit)
}

async function mask(url, resolution, limit) {
  const source = new Image()
  source.src = asset(url)
  await source.decode()
  if (source.naturalWidth !== resolution || source.naturalHeight !== resolution)
    throw Error('局部遮蔽贴图尺寸错误')
  const step =
    limit < resolution ||
    ((navigator.deviceMemory || 4) <= 4 && resolution > 1536)
      ? 2
      : 1
  const side = resolution / step
  const values = new Uint8Array(side * side)
  const strip = document.createElement('canvas')
  strip.width = side
  strip.height = 64
  const ctx = strip.getContext('2d', { willReadFrequently: true, alpha: false })
  for (let y = 0; y < side; y += 64) {
    ctx.drawImage(source, 0, y * step, resolution, 64 * step, 0, 0, side, 64)
    const rgba = ctx.getImageData(0, 0, side, 64).data
    for (let i = 0, j = y * side; i < rgba.length; i += 4) values[j++] = rgba[i]
  }
  strip.width = strip.height = 1
  const map = new DataTexture(values, side, side, RedFormat, UnsignedByteType)
  map.minFilter = LinearMipmapLinearFilter
  map.magFilter = LinearFilter
  map.generateMipmaps = true
  map.needsUpdate = true
  return map
}
