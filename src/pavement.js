// Collision cells in the walk map are half a metre wide. Their scalar
// values measure local centimetres above the continuous campus terrain.
function weight(x) {
  const a = Math.abs(x)
  return a < 1 ? (4 + a * a * (3 * a - 6)) / 6 : (2 - a) ** 3 / 6
}

// A cubic B-spline gives the eye a smooth passage over kerbs and treads.
// Exclude walls, water and other levels. The walker's feet continue to use
// the original, unsmoothed raster for all collision and step tests.
export function footLayer(walk) {
  const { n, map, x, y, z } = walk
  const u = n / 2 + x * 2,
    v = n / 2 - y * 2
  const a = Math.floor(u),
    b = Math.floor(v)
  let sum = 0,
    mass = 0
  for (let j = b - 1; j <= b + 2; j++) {
    if (j < 0 || j >= n) continue
    const wy = weight(j - v)
    for (let i = a - 1; i <= a + 2; i++) {
      if (i < 0 || i >= n) continue
      const h = map[j * n + i] * 0.01
      if (h >= 1.82 || Math.abs(h - z) > 0.46) continue
      const w = wy * weight(i - u)
      mass += w
      sum += w * h
    }
  }
  return mass > 0 ? sum / mass : z
}

const samples = Array.from({ length: 17 }, (_, i) => [
  0.11 * (i - 8),
  Math.exp(-0.048 * (i - 8) ** 2),
])

// The shot follows a prescribed curve. Sample the elevation along that
// curve with the same physical distances and filter as the Blender camera.
export function roadLayer(walk, route, progress) {
  const { n, map } = walk
  const relief = walk.world.relief
  let sum = 0,
    mass = 0
  for (const [d, w] of samples) {
    const [x, y] = route.sample(progress + d / route.distance)
    const u = n / 2 + 2 * x,
      v = n / 2 - 2 * y
    const i = Math.floor(u),
      j = Math.floor(v),
      a = u - i,
      b = v - j
    const k = j * n + i
    const low = map[k] + (map[k + 1] - map[k]) * a
    const high = map[k + n] + (map[k + n + 1] - map[k + n]) * a
    const local = (low + (high - low) * b) * 0.01
    if (!Number.isFinite(local) || local >= 1.82) return footLayer(walk)
    sum += ((relief?.height(x, y) || 0) + local) * w
    mass += w
  }
  return sum / mass - (relief?.height(walk.x, walk.y) || 0)
}
