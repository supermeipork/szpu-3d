import { tangents, lookControls } from './look.js'
import { asset } from './asset.js'
import { footLayer } from './pavement.js'
// Each arrival point is a clear patch of ground with a view towards the landmark.
export const spots = {
  east: [
    [390, 5.5, 354, 5.5, 4],
    [377.1, 5.5, 354, 5.5, 5.38],
    [217, 5.5, 164, 6, 17],
    [38, 70, 9, 208, 13],
    [81, -110, 44, -86, 12],
    [120, -97, 205, -97, 10],
    [156, -124, 156, -170, 10],
    [31.25, 238.75, 24.02, 346.9, 39.2],
    [-200, 370, -321, 427, 21.48],
    [-206, 437, -342, 501, 41.48],
    [-132, 360, -118, 440, 15.48],
    [79, -242, 20, -205, 10],
    [331, 5.5, 319, 5.5, 2.16],
    [103, -160, 99, -40, 3.14],
    [-4, 110, 11, 115, 3],
    [33, 70, 35, 233, 22],
  ],
  west: [
    [17, -273, 11, -211, 6],
    [60, -227, 151, -257, 5],
    [-14, -180, -61, -177, 10],
    [13, -178, 87, -176, 9],
    [8, -135, 6, -74, 12],
    [18, 53, -54, 118, 11],
    [256, -83, 260, -36, 10],
    [437, -211, 459, -126, 13],
  ],
  north: [
    [118, -133, 54, -133, 10],
    [53, -103, 22, -82, 10],
    [77, -145, 52, -126, 6],
    [13, -126, -68, -80, 39],
    [42, 79, 46, 144, 18],
  ],
}
const bindings = [
  'KeyW',
  'KeyS',
  'KeyA',
  'KeyD',
  'ArrowUp',
  'ArrowDown',
  'ArrowLeft',
  'ArrowRight',
  'ShiftLeft',
  'ShiftRight',
]
spots.east.push(
  [199, 10, 175, 23, 30],
  [218, 5.5, 225, 5.5, 2],
  [75, -112, 66, -108, 3.12],
  [49.5, 65, 49.3, 70.96, 1.56],
  [24.23, 258.12, 29.4, 287.1, 7.31],
  [-189.81, 187.64, -203.3, 218.99, 12.86],
  [-8.19, 340.01, -53.33, 346.18, 23.51],
  [-209.29, 218.23, -179.34, 231.43, 14.61],
  [26.8, 275.4, 36.1, 286.36, 5.58],
  [-32.7, 328.14, -39.9, 286.2, 4.4],
  [-191.11, 220.3, -196, 234, 26.45],
  [24.12, 282.03, 49.1, 312.77, 27.85],
)
const clamp = (x, a, b) => Math.min(b, Math.max(a, x))

export class Walk {
  constructor(world, stick) {
    this.world = world
    this.stick = stick
    this.keys = new Set()
    this.axes = [0, 0]
    this.active = false
    const canvas = world.el
    this.cancelLook = lookControls(canvas, {
      active: () => this.active && !document.querySelector('dialog[open]'),
      start: () => {
        this.follow?.pause()
        this.looking = true
      },
      field: () => {
        const y = Math.tan((this.world.camera.fov * Math.PI) / 360)
        return [y * this.world.camera.aspect, y]
      },
      move: (dx, dy, ratio) => {
        this.follow?.pause()
        this.yaw += dx
        this.pitch = clamp(this.pitch + dy, -Math.PI / 2, Math.PI / 2)
        if (ratio !== 1) this.magnify(ratio)
        this.pose()
      },
      end: () => {
        this.looking = false
        this.world.dirty = true
        this.onLook?.()
      },
      toggle: () => this.setZoom(this.zoom && this.zoom < 0.68 ? null : 0.49),
    })
    const push = (e) => {
      const b = stick.getBoundingClientRect(),
        r = b.width * 0.33
      const x = (e.clientX - b.left - b.width * 0.5) / r,
        y = (e.clientY - b.top - b.height * 0.5) / r
      const len = Math.max(1, Math.hypot(x, y))
      this.axes = [x / len, -y / len]
      stick.firstElementChild.style.transform =
        'translate(' + (x / len) * r + 'px,' + (y / len) * r + 'px)'
    }
    stick.addEventListener('pointerdown', (e) => {
      this.follow?.detach()
      stick.setPointerCapture(e.pointerId)
      push(e)
    })
    stick.addEventListener('pointermove', (e) => {
      if (stick.hasPointerCapture(e.pointerId)) push(e)
    })
    stick.addEventListener('lostpointercapture', () => this.release())
    addEventListener('keydown', (e) => {
      if (
        this.active &&
        !document.querySelector('dialog[open]') &&
        bindings.includes(e.code)
      ) {
        if (e.target.type === 'range') return
        this.follow?.detach()
        this.keys.add(e.code)
        e.preventDefault()
      }
    })
    addEventListener('keyup', (e) => this.keys.delete(e.code))
    addEventListener('blur', () => {
      this.cancelLook()
      this.looking = false
      this.release()
    })
  }
  magnify(factor) {
    const camera = this.world.camera
    const old =
      this.zoom ??
      Math.tan((camera.fov * Math.PI) / 360) / tangents(camera.aspect, 1)[1]
    this.setZoom(clamp(old * factor, 0.24, 1.15))
  }
  setZoom(value) {
    if (!this.active) return
    this.zoom = value
    const w = this.world
    w.camera.fov = w.lens(null)
    w.camera.updateProjectionMatrix()
    w.dirty = true
    clearTimeout(this.lookTimer)
    this.lookTimer = setTimeout(() => {
      if (this.active) this.onLook?.()
    }, 165)
  }
  release() {
    this.keys.clear()
    this.axes = [0, 0]
    this.moving = false
    this.stick.firstElementChild.style.transform = ''
  }
  async load(key, current = () => true) {
    const img = new Image()
    img.src = asset('/models/' + key + '-walk.png')
    await img.decode()
    if (!current()) return
    const canvas = document.createElement('canvas')
    this.n = canvas.width = canvas.height = img.width
    const ctx = canvas.getContext('2d', { willReadFrequently: true })
    ctx.drawImage(img, 0, 0)
    const map = new Uint8Array(this.n * this.n)
    // Read narrow rows to keep memory usage down on mobile.
    for (let y = 0; y < this.n; y += 128) {
      const rows = Math.min(this.n - y, 128)
      const data = ctx.getImageData(0, y, this.n, rows).data
      for (let i = 0; i < data.length; i += 4) map[y * this.n + i / 4] = data[i]
    }
    canvas.width = canvas.height = 1
    this.map = map
    this.key = key
  }
  height(x, y) {
    const u = Math.round(this.n * 0.5 + x * 2),
      v = Math.round(this.n * 0.5 - y * 2)
    if (u < 0 || u >= this.n || v < 0 || v >= this.n) return 10
    return this.map[v * this.n + u] / 100
  }
  findSpot(x, y, reach = 5) {
    if (!Number.isFinite(x) || !Number.isFinite(y)) return null
    for (let d = 0; d <= reach; d += 0.5) {
      const count = d === 0 ? 1 : Math.max(8, Math.ceil(2 * Math.PI * d))
      for (let i = 0; i < count; i++) {
        const u = x + d * Math.cos((i * 2 * Math.PI) / count),
          v = y + d * Math.sin((i * 2 * Math.PI) / count)
        if (this.height(u, v) < 1.82) return [u, v]
      }
    }
    return null
  }
  enter(id, point = null) {
    const w = this.world
    w.flight = null
    w.controls.enabled = false
    // The preceding flight may have cached the simplified tree shadows.
    if (w.renderer?.shadowMap) w.renderer.shadowMap.needsUpdate = true
    this.cancelLook()
    this.looking = false
    this.active = true
    this.release()
    const [x, y, a, b, h] = spots[this.key][id]
    const safe = point && this.findSpot(point[0], point[1])
    const position = safe || this.findSpot(x, y, 10) || spots[this.key][0]
    this.x = position[0]
    this.y = position[1]
    this.z = this.height(this.x, this.y)
    this.eyeLayer = footLayer(this)
    this.zoom = safe && point[4] >= 0.24 && point[4] <= 1.15 ? point[4] : null
    if (safe && Number.isFinite(point[5])) {
      const layer = point[5] - 1.66 - (w.relief?.height(this.x, this.y) || 0)
      if (Math.abs(this.z - layer) < 0.16) this.eyeLayer = layer
    }
    this.yaw = safe ? point[2] : Math.atan2(this.x - a, b - this.y)
    this.pitch = safe
      ? clamp(point[3], -Math.PI / 2, Math.PI / 2)
      : Math.atan2(
          h - 1.66 - (w.relief?.height(this.x, this.y) || 0),
          Math.hypot(a - this.x, b - this.y),
        )
    this.last = null
    w.resize()
    this.pose()
  }
  exit() {
    this.active = false
    clearTimeout(this.lookTimer)
    this.cancelLook()
    this.looking = false
    this.release()
    this.world.controls.enabled = true
    if (this.world.renderer?.shadowMap)
      this.world.renderer.shadowMap.needsUpdate = true
    this.world.resize()
  }
  pose() {
    const w = this.world
    const grade = w.relief?.height(this.x, this.y) || 0
    w.camera.position.set(
      this.x,
      1.66 + (this.eyeLayer ?? this.z) + grade,
      -this.y,
    )
    w.camera.rotation.set(this.pitch, this.yaw, 0, 'YXZ')
    w.dirty = true
  }
  update(now) {
    const dt = Math.min(0.18, (now - (this.last || now)) / 1000)
    this.last = now
    const key = (a, b) => Number(this.keys.has(a) || this.keys.has(b))
    const u =
      this.axes[0] + key('KeyD', 'ArrowRight') - key('KeyA', 'ArrowLeft')
    const v = this.axes[1] + key('KeyW', 'ArrowUp') - key('KeyS', 'ArrowDown')
    if (this.follow?.update(now)) return
    this.moving = Boolean(this.looking || u || v)
    if (!u && !v) return
    const distance =
      ((key('ShiftLeft', 'ShiftRight') ? 7.5 : 3.1) * dt) /
      Math.max(1, Math.hypot(u, v))
    const dx = (Math.cos(this.yaw) * u - Math.sin(this.yaw) * v) * distance
    const dy = (Math.sin(this.yaw) * u + Math.cos(this.yaw) * v) * distance
    const startX = this.x,
      startY = this.y
    const steps = Math.max(1, Math.ceil(distance / 0.22))
    for (let i = 0; i < steps; i++) {
      const pass = (x, y) => {
        const ground = this.height(x, y)
        if (ground > 1.82 || ground > this.z + 0.46) return false
        const field = this.world?.relief
        if (
          field &&
          Math.abs(field.height(x, y) - field.height(this.x, this.y)) > 0.17
        )
          return false
        this.z = ground
        this.x = x
        this.y = y
        return true
      }
      const xx = this.x + dx / steps,
        yy = this.y + dy / steps
      if (!pass(xx, yy)) {
        pass(xx, this.y)
        pass(this.x, yy)
      }
    }
    if (this.x !== startX || this.y !== startY) this.eyeLayer = footLayer(this)
    this.pose()
  }
}
