import { makeRoute } from './routes.js'
import { roadLayer } from './pavement.js'
import { icon } from './icons.js'

const $ = (s) => document.querySelector(s)
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches

export class Follow {
  constructor(updateUrl, manual, jump) {
    this.change = updateUrl
    this.release = manual
    this.track = $('#track')
    this.play = $('#routePlay')
    this.play.onclick = () => this.toggle()
    $('#freeWalk').onclick = () => this.detach()
    $('#track').oninput = () => {
      if (!this.route) return
      this.pause()
      this.frame(Number(this.track.value) / 1000)
      this.player?.seek(this.t)
      this.change()
    }
    $('#routeNext').onclick = () => {
      const id = this.route.next
      if (this.player) this.player.handlers.onNext(id)
      else {
        this.off()
        jump(id)
      }
    }
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) this.pause()
    })
  }
  start(name, walk, progress = 0, paused = false, player = null) {
    this.player = player
    this.walk = walk
    this.route = makeRoute(name)
    this.time = null
    document.body.classList.add('following')
    $('#itinerary').hidden = false
    $('#routeNext').textContent =
      name === 'willow' ? '去看 F、G 栋' : '去看 E 栋'
    this.playing = !reduced && !paused
    this.frame(progress)
    player?.seek(progress)
    this.label()
    this.change()
  }
  label() {
    const text = this.playing
      ? '暂停行走'
      : this.t === 1
        ? '重新行走'
        : '继续行走'
    this.play.title = text
    this.play.setAttribute('aria-label', text)
    this.play.innerHTML = icon(
      this.playing ? 'pause' : this.t === 1 ? 'rotate' : 'play',
    )
    if (this.player) this.player.sync()
    else this.walk.moving = this.playing
  }
  pause() {
    if (!this.route || !this.playing) return
    this.playing = false
    this.time = null
    this.label()
    this.change()
  }
  toggle() {
    if (!this.route) return
    if (this.playing) {
      this.pause()
      return
    }
    if (this.t >= 0.999) {
      this.t = 0
      this.player?.seek(0)
    }
    this.playing = true
    this.time = null
    this.label()
    this.change()
  }
  frame(t) {
    const w = this.walk,
      r = this.route
    this.t = Math.min(1, Math.max(0, t))
    if (this.player) this.player.chapter(this.t)
    else {
      const [x, y, yaw, pitch] = r.sample(this.t)
      const ground = w.height(x, y)
      if (ground > 1.82) {
        this.detach()
        return
      }
      w.x = x
      w.y = y
      w.yaw = yaw
      w.pitch = pitch
      w.z = ground
      w.eyeLayer = roadLayer(w, r, this.t)
      w.pose()
    }
    this.track.value = Math.round(this.t * 1000)
    this.track.style.setProperty('--progress', this.t * 100 + '%')
    const meter = Math.round(this.t * r.distance)
    const label = r.stops.reduce(
      (p, [name, start]) => (start <= this.t + 0.061 ? name : p),
      '',
    )
    $('#routeLocation').textContent = label
    $('#travelled').textContent = meter + ' / ' + Math.round(r.distance) + ' m'
    this.track.setAttribute('aria-valuetext', label + '，已行走' + meter + '米')
  }
  update(now) {
    if (!this.route || this.player || !this.playing) return false
    const seconds = Math.max(
      0,
      Math.min(0.27, (now - (this.time || now)) / 1000),
    )
    this.time = now
    this.frame(this.t + seconds / this.route.duration)
    if (this.t === 1) this.pause()
    return this.playing
  }
  detach() {
    if (!this.route) return
    if (this.player) this.player.handlers.onManual(this.route.sample(this.t))
    else {
      this.off()
      this.release()
    }
  }
  off() {
    if (!this.route) return
    if (this.walk) this.walk.moving = false
    this.player?.close()
    this.player = this.walk = null
    this.route = null
    this.playing = false
    this.time = null
    document.body.classList.remove('following')
    $('#itinerary').hidden = true
  }
}
