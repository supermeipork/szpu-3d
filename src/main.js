import { asset } from './asset.js'
import { makeAround } from './around.js'
import { makePairs } from './pairs.js'
import { fillPanoramas, panoramaAt } from './official.js'
import { campusPlan } from './plan.js'
import { Walk } from './ground.js'
import { cities, viewsFor } from './views.js'
import { icon } from './icons.js'
import survey from './catalog.json'
import { approaches } from './routes.js'
import { Follow } from './follow.js'
import { WalkFilm, chapters, chapterOf } from './film.js'

const $ = (s) => document.querySelector(s)
const all = (s) => Array.from(document.querySelectorAll(s))
const reduced = matchMedia('(prefers-reduced-motion:reduce)').matches
const body = document.body
const compactOverview = $('#compactOverview')
const overviewMedia = compactOverview.media
function changePoster(src) {
  const poster = $('#poster')
  const media = src === asset('/photos/east0.webp') ? overviewMedia : 'not all'
  if (poster.getAttribute('src') !== src) poster.src = src
  if (compactOverview.media !== media) compactOverview.media = media
}
// Mobile WebKit can expand to the full screen height without firing resize
// or recomputing its CSS viewport. Keep normal resizing entirely relative.
if ('ontouchstart' in window && window.visualViewport) {
  const root = document.documentElement
  let height = innerHeight
  function fitTouchScreen() {
    height = innerHeight
    if (Math.abs(root.clientHeight - height) > 1 && visualViewport.scale === 1)
      root.style.setProperty('--visible-height', height + 'px')
    else root.style.removeProperty('--visible-height')
  }
  window.addEventListener('resize', fitTouchScreen, { capture: true })
  window.addEventListener('pageshow', fitTouchScreen)
  // A silent height change must also resize the WebGL canvas and its camera.
  const watchHeight = () => {
    if (height !== innerHeight) window.dispatchEvent(new Event('resize'))
    requestAnimationFrame(watchHeight)
  }
  requestAnimationFrame(watchHeight)
}
const actions = ['白天', '黄昏', '夜晚']
const param = () => new URLSearchParams(location.hash.slice(1))
const campusOf = (p) =>
  Object.hasOwn(cities, p.get('park')) ? p.get('park') : 'east'
const range = (v, n) => (Number.isInteger(+v) && v >= 0 && v < n ? +v : 0)
function anchor(p) {
  const values = p.get('at')?.split(',').map(Number)
  if (
    values?.length !== 4 ||
    !values.every(Number.isFinite) ||
    Math.abs(values[2]) > 7
  )
    return null
  const zoom = Number(p.get('zoom'))
  if (zoom >= 0.24 && zoom <= 1.15) values.push(zoom)
  return values
}
// Share arbitrary aerial views in the Blender frame, with the vertical axis last.
function panorama(p) {
  if (p.get('mode') === 'walk') return null
  const pose = p.get('camera')?.split(',').map(Number)
  if (pose?.length !== 6 || !pose.every(Number.isFinite)) return null
  const [x, y, z, tx, ty, tz] = pose
  const radius = Math.hypot(x - tx, y - ty, z - tz)
  if (
    radius < 8.95 ||
    radius > 1380.1 ||
    Math.abs(tx) > 635 ||
    ty < -505 ||
    ty > 635 ||
    tz < 0 ||
    tz > 120 ||
    z < 1 ||
    z > 1590 ||
    (tz - z) / radius > 0.745
  )
    return null
  const vertical = Number(p.get('fov'))
  const fov = vertical >= 16 && vertical <= 96 ? vertical : null
  return { eye: [x, y, z], aim: [tx, ty, tz], fov }
}
let sharedView = panorama(param())
const map = campusPlan({
  jump,
  update: hud,
  go(x, y) {
    const heading = walking
      ? world.walk.yaw
      : world.controls.getAzimuthalAngle()
    startWalk([x, y, heading, 0.052])
  },
})
let entry = anchor(param()),
  custom = false,
  walkRequest = 0
let key = campusOf(param()),
  views = viewsFor(key),
  active = range(param().get('view'), views.length),
  light = range(param().get('time'), 3)
let walking = false,
  walkIntent = param().get('mode') === 'walk'
let world,
  showPins = true,
  pinList = [],
  tourTimer,
  toastTimer,
  running = false,
  loading = true,
  staticMode = false,
  token = 0
let cameraMode = false,
  index = 0,
  photoview,
  phototimer,
  routeIntent,
  loadedKey,
  film = false,
  chapter = -1
const pad = (n) => String(n).padStart(2, '0')
function setNumber(n, total) {
  $('#currentNo').textContent = pad(n + 1)
  $('#totalNo').textContent = pad(total)
}
const follow = new Follow(
  () => url(),
  () => {
    custom = true
    $('#title').textContent = '自由行走'
    $('#details').hidden = true
    document.title = '自由行走 · 西丽湖园区'
    all('.view')[active]?.setAttribute('aria-current', 'false')
    url(true)
  },
  jump,
)
const pairs = makePairs((slot, explore) => {
  if (explore) {
    sharedView = routeIntent = entry = null
    light = 0
    walkIntent = false
    switchPark('east', survey[slot].view, survey[slot])
  } else if (cameraMode && slot === index) {
    document.title = survey[slot].name + ' · 深圳职业技术大学实景'
    url(true)
    $('#comparePhoto').focus({ preventScroll: true })
  } else showPhoto(slot)
})
function openPairs(slot, params) {
  if (slot < 0) return
  if ($('#guide').open) $('#guide').close()
  if (body.hasAttribute('data-entire')) fit(false)
  stopTour()
  follow.pause()
  showDescription(false)
  chooseMenu(false)
  map.close()
  pairs.show(slot, params)
}
$('#comparePhoto').onclick = () => {
  if (cameraMode) openPairs(pairs.resolve(survey[index].slug))
}
let priorChapter
const around = makeAround((stop, point, held) => {
  if (point && !staticMode) {
    routeIntent = sharedView = null
    walkIntent = true
    entry = point
    light = 0
    switchPark('east', approaches[stop.slug].id, null, held)
    return
  }
  if (film && follow.route?.key === stop.slug) {
    if (priorChapter !== chapterOf(stop.slug, stop.progress)) {
      follow.pause()
      follow.frame(stop.progress)
      follow.player.seek(stop.progress)
    }
    document.title = approaches[stop.slug].label + ' · 西丽湖园区'
    url(true)
    $('#openAround').focus({ preventScroll: true })
  } else {
    openRoute(stop.slug, stop.progress, true)
  }
})
function openAround(index, look, fromRoute = false) {
  priorChapter = fromRoute ? chapter : -1
  if ($('#guide').open) $('#guide').close()
  if (body.hasAttribute('data-entire')) fit(false)
  stopTour()
  follow.pause()
  showDescription(false)
  chooseMenu(false)
  map.close()
  $('#aroundWalk').hidden = staticMode
  around.show(index, look)
}
$('#openAround').onclick = () => {
  if (film && chapter >= 0) openAround(chapter, undefined, true)
}
function url(withPosition = false) {
  if (around.open || pairs.open) return
  if (film && follow.route) {
    history.replaceState(
      null,
      '',
      '#park=east&view=' +
        active +
        '&mode=walk&route=' +
        follow.route.key +
        (withPosition || !follow.playing
          ? '&progress=' + follow.t.toFixed(5)
          : ''),
    )
    return
  }
  if (cameraMode) {
    const frame =
      withPosition && photoview?.station === survey[index]
        ? '&frame=' + photoview.parameters()
        : ''
    history.replaceState(null, '', '#photo=' + survey[index].slug + frame)
    return
  }
  let hash =
    '#park=' +
    key +
    '&view=' +
    active +
    (light ? '&time=' + light : '') +
    (walking ? '&mode=walk' : '')
  if (
    !walking &&
    !staticMode &&
    !loading &&
    world?.framed?.reference &&
    world.framed.id === active &&
    key === 'east'
  ) {
    hash += '&aligned=' + world.framed.reference.slug
  }
  if (follow.route && walking) {
    hash += '&route=' + follow.route.key + '&live=1'
    if (withPosition || !follow.playing)
      hash += '&progress=' + follow.t.toFixed(5)
  } else if (routeIntent) hash += '&route=' + routeIntent.key
  if (walking && !follow.route && (custom || withPosition)) {
    const { x, y, yaw, pitch } = world.walk
    hash +=
      '&at=' +
      [
        x.toFixed(2),
        y.toFixed(2),
        Math.atan2(Math.sin(yaw), Math.cos(yaw)).toFixed(4),
        pitch.toFixed(4),
      ].join(',')
    if (world.walk.zoom) hash += '&zoom=' + world.walk.zoom.toFixed(5)
  }
  if (
    withPosition &&
    !walking &&
    !loading &&
    !staticMode &&
    world &&
    !world.framed
  ) {
    const { position: a } = world.camera,
      b = world.controls.target
    hash +=
      '&camera=' +
      [a.x, -a.z, a.y, b.x, -b.z, b.y].map((v) => v.toFixed(2)).join(',') +
      '&fov=' +
      world.camera.fov.toFixed(4)
  }
  history.replaceState(null, '', hash)
}
function setIcon(button, id, label) {
  button.innerHTML = icon(id)
  if (label) {
    button.setAttribute('aria-label', label)
    button.title = label
  }
}
for (const el of all('[data-icon]'))
  setIcon(el, el.dataset.icon, el.getAttribute('aria-label'))
$('#locationIcon').innerHTML = icon('pin')
$('#externalIcon').innerHTML = icon('external')
fillPanoramas()
const hours = ['sun', 'sunset', 'moon']
$('#lights').innerHTML = hours
  .map(
    (ic, i) =>
      '<button aria-label="' +
      actions[i] +
      '" title="' +
      actions[i] +
      '">' +
      icon(ic) +
      '<span>' +
      actions[i] +
      '</span></button>',
  )
  .join('')
function setLight(i) {
  light = i
  url()
  all('#lights button').forEach((el, j) =>
    el.setAttribute('aria-pressed', i === j),
  )
  if (world && !staticMode) world.light(i)
}
all('#lights button').forEach((el, i) => (el.onclick = () => setLight(i)))
function toast(t) {
  clearTimeout(toastTimer)
  $('#status').textContent = t
  $('#status').hidden = false
  toastTimer = setTimeout(() => ($('#status').hidden = true), 2600)
}
function chooseMenu(open) {
  if (open) {
    map.close()
    follow.pause()
  }
  $('#campus').setAttribute('aria-expanded', open)
  $('#campuses').hidden = !open
}
$('#campus').onclick = () => chooseMenu($('#campuses').hidden)
document.addEventListener('pointerdown', (e) => {
  if (map.visible && !e.target.closest('#orientation,#mapToggle,#share'))
    map.close()
  if (!e.target.closest('.chooser')) chooseMenu(false)
  if (!e.target.closest('.readout')) showDescription(false)
})
function showDescription(visible) {
  if (visible) {
    map.close()
    stopTour()
    follow.pause()
    $('#description').scrollTop = 0
  }
  $('#description').hidden = !visible
  $('#details').setAttribute('aria-expanded', visible)
}
$('#details').onclick = () => showDescription($('#description').hidden)
$('#info').onclick = () => {
  stopTour()
  follow.pause()
  $('#guide').showModal()
}
$('#guide .close').onclick = () => $('#guide').close()
$('#guide').addEventListener('click', (e) => {
  if (e.target === $('#guide') && !e.target.closest('p,h2,h3')) {
    const b = e.target.getBoundingClientRect()
    if (
      e.clientX < b.left ||
      e.clientX > b.right ||
      e.clientY < b.top ||
      e.clientY > b.bottom
    )
      e.target.close()
  }
})
$('#guide')
  .querySelectorAll('a:not([download])')
  .forEach((a) => {
    a.target = '_blank'
    a.rel = 'noopener'
  })
$('#full').hidden = !document.fullscreenEnabled
$('#full').onclick = async () => {
  try {
    await (document.fullscreenElement
      ? document.exitFullscreen()
      : document.documentElement.requestFullscreen())
  } catch {
    toast('当前浏览器无法进入全屏')
  }
}
document.addEventListener('fullscreenchange', () =>
  setIcon(
    $('#full'),
    document.fullscreenElement ? 'shrink' : 'full',
    document.fullscreenElement ? '退出全屏' : '全屏浏览',
  ),
)
$('#share').onclick = async () => {
  url(true)
  try {
    await navigator.clipboard.writeText(location.href)
    toast(walking || film ? '步行位置链接已复制' : '视角链接已复制')
  } catch {
    window.prompt('复制当前地标的链接', location.href)
  }
}
function paintMenu() {
  $('#campus').innerHTML = cities[key].name + icon('down')
  $('#campus').setAttribute('aria-label', '切换园区，当前为' + cities[key].name)
  $('#campuses').replaceChildren()
  for (const [id, park] of Object.entries(cities)) {
    const b = document.createElement('button')
    b.innerHTML = park.name + (id === key ? icon('check') : '')
    b.setAttribute('aria-current', id === key)
    b.onclick = () => {
      chooseMenu(false)
      $('#campus').focus({ preventScroll: true })
      if (id !== key || cameraMode || film) {
        sharedView = null
        walkIntent = false
        routeIntent = entry = null
        switchPark(id)
      }
    }
    $('#campuses').append(b)
  }
  $('#address').textContent = cities[key].addr
  $('#strip').replaceChildren()
  $('#pins').replaceChildren()
  pinList = []
  for (const [slot, v] of (film
    ? chapters
    : cameraMode
      ? survey
      : views
  ).entries()) {
    const button = document.createElement('button')
    button.className = 'view'
    button.setAttribute(
      'aria-label',
      cameraMode || film ? v.name : v.id ? v.title : '园区全景',
    )
    button.innerHTML =
      '<img loading="' +
      (slot < 7 ? 'eager' : 'lazy') +
      '" src="' +
      asset(
        film
          ? '/paths/' + v.slug + (slot % 4) + '.webp'
          : cameraMode
            ? '/gallery/' + v.slug + '-thumb.webp'
            : '/thumbs/' + key + v.id + '.webp',
      ) +
      '" alt=""><span>' +
      v.short +
      '</span>'
    button.onclick = () => jump(slot)
    $('#strip').append(button)
    if (v.pin) {
      const label = document.createElement('button')
      label.textContent = v.short
      label.className = 'pin'
      label.title = '前往' + v.title
      label.onclick = () => jump(v.id)
      $('#pins').append(label)
      pinList.push({ v, label })
    }
  }
  $('#strip').scrollLeft = 0
}
function highlight(first = false) {
  const v = views[active]
  setNumber(active, views.length)
  document.title = v.title + ' · 深圳职业技术大学三维校园'
  $('#title').textContent = v.title
  $('#caption').textContent = v.caption
  const schoolPages = {
    1: '1423/23095',
    2: '1422/23035',
    3: '1421/23018',
    4: '1422/23034',
    5: '1421/23104',
    7: '1422/23031',
    9: '1422/23033',
    11: '1422/23033',
    12: '1421/23008',
    13: '1423/23094',
    14: '1421/23018',
    16: '1422/23035',
    18: '1421/23017',
    19: '1421/23018',
    20: '1422/23031',
    21: '1422/23032',
    22: '1424/23096',
    23: '1422/23032',
    24: '1422/23031',
    25: '1422/23031',
    26: '1422/23032',
    27: '1422/23031',
  }
  const section =
    (key === 'east' && schoolPages[active]) ||
    { east: '1010/20913', west: '1010/20912', north: '1010/20914' }[key]
  panoramaAt(key, active)
  $('#aboutSite').href = 'https://www.szpu.edu.cn/info/' + section + '.htm'
  $('#aboutSite span').textContent = section.startsWith('1010')
    ? '查看校方实景相册'
    : '查看校方介绍'
  if (!running) showDescription(false)
  markButton(active, first)
  if (staticMode || loading)
    changePoster(asset('/photos/' + key + active + '.webp'))
  url()
}
function markButton(slot, first) {
  const buttons = all('.view')
  buttons.forEach((b, i) => b.setAttribute('aria-current', i === slot))
  const strip = $('#strip'),
    b = buttons[slot]
  const left = b.offsetLeft - strip.offsetLeft
  if (
    first ||
    left < strip.scrollLeft ||
    left + b.offsetWidth > strip.scrollLeft + strip.clientWidth
  ) {
    strip.scrollTo({
      left: left + b.offsetWidth / 2 - strip.clientWidth / 2,
      behavior: reduced || first ? 'instant' : 'smooth',
    })
  }
}
function endWalk(reset = true) {
  follow.off()
  ++walkRequest
  if (!walking) return
  walking = false
  custom = false
  all('.view')[active].setAttribute('aria-current', 'true')
  document.title = views[active].title + ' · 深圳职业技术大学三维校园'
  $('#title').textContent = views[active].title
  $('#details').hidden = false
  $('#walk').setAttribute('aria-label', '切换到地面视角')
  $('#status').hidden = true
  world.walk.exit()
  $('#walk').setAttribute('aria-pressed', 'false')
  $('#stick').hidden = $('#fly').hidden = true
  body.classList.remove('walking')
  if (reset) world.goto(views[active], 0)
  url()
}
async function startWalk(point = null) {
  if (cameraMode) return
  if (walking && point) follow.off()
  if (staticMode || loading || !world) return
  if (walking && !point) {
    endWalk()
    return
  }
  const request = ++walkRequest
  stopTour()
  showDescription(false)
  const expected = key
  try {
    if (world.walk.key !== key)
      await world.walk.load(
        key,
        () => request === walkRequest && key === expected && !staticMode,
      )
    if (request !== walkRequest || expected !== key || loading || staticMode)
      return
    if (point && !world.walk.findSpot(point[0], point[1])) {
      toast('此处无法落脚，请选择附近的道路或空地')
      return
    }
    custom = Boolean(point)
    if (custom) {
      map.close()
      all('.view')[active].setAttribute('aria-current', 'false')
      document.title = '自由行走 · ' + cities[key].name + ' · 深圳职业技术大学'
      $('#title').textContent = '自由行走'
      $('#details').hidden = true
    }
    world.walk.enter(active, point)
    walking = true
    $('#walk').setAttribute('aria-label', '返回航拍')
    body.classList.add('walking')
    $('#stick').hidden = $('#fly').hidden = false
    $('#walk').setAttribute('aria-pressed', 'true')
    url()
    if (routeIntent) {
      const { key: k, progress, paused } = routeIntent
      routeIntent = null
      follow.start(k, world.walk, progress, paused)
    } else if (!custom) toast('拖动环顾四周，用摇杆或方向键行走')
  } catch {
    toast('地面视角加载失败，请重试')
  }
}
$('#walk').onclick = () => startWalk()
$('#fly').onclick = () => endWalk()
function jump(id, manual = true, duration = 1570) {
  if (film) {
    skipTo(id)
    return
  }
  if (cameraMode) {
    showPhoto(id, !manual)
    return
  }
  if (loading) entry = null
  follow.off()
  routeIntent = null
  map.close()
  sharedView = null
  if (manual) stopTour()
  ++walkRequest
  custom = false
  $('#details').hidden = false
  active = (id + views.length) % views.length
  highlight()
  if (!loading && !staticMode) {
    if (walking) world.walk.enter(active)
    else world.goto(views[active], duration)
  }
}
function labelPins() {
  const pins = $('#pins')
  if (
    cameraMode ||
    film ||
    walking ||
    !showPins ||
    running ||
    staticMode ||
    loading
  ) {
    pins.hidden = true
    return
  }
  pins.hidden = false
  const boxes = []
  const mobile = innerWidth <= 760
  const dist = world.controls.getDistance()
  const max = mobile ? 4 : innerWidth < 1080 ? 6 : 8
  const gap = mobile ? 11 : 18
  const order =
    key === 'east' ? [2, 3, 8, 4, 7, 5, 1, 9, 6, 10, 11, 12, 13, 14] : []
  const sorted = pinList
    .slice()
    .sort((a, b) => order.indexOf(a.v.id) - order.indexOf(b.v.id))
  for (const { label, v } of sorted) {
    const [x, y, z] = world.project(v.pin)
    const w = label.offsetWidth * 0.5,
      h = label.offsetHeight
    const top = y - h - 19
    const visible =
      z > 0 &&
      z < 1 &&
      dist > 116 &&
      v.id !== active &&
      boxes.length < max &&
      x > w + 16 &&
      x < innerWidth - w - 18 &&
      top > (mobile ? 113 : 96) &&
      y < innerHeight - (mobile ? 163 : 150) &&
      !(x < 325 && y > innerHeight - 230) &&
      !(x > innerWidth - (mobile ? 78 : 115) && y > innerHeight - 475) &&
      !boxes.some(
        ([u, t, s]) =>
          Math.abs(u - x) < s + w + gap && Math.abs(top - t) < h + 23,
      )
    label.setAttribute('aria-hidden', !visible)
    label.tabIndex = visible ? 0 : -1
    if (!visible) continue
    label.style.transform =
      'translate(' + Math.round(x - w) + 'px,' + Math.round(top) + 'px)'
    boxes.push([x, top, w])
  }
}
function hud() {
  map.paint(key, views, active, world, cities[key].north)
  const theta = walking ? world.walk.yaw : world.controls.getAzimuthalAngle()
  $('#compass svg').style.transform =
    'rotate(' + (cities[key].north + (theta * 180) / Math.PI) + 'deg)'
  labelPins()
}
function animate(now) {
  if (
    !around.open &&
    !pairs.open &&
    !cameraMode &&
    !film &&
    !staticMode &&
    !loading &&
    world?.update(now)
  )
    hud()
  requestAnimationFrame(animate)
}
function tourLabel() {
  $('#tour').innerHTML =
    icon(running ? 'pause' : 'play') +
    (running ? '暂停漫游' : cameraMode ? '自动导览' : '自动漫游')
  $('#tour').setAttribute('aria-pressed', running)
}
function stopTour() {
  if (!running) return
  running = false
  clearTimeout(tourTimer)
  clearTimeout(phototimer)
  if (world) world.flight = null
  tourLabel()
  if (world && !staticMode) labelPins()
}
function stepTour() {
  if (!running) return
  if (cameraMode) {
    jump(index + 1, false)
    return
  }
  jump(active + 1, false, 2460)
  if (active === 0) {
    tourTimer = setTimeout(stopTour, 3200)
    return
  }
  tourTimer = setTimeout(stepTour, staticMode || reduced ? 4200 : 6800)
}
$('#tour').onclick = () => {
  if (running) {
    stopTour()
    return
  }
  if (loading) return
  map.close()
  endWalk()
  running = true
  tourLabel()
  labelPins()
  stepTour()
}
$('#strip').addEventListener(
  'wheel',
  (e) => {
    if (Math.abs(e.deltaY) > Math.abs(e.deltaX)) {
      e.preventDefault()
      $('#strip').scrollLeft += e.deltaY
    }
  },
  { passive: false },
)
$('#prev').onclick = () =>
  jump((film ? chapter : cameraMode ? index : active) - 1)
$('#next').onclick = () =>
  jump((film ? chapter : cameraMode ? index : active) + 1)
$('#home').onclick = () => jump(0)
$('#label').onclick = () => {
  showPins = !showPins
  setIcon(
    $('#label'),
    showPins ? 'label' : 'off',
    showPins ? '隐藏地标' : '显示地标',
  )
  $('#label').setAttribute('aria-pressed', showPins)
  labelPins()
}
function zoom(scale) {
  if (film) return
  if (cameraMode) {
    stopTour()
    photoview?.magnify(1 / scale)
    return
  }
  if (!world || staticMode || loading) return
  world.stop()
  const c = world.controls
  const start = world.camera.position.clone(),
    focus = c.target.clone()
  const eye = start.clone().sub(focus).multiplyScalar(scale).add(focus)
  world.flight = {
    start,
    focus,
    eye,
    target: focus,
    since: performance.now(),
    duration: reduced ? 1 : 350,
    linear: true,
  }
}
$('#minus').onclick = () => zoom(1.35)
$('#plus').onclick = () => zoom(0.72)
$('#compass').onclick = () => {
  follow.pause()
  if (walking) {
    world.walk.yaw = (-cities[key].north * Math.PI) / 180
    world.walk.pose()
    return
  }
  world.stop()
  const c = world.controls
  c.rotateLeft(c.getAzimuthalAngle() + (cities[key].north * Math.PI) / 180)
  c.update()
}
document.addEventListener('keydown', (e) => {
  if (
    e.metaKey ||
    e.altKey ||
    e.ctrlKey ||
    $('#guide').open ||
    around.open ||
    pairs.open
  )
    return
  if (e.target.type === 'range' && e.key !== 'Escape') return
  if (film && ['KeyW', 'KeyA', 'KeyS', 'KeyD'].includes(e.code)) {
    follow.detach()
    return
  }
  if (e.code === 'Space' && follow.route && !e.target.closest('button,input')) {
    e.preventDefault()
    follow.toggle()
    return
  }
  if (e.key === 'Escape') {
    if (body.hasAttribute('data-entire')) {
      fit(false)
      return
    }
    if (film) {
      $('#showPhoto').click()
      return
    }
    if (map.visible) {
      map.close(true)
      return
    }
    endWalk()
    chooseMenu(false)
    showDescription(false)
    stopTour()
    return
  }
  if (!$('#campuses').hidden) return
  if (walking) {
    if (e.key === 'Home' || ['+', '=', '-'].includes(e.key)) {
      e.preventDefault()
      if (e.key === 'Home') world.walk.setZoom(null)
      else world.walk.magnify(e.key === '-' ? 1.22 : 0.82)
    }
    return
  }
  const cmd = {
    ArrowRight: () => jump((film ? chapter : cameraMode ? index : active) + 1),
    ArrowLeft: () => jump((film ? chapter : cameraMode ? index : active) - 1),
    Home: () => jump(0),
    '+': () => zoom(0.72),
    '=': () => zoom(0.72),
    '-': () => zoom(1.35),
  }
  if (Object.hasOwn(cmd, e.key)) {
    e.preventDefault()
    cmd[e.key]()
  }
})
function fallback() {
  if (film) {
    staticMode = true
    return
  }
  map.close()
  endWalk(false)
  stopTour()
  staticMode = true
  routeIntent = null
  if (cameraMode) return
  loading = false
  body.className = 'fallback'
  changePoster(asset('/photos/' + key + active + '.webp'))
  $('#fallback').hidden = false
  $('#tour').disabled = false
  body.dataset.ready = 'true'
}
$('#retry').onclick = () => location.reload()
function progress(p) {
  $('#loader i').style.width = Math.max(4, Math.round(100 * p)) + '%'
  $('#progress').textContent =
    p < 0.93 ? '正在载入三维校园　' + Math.round(100 * p) + '%' : '正在渲染校园'
}
async function switchPark(id, initial = 0, reference = null, heldView = null) {
  const held =
    heldView || (film && entry && walkIntent ? follow.player?.still() : null)
  leaveFilm()
  if (cameraMode) {
    cameraMode = false
    photoview?.release()
    photoview = null
    if (world) world.controls.enabled = true
  }
  setMode(false, id)
  map.close()
  endWalk(false)
  stopTour()
  $('#tour').disabled = true
  const request = ++token
  key = id
  views = viewsFor(id)
  active = range(initial, views.length)
  loading = true
  body.className = 'loading'
  body.dataset.ready = 'false'
  progress(0.04)
  paintMenu()
  highlight(true)
  if (held) changePoster(held)
  tourLabel()
  if (staticMode) {
    fallback()
    return
  }
  try {
    if (!world) {
      const { World } = await import('./world.js')
      if (request !== token) return
      world = new World($('#scene'))
      world.walk = new Walk(world, $('#stick'))
      world.walk.onLook = () => {
        if (walking && !follow.route && !loading) url(true)
      }
      world.walk.follow = follow
      world.onstop = stopTour
      world.el.addEventListener('webglcontextlost', (e) => {
        e.preventDefault()
        fallback()
      })
      requestAnimationFrame(animate)
    }
    setLight(light)
    const valid = () => request === token && !staticMode
    const floor =
      walkIntent && world.walk.key !== id
        ? world.walk.load(id, valid).catch(() => null)
        : null
    const scene =
      loadedKey !== id
        ? world.load(
            id,
            (p) => {
              if (request === token) progress(p)
            },
            valid,
          )
        : null
    await Promise.all([scene, floor])
    if (!valid()) return
    loadedKey = id
    if (sharedView) {
      world.restore(sharedView)
      sharedView = null
    } else if (
      id === 'east' &&
      !walkIntent &&
      reference?.view === active &&
      pairs.resolve(reference.slug) >= 0
    ) {
      world.goto(
        { ...views[active], eye: reference.eye, aim: reference.aim, reference },
        0,
      )
    } else world.goto(views[active], 0)
    if (!walkIntent) world.update(performance.now())
    requestAnimationFrame(() =>
      requestAnimationFrame(() => {
        if (request !== token || staticMode) return
        loading = false
        const finish = () => {
          if (request !== token || staticMode) return
          if (walkIntent || walking || world.dirty)
            world.update(performance.now())
          body.className = walking
            ? follow.route
              ? 'walking following'
              : 'walking'
            : ''
          hud()
          if ((!world.framed || world.framed.reference) && !walking) url(true)
          $('#tour').disabled = false
          body.dataset.ready = 'true'
        }
        if (walkIntent) {
          walkIntent = false
          startWalk(entry).finally(finish)
          entry = null
        } else finish()
      }),
    )
  } catch (e) {
    if (request !== token) return
    console.error('三维场景无法启动', e)
    fallback()
  }
}

// The photographic stations and free camera use different optics. Reuse the
// campus when returning from a photograph and never read its hidden camera.
function setMode(photo, park) {
  if (body.hasAttribute('data-entire')) fit(false)
  body.dataset.view = photo ? 'photo' : 'model'
  $('#showPhoto').setAttribute('aria-pressed', photo)
  $('#showModel').setAttribute('aria-pressed', !photo)
  $('#showPhoto').title = park === 'east' ? '切换到实景视角' : '返回西丽湖实景'
  $('#byline').hidden = !photo
  $('#comparePhoto').hidden = !photo || pairs.resolve(survey[index].slug) < 0
  $('#osmCredit').hidden = photo
  $('#approaches').hidden = park !== 'east'
  $('#scene').hidden = photo
  $('#photoScene').hidden = !photo
  $('#locationIcon').innerHTML = icon(photo ? 'camera' : 'pin')
  $('#statusNote').textContent = photo
    ? '校方实景 · 单张照片估算景深'
    : '独立制作 · 近似复原'
  $('#poster').style.objectPosition = '50% 50%'
  $('#details').hidden = false
  $('#status').hidden = true
  $('#fallback').hidden = true
  $('#fallbackMessage').textContent = photo ? '实景照片' : '模型图集'
  $('#strip').parentElement.setAttribute(
    'aria-label',
    photo ? '实景机位' : '三维地标',
  )
  if (world) world.controls.enabled = !photo
}
function still() {
  if (!cameraMode) return
  if (body.hasAttribute('data-entire')) fit(false)
  photoview?.release()
  photoview = null
  body.className = 'fallback'
  $('#fallback').hidden = false
  loading = false
  body.dataset.ready = 'true'
  $('#tour').disabled = false
  $('#statusNote').textContent = '校方实景 · 静态图片'
}
function photoProgress(f) {
  $('#loader i').style.width = Math.max(5, Math.round(100 * f)) + '%'
  $('#progress').textContent = f < 0.78 ? '正在载入实景' : '正在还原景深'
}
const extraCaptions = {
  willow: '柳园 F、G 栋围合的院子。沿楼下的单车往里看，两栋之间有架空连廊。',
  jun: '均园 E 栋。树荫后可以看到宿舍外墙和阳台。选择「均园上坡」可从坡下步行到楼前。',
  college:
    '水木书院位于柳园 G 栋。入口在宿舍的架空层，楼上是连续的外廊和阳台。',
  chongli: '崇理书院位于柳园。选择「柳园上坡」，可从正业路向宿舍区行走。',
}
async function showPhoto(slot, automatic = false, frame = null) {
  leaveFilm()
  if (!automatic) stopTour()
  map.close()
  chooseMenu(false)
  showDescription(false)
  endWalk(false)
  const request = ++token
  const first = !cameraMode
  sharedView = null
  walkIntent = false
  routeIntent = entry = null
  cameraMode = true
  key = 'east'
  views = viewsFor(key)
  index = (slot + survey.length) % survey.length
  const station = survey[index]
  active = station.view
  loading = true
  body.className = 'loading'
  body.dataset.ready = 'false'
  setMode(true, 'east')
  if (first) paintMenu()
  markButton(index, first)
  setNumber(index, survey.length)
  document.title = station.name + ' · 深圳职业技术大学实景'
  $('#title').textContent = station.name
  $('#caption').textContent =
    extraCaptions[station.slug] || views[active].caption
  $('#address').textContent =
    (station.artist === '深圳职业技术大学' ? '来源 · ' : '摄影 · ') +
    station.artist
  $('#byline').setAttribute(
    'aria-label',
    station.name + '，' + station.artist + '，在新窗口查看校方原图',
  )
  $('#byline').href = station.original || station.source
  $('#byline').textContent = station.original ? '查看原图' : '查看出处'
  panoramaAt(key, active)
  $('#aboutSite').href = station.source
  $('#aboutSite span').textContent = '查看校方资料'
  $('#poster').style.objectPosition = station.focus
    .map((n) => n * 100 + '%')
    .join(' ')
  changePoster(asset('/gallery/' + station.slug + '-preview.webp'))
  url()
  tourLabel()
  photoProgress(0.06)
  try {
    if (!photoview) {
      const { PhotoView } = await import('./photograph.js')
      if (request !== token) return
      const viewer = (photoview = new PhotoView($('#photoScene'), stopTour))
      viewer.el.addEventListener(
        'webglcontextlost',
        (ev) => {
          if (photoview !== viewer) return
          ev.preventDefault()
          still()
        },
        { signal: viewer.events.signal },
      )
    }
    const loaded = await photoview.load(station, (p) => {
      if (request === token) photoProgress(p)
    })
    if (!loaded || request !== token) return
    if (frame?.length === 5 && frame.every(Number.isFinite)) {
      photoview.restore(frame)
      url(true)
    }
    body.className = ''
  } catch (err) {
    if (request !== token) return
    console.warn('实景投影无法启动', err.message)
    still()
  }
  loading = false
  $('#tour').disabled = false
  body.dataset.ready = 'true'
  if (automatic && running) {
    if (index === 0) stopTour()
    else phototimer = setTimeout(stepTour, 4800)
  }
}
function leaveFilm() {
  if (!film) return
  if (body.hasAttribute('data-entire')) fit(false)
  follow.off()
  film = false
  chapter = -1
  $('#film').hidden = true
  $('#showModel').removeAttribute('title')
  $('#showModel').removeAttribute('aria-label')
}
function skipTo(slot) {
  const s = chapters[(slot + chapters.length) % chapters.length]
  if (!follow.player || follow.route.key !== s.slug) {
    openRoute(s.slug, s.t)
    return
  }
  follow.frame(s.t)
  follow.player.seek(s.t)
  if (!follow.playing && !reduced) follow.toggle()
  url()
}
function openRoute(name, t = 0, paused = false) {
  if (!Object.hasOwn(approaches, name)) return
  if (!document.createElement('video').canPlayType('video/mp4')) {
    openLiveRoute(name, t, paused)
    return
  }
  const request = ++token
  stopTour()
  map.close()
  chooseMenu(false)
  showDescription(false)
  leaveFilm()
  endWalk(false)
  if (cameraMode) photoview?.release()
  photoview = null
  cameraMode = false
  routeIntent = sharedView = entry = null
  walkIntent = false
  film = true
  key = 'east'
  light = 0
  views = viewsFor(key)
  active = approaches[name].id
  setMode(false, 'east')
  if (world) world.controls.enabled = false
  loading = true
  body.className = 'loading'
  body.dataset.ready = 'false'
  body.dataset.view = 'route'
  $('#scene').hidden = true
  $('#film').hidden = false
  $('#progress').textContent = '正在载入步行路线'
  $('#loader i').style.width = '53%'
  changePoster(asset('/paths/' + name + '-cover.webp'))
  if (staticMode) $('#routeNext').title = '查看宿舍实景'
  else $('#routeNext').removeAttribute('title')
  $('#approaches').hidden = true
  $('#showModel').title = '从这里开始自由行走'
  $('#showModel').setAttribute('aria-label', '切换到实时三维漫游')
  paintMenu()
  $('#statusNote').textContent = 'Blender 渲染 · 坡度和岗亭为估算'
  $('#strip').parentElement.setAttribute('aria-label', '两条步行路线的沿途地点')
  setNumber(name === 'willow' ? 0 : 1, 2)
  $('#title').textContent = approaches[name].name
  $('#caption').textContent = views[active].caption
  $('#locationIcon').innerHTML = icon('walk')
  $('#address').textContent = '三维步行路线 · 西丽湖园区'
  panoramaAt(key, active)
  $('#aboutSite').href =
    'https://www.szpu.edu.cn/info/1422/' +
    (name === 'willow' ? '23031' : '23032') +
    '.htm'
  $('#aboutSite span').textContent = '查看校方介绍'
  document.title = approaches[name].label + ' · 西丽湖园区'
  const activate = (id, point = null) => {
    if (request !== token) return
    sharedView = routeIntent = null
    walkIntent = true
    entry = point
    switchPark('east', id)
  }
  const player = new WalkFilm($('#film'), name, follow, {
    onReady() {
      if (request !== token) return
      loading = false
      body.dataset.ready = 'true'
      body.classList.remove('loading')
    },
    onError() {
      if (request !== token) return
      openLiveRoute(name, follow.t ?? t, !follow.playing)
    },
    onProgress(slug, progress) {
      const next = chapterOf(slug, progress)
      if (next !== chapter) {
        markButton(next, chapter < 0)
        chapter = next
        const aroundLabel = '360° 环顾' + chapters[next].name
        $('#openAround').setAttribute('aria-label', aroundLabel)
        $('#openAround').title = aroundLabel
      }
    },
    onNext: (id) => (staticMode ? $('#showPhoto').click() : activate(id)),
    onManual: (point) => {
      if (staticMode) {
        follow.pause()
        toast('实时模型不可用，仍可沿路线看向宿舍')
        return
      }
      activate(active, point)
    },
  })
  follow.start(name, null, t, paused, player)
}

function openLiveRoute(name, progress = 0, paused = false) {
  if (!Object.hasOwn(approaches, name)) return
  sharedView = entry = null
  walkIntent = true
  routeIntent = { key: name, progress, paused }
  switchPark('east', approaches[name].id)
}
all('[data-route]').forEach(
  (b) => (b.onclick = () => openRoute(b.dataset.route)),
)
let previousFrame
function fit(value) {
  stopTour()
  body.toggleAttribute('data-entire', value)
  $('#returnPhoto').hidden = !value
  if (film) {
    $('#returnPhoto').lastChild.textContent = '返回路线'
    return
  }
  $('#returnPhoto').lastChild.textContent = '返回实景'
  if (!photoview) return
  photoview.fit = value
  if (value) {
    previousFrame = photoview.parameters().split(',').map(Number)
    photoview.reset(true)
  }
  photoview.size()
  if (!value && previousFrame) photoview.restore(previousFrame)
  $(value ? '#returnPhoto' : '#fitPhoto').focus({ preventScroll: true })
}
$('#fitPhoto').onclick = () => fit(true)
$('#filmFit').onclick = () => fit(true)
$('#returnPhoto').onclick = () => fit(false)
$('#restorePhoto').onclick = () => {
  stopTour()
  photoview?.reset()
  url()
}
$('#showModel').onclick = () => {
  if (cameraMode) switchPark('east', active, survey[index])
  else if (film) follow.detach()
}
$('#showPhoto').onclick = () => {
  if (cameraMode) return
  const nearby = {
    6: 'lake',
    11: 'gewuyuan',
    14: 'lake',
    15: 'campus',
    20: 'willow',
    21: 'jun',
    23: 'jun',
    24: 'chongli',
    25: 'willow',
  }
  const slot =
    key === 'east'
      ? survey.findIndex((s) => s.view === active || s.slug === nearby[active])
      : 0
  showPhoto(Math.max(0, slot))
}
function navigate() {
  const p = param()
  const pair = pairs.resolve(p.get('match'))
  if (pair >= 0) {
    around.dismiss()
    openPairs(pair, p)
    return
  }
  pairs.dismiss()
  const station = around.resolve(p.get('around'))
  if (station >= 0) {
    openAround(station, p.get('look'))
    return
  }
  around.dismiss()
  if (p.has('photo')) {
    const slot = survey.findIndex((s) => s.slug === p.get('photo'))
    showPhoto(Math.max(0, slot), false, p.get('frame')?.split(',').map(Number))
    return
  }
  light = range(p.get('time'), 3)
  if (Object.hasOwn(approaches, p.get('route'))) {
    const progress = Number(p.get('progress'))
    const routeMethod =
      p.get('live') === '1' || light ? openLiveRoute : openRoute
    routeMethod(
      p.get('route'),
      Number.isFinite(progress) ? Math.min(1, Math.max(0, progress)) : 0,
      p.has('progress'),
    )
    return
  }
  routeIntent = null
  entry = anchor(p)
  sharedView = panorama(p)
  walkIntent = p.get('mode') === 'walk'
  const id = campusOf(p)
  const ref = survey.find((station) => station.slug === p.get('aligned'))
  switchPark(id, range(p.get('view'), cities[id].views.length), ref)
}
window.addEventListener('hashchange', navigate)
navigate()
