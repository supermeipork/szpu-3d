import { asset } from './asset.js'
import { icon } from './icons.js'
import plates from './plates.json'
import catalog from './catalog.json'

const $ = (s) => document.querySelector(s)
const clamp = (x, a, b) => Math.max(a, Math.min(b, x))
const slugs = Object.keys(plates)
const finite = (number, fallback) =>
  number != null && number !== '' && Number.isFinite(Number(number))
    ? Number(number)
    : fallback

// The projected photo viewer already carries the university JPEG inside
// each GLB. Read that exact byte range without creating a WebGL context.
async function original(item, signal) {
  const response = await fetch(asset('/survey/' + item.slug + '.glb'), {
    signal,
  })
  if (!response.ok) throw new Error('Photo ' + response.status)
  const file = await response.arrayBuffer()
  const header = new DataView(file)
  const size = header.getUint32(12, true)
  if (header.getUint32(0, true) !== 0x46546c67 || size + 28 > file.byteLength)
    throw new Error('Photo GLB')
  const spec = JSON.parse(
    new TextDecoder().decode(new Uint8Array(file, 20, size)),
  )
  const ref = spec.images[0],
    view = spec.bufferViews[ref.bufferView]
  const offset = 28 + size + (view.byteOffset || 0)
  if (
    ref.mimeType !== 'image/jpeg' ||
    view.buffer !== 0 ||
    offset + view.byteLength > file.byteLength
  )
    throw new Error('Photo record')
  return new Blob([new Uint8Array(file, offset, view.byteLength)], {
    type: ref.mimeType,
  })
}
function picture(url, kind) {
  const image = new Image()
  image.className = kind
  image.decoding = 'async'
  image.draggable = false
  image.alt = ''
  image.src = url
  return image.decode().then(() => image)
}

export function makePairs(onExit) {
  const dialog = $('#pair'),
    stage = $('#pairStage'),
    frame = $('#pairFrame'),
    images = $('#pairImages')
  const status = $('#pairStatus'),
    retry = $('#pairRetry')
  const contacts = new Map()
  const change = $('#pairChange')
  let stacked = false,
    slider,
    gap = 0,
    pane = 0
  const dividerHint = $('#pairHint').textContent
  let item, slot, call, pending, fade, start
  let cut = 0.5,
    zoom = 1,
    x = 0,
    y = 0,
    mode
  let width = 0,
    height = 0
  function say(message, duration) {
    clearTimeout(fade)
    status.hidden = !message
    status.textContent = message
    if (duration) fade = setTimeout(() => say(''), duration)
  }
  function store() {
    if (!dialog.open || !item) return
    const ratio = Math.round(cut * 1000)
    const position =
      zoom > 1 ? '&crop=' + [zoom, x, y].map((v) => v.toFixed(5)).join(',') : ''
    history.replaceState(
      null,
      '',
      '#match=' +
        item.slug +
        (!stacked && (slider || ratio !== 500) ? '&split=' + ratio : '') +
        position,
    )
  }
  function paintSplit() {
    if (stacked) {
      for (const attr of [
        'aria-valuemin',
        'aria-valuemax',
        'aria-valuenow',
        'aria-valuetext',
        'data-small-left',
        'data-small-right',
      ])
        frame.removeAttribute(attr)
      return
    }
    frame.style.setProperty('--cut', cut * 100 + '%')
    const pc = Math.round(cut * 100)
    frame.setAttribute('aria-valuenow', pc)
    frame.setAttribute(
      'aria-valuetext',
      '校方实景 ' + pc + '%，模型 ' + (100 - pc) + '%',
    )
    frame.toggleAttribute('data-small-left', cut * frame.clientWidth < 104)
    frame.toggleAttribute(
      'data-small-right',
      (1 - cut) * frame.clientWidth < 124,
    )
  }
  function layout() {
    if (!item || !dialog.open) return
    const w = stage.clientWidth,
      h = stage.clientHeight
    const allowStack = h > 0.95 * w && innerHeight > innerWidth
    const stack = allowStack && !slider
    if (
      change.hidden === allowStack ||
      stack !== stacked ||
      !frame.dataset.layout
    ) {
      stacked = stack
      change.hidden = !allowStack
      const label = stack ? '切换为左右拖动对照' : '切换为上下对照'
      change.setAttribute('aria-label', label)
      change.title = label
      change.innerHTML = icon(stack ? 'compare' : 'stacked')
      frame.dataset.layout = stack ? 'stack' : 'split'
      frame.setAttribute('role', stack ? 'group' : 'slider')
      frame.setAttribute(
        'aria-label',
        stack ? '校方照片与模型同步缩放' : '照片在画面中的占比',
      )
      $('#pairHint').textContent = stack
        ? '上方是校方实景，下方是三维模型。双指同步缩放，放大后可拖动画面。'
        : dividerHint
      if (!stack) {
        frame.setAttribute('aria-valuemin', 0)
        frame.setAttribute('aria-valuemax', 100)
      }
    }
    gap = stack ? 34 : 0
    const limit = stack ? (h - gap) / 2 : h
    const scale = Math.min(w / item.width, limit / item.height)
    if (!scale) return
    width = item.width * scale * zoom
    height = item.height * scale * zoom
    const cw = Math.min(w, width),
      ch = Math.min(limit, height)
    pane = ch
    frame.style.width = cw + 'px'
    frame.style.height = (stack ? 2 * ch + gap : ch) + 'px'
    frame.style.setProperty('--pane', ch + 'px')
    const maxX = Math.max(0, (1 - cw / width) * 0.5),
      maxY = Math.max(0, (1 - ch / height) * 0.5)
    x = clamp(x, -maxX, maxX)
    y = clamp(y, -maxY, maxY)
    images.style.setProperty('--iw', width + 'px')
    images.style.setProperty('--ih', height + 'px')
    images.style.setProperty('--ix', (cw - width) * 0.5 + x * width + 'px')
    images.style.setProperty('--iy', (ch - height) * 0.5 + y * height + 'px')
    frame.toggleAttribute('data-scaled', zoom > 1)
    $('#pairMinus').disabled = zoom <= 1
    $('#pairPlus').disabled = zoom >= 5
    $('#pairScale').textContent = Math.round(100 * zoom) + '%'
    paintSplit()
  }
  new ResizeObserver(layout).observe(stage)
  function grow(factor, cx, cy) {
    if (!width || !height) return
    const next = clamp(zoom * factor, 1, 5)
    if (cx !== undefined) {
      const b = stage.getBoundingClientRect()
      x += ((cx - b.left - b.width / 2) * (zoom / next - 1)) / width
      const offset = cy - b.top - b.height / 2
      const local = stacked
        ? offset - (Math.sign(offset) * (pane + gap)) / 2
        : offset
      y += (local * (zoom / next - 1)) / height
    }
    zoom = next
    layout()
  }
  function reset() {
    x = y = 0
    zoom = 1
    cut = 0.5
    layout()
    store()
  }
  async function load() {
    pending?.abort()
    const req = (pending = new AbortController())
    const record = item
    dialog.dataset.phase = 'loading'
    images.replaceChildren()
    retry.hidden = true
    say('正在载入实景和模型')
    let imageURL
    try {
      const [photo, model] = await Promise.all([
        (async () => {
          try {
            const photoBlob = await original(record, req.signal)
            if (req.signal.aborted) return
            imageURL = URL.createObjectURL(photoBlob)
            const im = await picture(imageURL, 'pairPhoto')
            if (
              im.naturalWidth !== record.width ||
              im.naturalHeight !== record.height
            )
              throw new Error('Photo size')
            return im
          } catch (e) {
            if (req.signal.aborted) throw e
            return picture(
              asset('/gallery/' + record.slug + '-preview.webp'),
              'pairPhoto',
            )
          }
        })(),
        picture(asset('/pairs/' + record.slug + '.webp'), 'pairModel'),
      ])
      if (req.signal.aborted) return
      if (
        model.naturalWidth !== record.width ||
        model.naturalHeight !== record.height
      )
        throw new Error('Model size')
      const clip = document.createElement('div')
      clip.className = 'pairClip'
      clip.append(photo)
      const right = document.createElement('div')
      right.className = 'pairRight'
      right.append(model)
      images.replaceChildren(right, clip)
      dialog.dataset.phase = 'ready'
      say('')
      layout()
    } catch (e) {
      if (req.signal.aborted) return
      req.abort()
      dialog.dataset.phase = 'failed'
      say('暂时无法载入对照画面')
      retry.hidden = false
    } finally {
      if (imageURL) URL.revokeObjectURL(imageURL)
    }
  }
  function show(i, params) {
    slot = (i + slugs.length) % slugs.length
    if (params || !dialog.open) slider = params?.has('split') || false
    const slug = slugs[slot]
    item = catalog.find((record) => record.slug === slug)
    cut = clamp(finite(params?.get('split'), 500) / 1000, 0, 1)
    const crop = params?.get('crop')?.split(',')
    zoom = clamp(finite(crop?.[0], 1), 1, 5)
    x = finite(crop?.[1], 0)
    y = finite(crop?.[2], 0)
    contacts.clear()
    $('#pairIndex').textContent =
      String(slot + 1).padStart(2, '0') +
      ' / ' +
      String(slugs.length).padStart(2, '0')
    $('#pairTitle').textContent = item.name
    document.title = item.name + ' · 实景与模型对照'
    $('#pairNote').textContent = plates[slug].detail
    $('#pairAuthor').textContent =
      (item.artist === '深圳职业技术大学' ? '来源' : '摄影') +
      ' · ' +
      item.artist
    $('#pairAuthor').href = item.source
    $('#pairAuthor').setAttribute(
      'aria-label',
      item.name + '，' + item.artist + '，在新窗口查看照片来源',
    )
    if (!dialog.open) dialog.showModal()
    layout()
    store()
    load()
  }
  function dismiss() {
    if (!dialog.open) return
    pending?.abort()
    clearTimeout(fade)
    clearTimeout(call)
    contacts.clear()
    images.replaceChildren()
    dialog.close()
    item = null
  }
  function close(explore = false) {
    const i = catalog.indexOf(item)
    dismiss()
    if (i !== -1) onExit(i, explore)
  }
  $('#pairBack').onclick = () => close()
  $('#pairExplore').onclick = () => close(true)
  $('#pairPrev').onclick = () => show(slot - 1)
  $('#pairNext').onclick = () => show(slot + 1)
  $('#pairPlus').onclick = () => {
    grow(1.5)
    store()
  }
  $('#pairMinus').onclick = () => {
    grow(1 / 1.5)
    store()
  }
  $('#pairScale').onclick = reset
  change.onclick = () => {
    slider = stacked
    reset()
  }
  $('#pairShare').onclick = async () => {
    store()
    const link = location.href
    try {
      await navigator.clipboard.writeText(link)
      if (dialog.open && dialog.dataset.phase === 'ready')
        say('对照链接已复制', 1600)
    } catch {
      window.prompt('复制对照链接', link)
    }
  }
  retry.onclick = load
  function point() {
    const [a, b] = contacts.values()
    if (!a) return
    return b
      ? {
          x: (a.x + b.x) / 2,
          y: (a.y + b.y) / 2,
          gap: Math.max(5, Math.hypot(a.x - b.x, a.y - b.y)),
        }
      : a
  }
  function adjust(p) {
    const b = frame.getBoundingClientRect()
    cut = clamp((p.x - b.left) / b.width, 0, 1)
    paintSplit()
  }
  frame.onpointerdown = (e) => {
    if (
      e.button !== 0 ||
      contacts.size >= 2 ||
      dialog.dataset.phase !== 'ready'
    )
      return
    frame.setPointerCapture(e.pointerId)
    contacts.set(e.pointerId, { x: e.clientX, y: e.clientY })
    start = point()
    const b = frame.getBoundingClientRect()
    mode =
      contacts.size === 2 || stacked
        ? 'pan'
        : zoom > 1 && Math.abs(e.clientX - b.left - cut * b.width) > 32
          ? 'pan'
          : 'divide'
    if (mode === 'divide' && Math.abs(e.clientX - b.left - cut * b.width) > 22)
      adjust(start)
  }
  frame.onpointermove = (e) => {
    if (!contacts.has(e.pointerId) || !start) return
    contacts.set(e.pointerId, { x: e.clientX, y: e.clientY })
    const end = point()
    if (mode === 'divide') adjust(end)
    else {
      if (start.gap && end.gap) grow(end.gap / start.gap, start.x, start.y)
      x += (end.x - start.x) / width
      y += (end.y - start.y) / height
      layout()
    }
    start = end
  }
  function release(e) {
    if (!contacts.delete(e.pointerId)) return
    start = point()
    if (!start) store()
  }
  for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture'])
    frame.addEventListener(ev, release)
  frame.addEventListener(
    'wheel',
    (e) => {
      e.preventDefault()
      grow(
        Math.exp(clamp(-e.deltaY * (e.deltaMode ? 0.04 : 0.002), -0.45, 0.45)),
        e.clientX,
        e.clientY,
      )
      clearTimeout(call)
      call = setTimeout(store, 150)
    },
    { passive: false },
  )
  frame.ondblclick = (e) => {
    if (zoom > 1) grow(1 / zoom)
    else grow(2.1, e.clientX, e.clientY)
    store()
  }
  dialog.oncancel = (e) => {
    e.preventDefault()
    close()
  }
  dialog.addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return
    if (stacked && ['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(e.key)) {
      slider = true
      layout()
    }
    switch (e.key) {
      case 'ArrowLeft':
        cut = Math.max(0, cut - (e.shiftKey ? 0.1 : 0.02))
        break
      case 'ArrowRight':
        cut = Math.min(1, cut + (e.shiftKey ? 0.1 : 0.02))
        break
      case 'Home':
        cut = 0
        break
      case 'End':
        cut = 1
        break
      case 'PageUp':
        show(slot - 1)
        break
      case 'PageDown':
        show(slot + 1)
        break
      case 'ArrowUp':
      case '+':
      case '=':
        grow(1.25)
        break
      case 'ArrowDown':
      case '-':
        grow(0.8)
        break
      case '0':
        reset()
        break
      default:
        return
    }
    e.preventDefault()
    paintSplit()
    store()
  })
  return {
    resolve: (k) => slugs.indexOf(k),
    show,
    dismiss,
    get open() {
      return dialog.open
    },
  }
}
