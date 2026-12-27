// The Blender meshes are opaque, and each primitive has a single material.
// Keep nearby fittings, then remove only features below the display resolution.
// Reorder the indices once and reuse the same buffers for all distance bands.
import { Box3 } from 'three'

export function prepareDetails(root) {
  const ranges = []
  root.updateMatrixWorld(true)
  root.traverse((obj) => {
    if (
      !obj.isMesh ||
      !['stone', 'metal', 'glass', 'light', 'cityroof'].includes(
        obj.material.name,
      )
    )
      return
    const g = obj.geometry,
      p = g.attributes.position
    if (
      !g.index ||
      g.groups.length ||
      g.index.count < 720 ||
      !p.normalized ||
      p.array.BYTES_PER_ELEMENT !== 2
    )
      return
    const data = p.array,
      stride = p.data?.stride || 3,
      offset = p.offset || 0
    const index = g.index.array,
      order = new Uint8Array(index.length / 3)
    const unit = obj.scale.x / 32767
    const high = (0.82 / (unit * unit)) ** 2,
      mid = (0.095 / (unit * unit)) ** 2
    let big = 0,
      small = 0
    // Squared length of the cross product in the model's quantized coordinates.
    for (let i = 0; i < index.length; i += 3) {
      const a = index[i] * stride + offset,
        b = index[i + 1] * stride + offset,
        c = index[i + 2] * stride + offset
      const x = data[b] - data[a],
        y = data[b + 1] - data[a + 1],
        z = data[b + 2] - data[a + 2]
      const u = data[c] - data[a],
        v = data[c + 1] - data[a + 1],
        w = data[c + 2] - data[a + 2]
      const nx = y * w - z * v,
        ny = z * u - x * w,
        nz = x * v - y * u
      const size = nx * nx + ny * ny + nz * nz
      if (size >= high) big += 3
      else if (size >= mid) {
        order[i / 3] = 1
        small += 3
      } else order[i / 3] = 2
    }
    const starts = [0, big, big + small],
      input = index.slice()
    for (let i = 0; i < index.length; i += 3) {
      const group = order[i / 3],
        out = starts[group]
      index[out] = input[i]
      index[out + 1] = input[i + 1]
      index[out + 2] = input[i + 2]
      starts[group] += 3
    }
    g.index.needsUpdate = true
    if (!g.boundingBox) g.computeBoundingBox()
    ranges.push({
      g,
      box: new Box3().copy(g.boundingBox).applyMatrix4(obj.matrixWorld),
      big,
      medium: big + small,
      total: index.length,
    })
  })
  return (eye, travel) => {
    const fine=travel?31:142, coarse=travel?142:490
    for (const { g, box, big, medium, total } of ranges) {
      const d = box.distanceToPoint(eye)
      g.setDrawRange(0, d > coarse ? big : d > fine ? medium : total)
    }
  }
}
