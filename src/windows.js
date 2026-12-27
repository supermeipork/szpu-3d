import { Vector3, Uint8BufferAttribute } from 'three'

// Give each pane its own local coordinates, temperature and light level.
// The assignment follows the glass faces, so no floor cuts through a window
// at an arbitrary world-space grid height. Balustrades remain unlit.
export function assignWindows(mesh, rooms = null) {
  const name = mesh.name || ''
  if (!/柳园|均园/.test(name) || name.includes('餐厅')) return null
  const g = mesh.geometry
  const position = g.attributes.position,
    index = g.index
  if (!index || !position) return null
  mesh.updateWorldMatrix(true, false)
  const count = position.count
  const roots = new Uint32Array(count),
    local = new Uint8Array(count * 4)
  for (let j = 0; j < count; j++) roots[j] = j
  function head(i) {
    while (roots[i] !== i) {
      roots[i] = roots[roots[i]]
      i = roots[i]
    }
    return i
  }
  for (let j = 0; j < index.count; j += 3) {
    const a = head(index.getX(j)),
      b = head(index.getX(j + 1)),
      c = head(index.getX(j + 2))
    roots[a] = roots[b] = c
  }
  const ranges = new Array(count),
    point = new Vector3()
  const find = (i) =>
    point.fromBufferAttribute(position, i).applyMatrix4(mesh.matrixWorld)
  for (let j = 0; j < count; j++) {
    const root = head(j),
      p = find(j)
    let item = ranges[root]
    if (!item) ranges[root] = item = { lo: p.clone(), hi: p.clone() }
    else {
      item.lo.min(p)
      item.hi.max(p)
    }
  }
  // A reproducible per-room variation. This is a simulated evening, with no
  // observation of room occupancy. The two new blocks use brighter lamps.
  const twin = name.startsWith('14') && name.includes('柳园')
  const hallway =
    name.includes('长廊') || name.includes('门廊') || name.includes('连廊')
  const tally = { total: 0, active: 0, rails: 0, area: 0 }
  for (const r of ranges) {
    if (!r) continue
    const { lo, hi } = r
    const width = Math.hypot(hi.x - lo.x, hi.z - lo.z),
      height = hi.y - lo.y
    r.axis = hi.x - lo.x > hi.z - lo.z ? 'x' : 'z'
    if (height < 0.9 || width < 0.32 || height > 3.45 || width > 8.5) {
      tally.rails++
      continue
    }
    let seed =
      Math.imul(Math.round((lo.x + hi.x) * 0.25), 73856093) ^
      Math.imul(Math.round((lo.z + hi.z) * 0.25), 19349663) ^
      Math.imul(Math.round((lo.y + hi.y) * 0.16), 83492791)
    function random() {
      seed ^= seed << 13
      seed ^= seed >>> 17
      seed ^= seed << 5
      return (seed >>> 0) / 4294967296
    }
    const on = random() < (hallway ? 0.94 : twin ? 0.81 : 0.64)
    const t = random()
    r.level = on
      ? Math.round(
          255 *
            (twin
              ? 0.48 + 0.49 * t
              : hallway
                ? 0.34 + 0.23 * t
                : 0.25 + 0.45 * t),
        )
      : 0
    r.tone = Math.round(
      255 * (twin ? 0.09 + 0.51 * random() : 0.13 + 0.85 * random()),
    )
    tally.total++
    tally.area += width * height
    if (on) {
      tally.active++
      rooms?.push([
        (lo.x + hi.x) * 0.5,
        -(lo.z + hi.z) * 0.5,
        (lo.y + hi.y) * 0.5,
        r.level * (twin ? 1.22 : 0.79),
      ])
    }
  }
  for (let j = 0; j < count; j++) {
    const r = ranges[head(j)]
    if (!r.level) continue
    const p = find(j),
      { lo, hi, axis } = r
    local[j * 4] = Math.round(
      (255 * (p[axis] - lo[axis])) / (hi[axis] - lo[axis]),
    )
    local[j * 4 + 1] = Math.round((255 * (p.y - lo.y)) / (hi.y - lo.y))
    local[j * 4 + 2] = r.level
    local[j * 4 + 3] = r.tone
  }
  g.setAttribute('windowState', new Uint8BufferAttribute(local, 4, true))
  return tally
}

export const paneLight = /* glsl */ `
  vec2 uv = vWindow.xy;
  float warm = vWindow.w;
  float span = max(fwidth(uv.y),fwidth(uv.x));
  float detail = 1.-smoothstep(.076,.32,span);
  vec3 lamp = mix(vec3(1.,.602,.267),vec3(.76,.90,1.),smoothstep(.21,.90,warm));
  float edge = min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y));
  float frame=smoothstep(.00,.064,edge);
  float folds=.021*cos(uv.x*66.)+.035*sin(uv.x*41.);
  float drape=smoothstep(warm*.49,warm*.49+.022,uv.x);
  float shade=mix(.63+folds,1.,drape)*(.64+.42*uv.y);
  float glow=mix(.82,(.68+.32*frame)*shade,detail);
  outgoingLight += lamp*glow*vWindow.z*(.199*dusk+1.534*night);
`
