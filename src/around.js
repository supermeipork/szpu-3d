import { asset } from './asset.js'
import { chapters } from './film.js'
import angles from './angles.json'
import { sphere } from './sphere.js'
import { tangents, lookControls } from './look.js'

const $ = (s) => document.querySelector(s)
const stops = chapters.map((stop, i) => {
  const key = stop.slug + (i % 4)
  return { ...stop, key, ...angles[key] }
})
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v))
const wrap = (v) => Math.atan2(Math.sin(v), Math.cos(v))
const poseOf = (s) => [s.yaw, s.pitch, 18 / 18.9]
const readPose = (stop, p) => {
  const v = p?.split(',').map(Number)
  if (
    v?.length !== 3 ||
    !v.every(Number.isFinite) ||
    Math.abs(v[0]) > Math.PI + 0.001 ||
    Math.abs(v[1]) > Math.PI / 2 + 0.001 ||
    v[2] < 0.24 ||
    v[2] > 1.15
  )
    return poseOf(stop)
  return v
}
const pad = (n) => String(n).padStart(2, '0')

export function makeAround(onExit) {
  const dialog = $('#lookaround')
  const surface = $('#aroundView')
  const message = $('#aroundMessage')
  const retry = $('#aroundRetry')
  let renderer,
    stop,
    slot,
    pitch,
    yaw,
    zoom,
    controller,
    notice,
    renderFrame,
    idle
  let tipShown = false,
    forceCPU = false
  function say(text, ms) {
    clearTimeout(notice)
    message.textContent = text
    message.hidden = !text
    if (ms)
      notice = setTimeout(() => {
        message.hidden = true
      }, ms)
  }
  function store() {
    if (!dialog.open || !stop) return
    const turn = [yaw, pitch, zoom].map((v) => v.toFixed(5))
    const hash = '#around=' + stop.key + '&look=' + turn.join(',')
    if (location.hash !== hash) history.replaceState(null, '', hash)
  }
  function draw(quick = false) {
    if (!renderer) return
    yaw = wrap(yaw)
    pitch = clamp(pitch, -Math.PI / 2, Math.PI / 2)
    zoom = clamp(zoom, 0.24, 1.15)
    cancelAnimationFrame(renderFrame)
    renderFrame = requestAnimationFrame(() => {
      renderer?.draw(yaw, pitch, zoom, quick)
      if (!quick) enhance()
    })
    clearTimeout(idle)
    if (quick)
      idle = setTimeout(() => {
        draw()
        store()
      }, 124)
  }
  function reset() {
    ;[yaw, pitch, zoom] = poseOf(stop)
    draw()
    store()
  }
  function failed() {
    if (!dialog.open || forceCPU) return
    forceCPU = true
    renderer.release()
    renderer = sphere(surface, failed, true)
    reload()
  }
  async function loadImage(key, variant, signal) {
    const path = asset('/around/' + key + variant + '.webp')
    const res = await fetch(path, { signal })
    if (!res.ok) throw Error(String(res.status))
    const blob = await res.blob()
    if (signal.aborted) return
    let img, url
    try {
      if (window.createImageBitmap) {
        try {
          img = await createImageBitmap(blob)
        } catch {}
      }
      if (!img) {
        const el = new Image()
        el.src = url = URL.createObjectURL(blob)
        await el.decode()
        img = el
      }
      if (signal.aborted) return
      if (variant === '-detail') {
        if (img.width * 3 !== 4 * img.height || img.width > renderer.limit)
          throw Error('正视图尺寸异常')
        renderer.uploadDetail(img, stop.yaw, stop.pitch)
        dialog.dataset.detail = 'ready'
        renderer.draw(yaw, pitch, zoom, false)
      } else {
        if (img.width !== 2 * img.height || img.width > renderer.limit)
          throw Error('全景尺寸异常')
        renderer.upload(img)
        draw()
      }
    } finally {
      img?.close?.()
      if (url) URL.revokeObjectURL(url)
    }
  }
  function enhance() {
    if (
      !renderer?.uploadDetail ||
      renderer.limit < 2560 ||
      dialog.dataset.phase !== 'ready' ||
      dialog.dataset.detail ||
      navigator.connection?.saveData ||
      (navigator.deviceMemory || 4) <= 2 ||
      (dialog.dataset.image === 'compact' && zoom > 0.72)
    )
      return
    const facing =
      Math.cos(yaw - stop.yaw) * Math.cos(pitch) * Math.cos(stop.pitch) +
      Math.sin(pitch) * Math.sin(stop.pitch)
    if (facing < 0.25) return
    const { signal } = controller
    dialog.dataset.detail = 'loading'
    loadImage(stop.key, '-detail', signal).catch(() => {
      // The full panorama already supports interaction even when this
      // optional image is unavailable or fails the graphics memory check.
      if (!signal.aborted) dialog.dataset.detail = 'fallback'
    })
  }
  async function reload() {
    controller?.abort()
    controller = new AbortController()
    const { signal } = controller,
      key = stop.key
    dialog.dataset.phase = 'loading'
    delete dialog.dataset.detail
    dialog.dataset.device = renderer.device
    retry.hidden = true
    dialog.setAttribute('aria-busy', 'true')
    surface.style.visibility = 'hidden'
    say('正在载入' + stop.short + '全景')
    const compact =
      renderer.limit < 6144 ||
      navigator.connection?.saveData ||
      (Math.min(innerWidth, innerHeight) < 560 &&
        (navigator.deviceMemory || 4) <= 4)
    const sizes = compact ? ['-quick', '-compact'] : ['-quick', '', '-compact']
    let seen = false
    for (const variant of sizes) {
      try {
        await loadImage(key, variant, signal)
        if (signal.aborted) return
        surface.style.visibility = ''
        dialog.dataset.phase = variant === '-quick' ? 'preview' : 'ready'
        dialog.dataset.image = variant.slice(1) || 'full'
        if (!seen) {
          seen = true
          if (!tipShown) {
            tipShown = true
            say(
              matchMedia('(pointer: coarse)').matches
                ? '拖动环顾，双指缩放'
                : '拖动环顾，滚轮缩放',
              2100,
            )
          } else say('')
        }
        if (variant !== '-quick') break
      } catch {
        if (signal.aborted) return
      }
    }
    if (signal.aborted) return
    dialog.setAttribute('aria-busy', 'false')
    if (!seen) {
      dialog.dataset.phase = 'error'
      retry.hidden = false
      say('暂时无法载入这处全景')
    } else if (dialog.dataset.phase === 'preview') {
      say('当前显示预览，高清全景暂时无法载入', 3000)
    }
  }
  function show(index, look) {
    if (!dialog.open) {
      dialog.showModal()
      renderer = sphere(surface, failed, forceCPU)
    }
    slot = (index + stops.length) % stops.length
    stop = stops[slot]
    clearGesture()
    ;[yaw, pitch, zoom] = readPose(stop, look)
    $('#aroundTitle').textContent = stop.name
    $('#aroundNumber').textContent = pad(slot + 1) + ' / ' + pad(stops.length)
    for (const [id, offset] of [
      ['#aroundPrev', -1],
      ['#aroundNext', 1],
    ]) {
      const name = stops[(slot + offset + stops.length) % stops.length].name
      const text = (offset < 0 ? '上一处，' : '下一处，') + name
      $(id).title = text
      $(id).setAttribute('aria-label', text)
    }
    document.title = stop.name + ' · 360° 三维全景'
    store()
    reload()
  }
  function dismiss() {
    if (!dialog.open) return
    controller?.abort()
    clearTimeout(notice)
    clearTimeout(idle)
    cancelAnimationFrame(renderFrame)
    renderer?.release()
    renderer = null
    clearGesture()
    dialog.close()
    stop = null
  }
  function close(manual = false) {
    const target = stop
    if (!target) return
    const pose = [stop.x, stop.y, yaw, pitch, zoom, stop.z]
    const held =
      manual && ['ready', 'preview'].includes(dialog.dataset.phase)
        ? renderer?.still(yaw, pitch, zoom)
        : null
    dismiss()
    onExit(target, manual ? pose : null, held)
  }
  $('#aroundBack').onclick = () => close()
  $('#aroundWalk').onclick = () => close(true)
  $('#aroundReset').onclick = reset
  $('#aroundNext').onclick = () => show(slot + 1)
  $('#aroundPrev').onclick = () => show(slot - 1)
  retry.onclick = reload
  $('#aroundShare').onclick = async () => {
    store()
    try {
      await navigator.clipboard.writeText(location.href)
      say('全景视角链接已复制', 1900)
    } catch {
      window.prompt('复制全景视角链接', location.href)
    }
  }
  const clearGesture = lookControls(surface, {
    active: () => dialog.open,
    start: () => say(''),
    field: () => tangents(surface.clientWidth / surface.clientHeight, zoom),
    move: (x, y, scale) => {
      yaw += x
      pitch += y
      zoom *= scale
      draw(true)
    },
    end: () => {
      draw()
      store()
    },
    toggle: () => {
      zoom = zoom < 0.7 ? 18 / 18.9 : 0.488
      draw()
      store()
    },
  })
  dialog.addEventListener('cancel', (e) => {
    e.preventDefault()
    close()
  })
  document.addEventListener('keydown', (e) => {
    if (!dialog.open) return
    if (e.ctrlKey || e.metaKey || e.altKey) return
    const delta = zoom * (e.shiftKey ? 0.31 : 0.091)
    const actions = {
      ArrowUp: () => {
        pitch += delta
      },
      ArrowDown: () => {
        pitch -= delta
      },
      ArrowLeft: () => {
        yaw += delta
      },
      ArrowRight: () => {
        yaw -= delta
      },
      '+': () => {
        zoom *= 0.82
      },
      '=': () => {
        zoom *= 0.82
      },
      '-': () => {
        zoom *= 1.22
      },
      Home: reset,
      PageUp: () => show(slot - 1),
      PageDown: () => show(slot + 1),
      Escape: () => close(),
    }
    if (Object.hasOwn(actions, e.key)) {
      e.preventDefault()
      e.stopImmediatePropagation()
      actions[e.key]()
      if (dialog.open) {
        draw(e.repeat)
        store()
      }
    }
  })
  window.addEventListener('resize', () => {
    if (dialog.open) draw()
  })
  return {
    show,
    dismiss,
    get open() {
      return dialog.open
    },
    resolve: (key) => stops.findIndex((s) => s.key === key),
  }
}
