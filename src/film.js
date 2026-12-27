import { asset } from './asset.js'

export const chapters = [
  { slug: 'willow', t: 0, short: '柳园上坡', name: '柳园 · 正业路' },
  { slug: 'willow', t: 0.2513, short: '柳园单车', name: '柳园 · 单车停放区' },
  { slug: 'willow', t: 0.7894, short: '柳园岗亭', name: '柳园 · 保安亭' },
  { slug: 'willow', t: 0.998, short: '崇理书院', name: '柳园 · 崇理书院' },
  { slug: 'jun', t: 0, short: '均园上坡', name: '均园 · 正行路' },
  { slug: 'jun', t: 0.1162, short: '均园单车', name: '均园 · 单车停放区' },
  { slug: 'jun', t: 0.6483, short: '均园岗亭', name: '均园 · 保安亭' },
  { slug: 'jun', t: 0.942, short: '均园宿舍', name: '均园 · D、E 栋' },
]
export function chapterOf(name, t) {
  let page = name === 'willow' ? 0 : 4
  const starts =
    name === 'willow' ? [0.167, 0.54, 0.867] : [0.081, 0.456, 0.732]
  for (const mark of starts) if (t >= mark) page++
  return page
}

// Display a Blender animation of the sampled walk, with no dependency on a
// graphics driver. All navigation state stays in distance along the same curve.
export class WalkFilm {
  constructor(container, name, follow, handlers) {
    this.host = container
    this.key = name
    this.follow = follow
    this.handlers = handlers
    this.events = new AbortController()
    this.command = this.progress = 0
    const v = (this.video = document.createElement('video'))
    v.muted = v.defaultMuted = v.playsInline = v.disablePictureInPicture = true
    v.setAttribute('playsinline', '')
    v.setAttribute(
      'aria-label',
      name === 'willow' ? '柳园上坡三维渲染' : '均园上坡三维渲染',
    )
    v.preload = 'auto'
    v.poster = asset('/paths/' + name + '-cover.webp')
    const on = (ev, cb) =>
      v.addEventListener(ev, cb, { signal: this.events.signal })
    const ready = () => {
      if (this.ready || v.readyState < 2 || v.seeking) return
      this.ready = true
      handlers.onReady()
    }
    on('loadedmetadata', () => this.seek(this.progress))
    on('loadeddata', ready)
    on('canplay', ready)
    on('seeked', ready)
    on('click', () => follow.toggle())
    on('playing', () => {
      this.blocked(false)
      ready()
    })
    on('pause', () => {
      if (!v.ended && follow.playing && !v.seeking) follow.pause()
    })
    on('waiting', () => this.blocked(true))
    on('canplay', () => this.blocked(false))
    on('ended', () => {
      follow.frame(1)
      follow.pause()
    })
    on('error', () => handlers.onError(v.error?.message))
    v.src = asset('/paths/' + name + '.mp4')
    container.append(v)
  }
  still() {
    const v = this.video
    if (v.readyState < 2 || v.seeking || !v.videoWidth) return null
    // Hold the last decoded frame while the matching walk map arrives.
    const c = document.createElement('canvas')
    c.width = v.videoWidth
    c.height = v.videoHeight
    try {
      c.getContext('2d', { alpha: false }).drawImage(v, 0, 0)
      return c.toDataURL('image/webp', 0.93)
    } catch {
      return null
    } finally {
      c.width = c.height = 1
    }
  }
  seek(t) {
    this.progress = t
    if (!this.length) return
    const time = t * this.length
    if (Math.abs(this.video.currentTime - time) > 0.008)
      this.video.currentTime = time
  }
  get length() {
    const v = this.video
    return Number.isFinite(v.duration) ? Math.max(0, v.duration - 1 / 24) : 0
  }
  blocked(flag) {
    clearTimeout(this.delay)
    if (flag)
      this.delay = setTimeout(() => {
        if (this.ready && this.follow.playing)
          this.host.classList.add('buffering')
      }, 340)
    else this.host.classList.remove('buffering')
  }
  sync() {
    if (this.follow.playing) {
      const epoch = ++this.command
      this.video.play().catch((err) => {
        if (this.events.signal.aborted || this.command !== epoch) return
        if (err.name === 'NotAllowedError' || err.name === 'AbortError')
          this.follow.pause()
        else this.handlers.onError(err.message)
      })
      this.poll()
    } else {
      this.command = (this.command || 0) + 1
      this.video.pause()
      this.blocked(false)
      cancelAnimationFrame(this.raf)
    }
  }
  poll() {
    cancelAnimationFrame(this.raf)
    const next = () => {
      if (!this.follow.playing || this.events.signal.aborted) return
      const v = this.video
      if (!v.seeking && this.length > 0 && v.readyState >= 2) {
        const t = Math.min(1, v.currentTime / this.length)
        if (Math.abs(t - this.follow.t) > 0.0001) this.follow.frame(t)
      }
      this.raf = requestAnimationFrame(next)
    }
    this.raf = requestAnimationFrame(next)
  }
  chapter(t) {
    this.handlers.onProgress(this.key, t)
  }
  close() {
    this.events.abort()
    cancelAnimationFrame(this.raf)
    this.blocked(false)
    const v = this.video
    v.pause()
    v.removeAttribute('src')
    v.remove()
    v.load()
  }
}
