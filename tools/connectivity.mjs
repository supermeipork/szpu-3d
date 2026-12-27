// Check whether every modelled arrival point has a path to and from its entrance.
// Test 0.5 m orthogonal steps on the same collision raster used in the browser.
import sharp from 'sharp'
import { spots, Walk } from '../src/ground.js'
import { cities } from '../src/views.js'

const root = process.argv[2] || 'public'
let isolated = 0
for (const [key, list] of Object.entries(spots)) {
  const { data: floor, info } = await sharp(
    root + '/models/' + key + '-walk.png',
  )
    .greyscale()
    .raw()
    .toBuffer({ resolveWithObject: true })
  const n = info.width
  if (info.height !== n || info.channels !== 1)
    throw new Error('Invalid ground raster')
  const cell = ([x, y]) =>
    Math.round(n / 2 - y * 2) * n + Math.round(n / 2 + x * 2)
  const start = cell(list[0])
  if (key === 'east') {
    // Walk across the lake crossings in both directions with the actual viewer
    // controller. This catches narrow breaks that a route around the lake hides.
    const paths = {
      island: [
        [-12.28, 107.82],
        [1.73, 111],
      ],
      north: [
        [-10.48, 221.97],
        [18.88, 231.83],
      ],
      boardwalk: [
        [-5.7, 165.5],
        [-5.3, 165],
        [-0.5, 159.1],
        [4.7, 166.4],
        [10.8, 167.1],
        [20.4, 157.32],
        [27.6, 157.81],
        [36.5, 163],
        [37, 163.3],
      ],
    }
    for (const [name, waypoints] of Object.entries(paths)) {
      for (const points of [waypoints, [...waypoints].reverse()]) {
        const [x, y] = points[0]
        const visitor = Object.assign(Object.create(Walk.prototype), {
          x,
          y,
          n,
          map: floor,
          z: floor[cell([x, y])] / 100,
          keys: new Set(['KeyW']),
          axes: [0, 0],
          last: 1,
          pose() {},
        })
        for (const [tx, ty] of points.slice(1)) {
          const dx = tx - visitor.x,
            dy = ty - visitor.y
          const len = Math.hypot(dx, dy)
          visitor.yaw = Math.atan2(-dx, dy)
          const frames = Math.ceil(len / 0.15)
          for (let i = 0; i < frames; i++)
            visitor.update(visitor.last + (1000 * len) / 3.1 / frames)
          if (Math.hypot(tx - visitor.x, ty - visitor.y) > 0.05) {
            console.error(
              name,
              'blocked at',
              visitor.x,
              visitor.y,
              'on way to',
              tx,
              ty,
            )
            isolated++
            break
          }
        }
      }
    }
    if (!isolated)
      console.log('All three East Lake crossings passed in both directions')
  }
  const allowed = new Uint8Array(floor.length)
  const queue = new Uint32Array(floor.length)
  const adjacent = [1, -1, n, -n]
  for (const invert of [1, -1]) {
    allowed.fill(0)
    let end = 1
    queue[0] = start
    allowed[start] = 1
    for (let i = 0; i < end; i++) {
      const a = queue[i]
      for (const diff of adjacent) {
        const b = a + diff
        if (
          b >= 0 &&
          b < floor.length &&
          !allowed[b] &&
          floor[b] <= 182 &&
          invert * (floor[b] - floor[a]) <= 46 &&
          !(diff === 1 && b % n === 0) &&
          !(diff === -1 && a % n === 0)
        ) {
          allowed[b] = 1
          queue[end++] = b
        }
      }
    }
    const missed = list.flatMap((xy, id) =>
      allowed[cell(xy)] ? [] : [[id, cities[key].views[id][1]]],
    )
    console.log(
      key,
      invert === 1 ? 'from entrance' : 'to entrance',
      list.length - missed.length,
      'of',
      list.length,
      'unreachable',
      missed,
    )
    isolated += missed.length
  }
}
process.exitCode = isolated ? 1 : 0
