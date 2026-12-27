import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { asset } from './asset.js'
import { baselineFor, verticalTravel } from './parallax.js'

const limit = T.MathUtils.clamp
const atlasLoader = new GLTFLoader()
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches
const distance = ([a, b]) => (b ? Math.hypot(a.x - b.x, a.y - b.y) : 0)
const middle = ([a, b]) =>
  b ? { x: (a.x + b.x) * 0.5, y: (a.y + b.y) * 0.5 } : a

// Recover the projective coordinates from *fragment position* in the original
// camera space. Interpolating literal vertex UVs bends text at depth edges.
const vertex = `
attribute float _view_depth;
uniform bool movingCamera;
varying vec3 original;
void main() {
  original=position;
  // Change depth along the original ray only during a dolly. The fitted
  // surface bounds the area change at the foreground/background boundary.
  if(movingCamera && _view_depth>0.) original*=_view_depth/(-position.z);
  gl_Position=projectionMatrix*modelViewMatrix*vec4(original,1.);
}`
const fragment = `
uniform sampler2D image;
uniform vec2 optical;
varying vec3 original;
void main(){
  vec2 uv=.5+original.xy*optical/(-original.z);
  gl_FragColor=texture2D(image,uv);
  #include <colorspace_fragment>
}`
function clean(mesh) {
  if (!mesh) return
  mesh.geometry.dispose()
  mesh.material.uniforms?.image?.value?.dispose()
  mesh.material.dispose()
  mesh.removeFromParent()
}

export class PhotoView {
  constructor(host, onInput = () => {}) {
    this.host = host
    this.onInput = onInput
    this.camera = new T.PerspectiveCamera()
    this.scene = new T.Scene()
    this.fit = false
    this.renderer = new T.WebGLRenderer({
      alpha: false,
      antialias: false,
      powerPreference: 'high-performance',
    })
    this.renderer.setClearColor(0x081722)
    this.el = this.renderer.domElement
    this.el.setAttribute(
      'aria-label',
      '实景投影，拖动改变视角，滚轮或两指缩放，双击放大或复位',
    )
    this.el.tabIndex = 0
    this.el.className = 'field'
    this.host.append(this.el)
    this.serial = 0
    this.offset = new T.Vector2()
    this.pan = new T.Vector2()
    this.zoom = 1
    this.pointers = new Map()
    this.events = new AbortController()
    this.size()
    this.bind()
  }
  size() {
    const canvas =
      this.host === document.body ? null : this.host.getBoundingClientRect()
    const w = (this.width = Math.round(canvas?.width || innerWidth)),
      h = (this.height = Math.round(canvas?.height || innerHeight))
    this.renderer.setPixelRatio(
      Math.min(devicePixelRatio, 2.25, Math.sqrt(5200000 / (w * h))),
    )
    this.renderer.setSize(w, h)
    this.draw()
  }
  bind() {
    const e = this.el,
      opts = { signal: this.events.signal }
    window.addEventListener('resize', () => this.size(), opts)
    window.addEventListener('blur', () => this.pointers.clear(), opts)
    e.addEventListener(
      'pointerdown',
      (ev) => {
        if (!this.mesh || ev.button !== 0) return
        this.onInput()
        this.pointers.set(ev.pointerId, { x: ev.clientX, y: ev.clientY })
        e.setPointerCapture(ev.pointerId)
        e.classList.add('moving')
      },
      opts,
    )
    const release = (ev) => {
      this.pointers.delete(ev.pointerId)
      if (!this.pointers.size) e.classList.remove('moving')
    }
    for (const type of ['pointerup', 'pointercancel', 'lostpointercapture'])
      e.addEventListener(type, release, opts)
    e.addEventListener(
      'pointermove',
      (ev) => {
        if (!this.mesh || !this.pointers.has(ev.pointerId)) return
        const before = Array.from(this.pointers.values())
        this.pointers.set(ev.pointerId, { x: ev.clientX, y: ev.clientY })
        const after = Array.from(this.pointers.values())
        const a = middle(before),
          b = middle(after)
        if (after.length === 2 && distance(before) > 1)
          this.magnify(distance(after) / distance(before), b.x, b.y)
        this.drag((b.x - a.x) / this.width, (b.y - a.y) / this.height)
      },
      opts,
    )
    e.addEventListener(
      'wheel',
      (ev) => {
        ev.preventDefault()
        this.onInput()
        this.magnify(
          Math.exp(
            limit(
              -ev.deltaY * (ev.deltaMode === 1 ? 0.042 : 0.0022),
              -0.48,
              0.48,
            ),
          ),
          ev.clientX,
          ev.clientY,
        )
      },
      { ...opts, passive: false },
    )
    e.addEventListener(
      'dblclick',
      (ev) => {
        if (this.zoom > 1.12) this.reset()
        else this.magnify(1.92, ev.clientX, ev.clientY)
      },
      opts,
    )
  }
  async load(station, callback) {
    const id = ++this.serial
    this.pending?.abort()
    const pending = (this.pending = new AbortController())
    const response = await fetch(asset('/survey/' + station.slug + '.glb'), {
      signal: pending.signal,
    })
    if (!response.ok) throw new Error('投影资源 ' + response.status)
    const bytes = await response.arrayBuffer()
    callback?.(0.78)
    if (id !== this.serial) return false
    const model = await atlasLoader.parseAsync(bytes, '')
    const object = model.scene.children[0]
    if (id !== this.serial) {
      object.material.map?.dispose()
      clean(object)
      return false
    }
    const ratio = station.width / station.height,
      focal = station.lens / 36
    const texture = object.material.map
    texture.colorSpace = T.SRGBColorSpace
    texture.anisotropy = 4
    object.material.dispose()
    object.material = new T.ShaderMaterial({
      uniforms: {
        movingCamera: { value: false },
        image: { value: texture },
        optical: { value: new T.Vector2(focal, -focal * ratio) },
      },
      vertexShader: vertex,
      fragmentShader: fragment,
      side: T.DoubleSide,
    })
    clean(this.mesh)
    this.mesh = object
    this.scene.add(object)
    this.camera.near = station.near * 0.35
    this.camera.far = station.far * 1.05
    this.camera.fov = T.MathUtils.radToDeg(
      2 * Math.atan(1 / (2 * focal * ratio)),
    )
    this.station = station
    this.reset(true)
    callback?.(1)
    return true
  }
  reset(immediate = false) {
    if (!this.station) return
    this.zoom = 1
    this.offset.set(0, 0)
    this.pan.fromArray(this.station.focus)
    if (immediate) this.draw()
    else this.refresh()
  }
  magnify(factor, x = this.width / 2, y = this.height / 2) {
    if (!this.mesh) return
    const previous = this.zoom
    this.zoom = limit(this.zoom * factor, 1, 4)
    if (previous === this.zoom) return
    this.pan.x += (x / this.width - 0.5) * this.w * (1 - previous / this.zoom)
    this.pan.y += (y / this.height - 0.5) * this.h * (1 - previous / this.zoom)
    this.refresh()
  }
  drag(x, y) {
    if (!this.mesh) return
    this.pan.x -= x * this.w
    this.pan.y -= y * this.h
    const k = reduced ? 0.73 : 1
    this.offset.x = limit(this.offset.x - 4.2 * x * k, -1, 1)
    this.offset.y = limit(this.offset.y - 4.2 * y * k, -1, 1)
    this.refresh()
  }
  restore([x, y, zoom, u, v]) {
    if (!this.mesh || ![x, y, zoom, u, v].every(Number.isFinite)) return
    this.zoom = limit(zoom, 1, 4)
    this.pan.set(x, y)
    this.offset.set(limit(u, -1, 1), limit(v, -1, 1))
    this.draw()
  }
  parameters() {
    const { x, y } = this.pan
    return [x, y, this.zoom, this.offset.x, this.offset.y]
      .map((n) => n.toFixed(5))
      .join(',')
  }
  refresh() {
    if (this.frame) return
    this.frame = requestAnimationFrame(() => {
      this.frame = null
      this.draw()
    })
  }
  draw(flat = false) {
    if (!this.mesh || this.host.hidden) return
    const { width, height, lens, near } = this.station
    const ratio = width / height
    const c = this.camera
    const field = this.width / this.height / ratio
    const entire = this.fit && !flat
    const scale = flat ? 1 : entire ? this.zoom : 1.046 * this.zoom
    this.w = (entire ? Math.max(field, 1) : Math.min(field, 1)) / scale
    this.h = (entire ? Math.max(1 / field, 1) : Math.min(1 / field, 1)) / scale
    const bound = (p, a) =>
      a > 0.963 ? 0.5 : limit(p, a / 2 + 0.0185, 1 - a / 2 - 0.0185)
    if (!flat) {
      this.pan.x = bound(this.pan.x, this.w)
      this.pan.y = bound(this.pan.y, this.h)
    }
    // The E block is seen through leaves adjacent to the lens. Limit travel
    // on shots with many thin silhouettes to minimise exposed occlusion edges.
    const baseline = baselineFor(this.station.slug)
    const stationary = flat || (entire && (this.h > 0.96 || this.w > 0.96))
    const u = stationary ? 0 : (baseline * this.offset.x) / this.zoom
    const v = stationary
      ? 0
      : (baseline * verticalTravel * this.offset.y) / this.zoom
    this.mesh.material.uniforms.movingCamera.value = u !== 0 || v !== 0
    const left = (flat ? 0.5 : this.pan.x) - this.w * 0.5 - u * 0.35
    const top = (flat ? 0.5 : this.pan.y) - this.h * 0.5 - v * 0.35
    c.setViewOffset(
      width,
      height,
      width * left,
      height * top,
      width * this.w,
      height * this.h,
    )
    c.position.set((u * near * 36) / lens, (-v * near * 36) / (lens * ratio), 0)
    this.renderer.render(this.scene, c)
  }
  release() {
    ++this.serial
    this.pending?.abort()
    this.events.abort()
    cancelAnimationFrame(this.frame)
    clean(this.mesh)
    this.mesh = null
    this.el.remove()
    this.renderer.dispose()
    if (!this.renderer.getContext().isContextLost())
      this.renderer.forceContextLoss()
  }
}
