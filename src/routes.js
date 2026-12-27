// Metres in Blender's local horizontal frame. Both profiles are evaluated
// against the same grade field and walking surface as keyboard movement.
export const approaches = {
  willow: {
    id: 20,
    label: '柳园上坡',
    name: '柳园 · 正业路',
    speed: 2.18,
    // x, y, look-at x, look-at y, look elevation in radians
    points: [
      [26.63, 244.86, 28.91, 278.7, 0.034],
      [25.64, 252.27, 29.33, 285.5, 0.042],
      [24.78, 258.32, 28.91, 288.34, 0.058],
      [24.72, 267.84, 31.62, 288.53, 0.081],
      [25.26, 273.38, 33.33, 287.71, 0.114],
      [27.69, 279.72, 35.05, 286.26, 0.071],
      [29.07, 283.61, 35.71, 285.56, 0.035],
      [29.41, 286.14, 35.65, 289.16, 0.05],
      [29.85, 289.52, 39.77, 302.98, 0.175],
      [30.26, 295.37, 44.11, 306.82, 0.365],
    ],
    stops: [
      ['正业路', 0],
      ['单车停放区', 0.241],
      ['柳园保安亭', 0.7],
      ['崇理书院', 1],
    ],
    next: 22,
  },
  jun: {
    id: 21,
    label: '均园上坡',
    name: '均园 · 正行路',
    speed: 2.49,
    points: [
      [-183.39, 182.13, -201.79, 213.09, 0.018],
      [-187.89, 187.49, -203.45, 217.37, 0.024],
      [-193.71, 195.02, -203.26, 217.21, 0.036],
      [-199.59, 204.61, -203.19, 224.68, 0.058],
      [-204.45, 211.41, -202.36, 225.59, 0.055],
      [-206.69, 215.37, -201.41, 225.47, 0.049],
      [-205.82, 218.57, -201.45, 226.61, 0.063],
      [-201.52, 220.32, -195.43, 227.34, 0.103],
      [-195.73, 221.79, -182.35, 228.34, 0.139],
      [-189.07, 223.33, -176.16, 227.58, 0.129],
      [-181.31, 225.64, -167.88, 231.26, 0.163],
    ],
    stops: [
      ['正行路', 0],
      ['单车停放区', 0.131],
      ['均园保安亭', 0.617],
      ['D、E 栋', 1],
    ],
    next: 26,
  },
}
const smooth = (a, b, c, d, t) =>
  b +
  0.5 *
    t *
    (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))

// Distance parameterisation avoids speeding up at a bend. Interpolate headings
// across wraparound instead of steering at a moving target with variable range.
export function makeRoute(id) {
  const info = approaches[id]
  const result = []
  let angle,
    distance = 0
  const keys = info.points.map(([x, y, u, v, pitch]) => {
    const yaw = Math.atan2(x - u, v - y)
    angle =
      angle === undefined
        ? yaw
        : angle + Math.atan2(Math.sin(yaw - angle), Math.cos(yaw - angle))
    return [x, y, angle, pitch]
  })
  for (let i = 1; i < keys.length; i++) {
    const a = keys[i - 2] || keys[i - 1],
      b = keys[i - 1],
      c = keys[i],
      d = keys[i + 1] || c
    for (let j = i === 1 ? 0 : 1; j <= 120; j++) {
      const sample = b.map((v, m) => smooth(a[m], v, c[m], d[m], j / 120))
      const last = result.at(-1)
      if (last)
        distance += Math.hypot(sample[0] - last.p[0], sample[1] - last.p[1])
      result.push({ d: distance, p: sample })
    }
  }
  function sample(t) {
    const s = Math.max(0, Math.min(t, 1)) * distance
    let i = 0,
      j = result.length - 1
    while (j > i + 1) {
      const k = (i + j) >> 1
      if (result[k].d < s) i = k
      else j = k
    }
    const a = result[i],
      b = result[j],
      u = (s - a.d) / (b.d - a.d)
    const p = a.p.map((x, k) => x + u * (b.p[k] - x))
    // Look across the lakeside row at Willow, then back toward the guard
    // booth. At Junyuan the nearer stand is on the right before D's corner.
    // Ease in/out without changing any longitudinal distances or timings.
    const [begin, centre, end, turn, dip] =
      id === 'willow'
        ? [0.048, 0.2513, 0.467, 0.673, 0.084]
        : [0.007, 0.1162, 0.328, -0.664, 0.057]
    if (t > begin && t < end) {
      const phase =
        t < centre ? (t - begin) / (centre - begin) : (end - t) / (end - centre)
      const look = 0.5 - 0.5 * Math.cos(Math.PI * phase)
      p[2] += turn * look
      p[3] -= dip * look
    }
    return p
  }
  return { ...info, key: id, distance, sample, duration: distance / info.speed }
}
