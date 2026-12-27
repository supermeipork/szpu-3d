import { asset } from './asset.js'
// Orthographic frame centre and side length, in local Blender metres.
export const frames = {
  east: [-8, 90, 1030],
  west: [-4, 129, 1250],
  north: [-76, 55, 660],
}
export function project(key, x, y) {
  const [cx, cy, d] = frames[key]
  return [0.5 + (x - cx) / d, 0.5 - (y - cy) / d]
}
export function unproject(key, u, v) {
  const [cx, cy, d] = frames[key]
  return [cx + (u - 0.5) * d, cy - (v - 0.5) * d]
}

const names = {
  east: [1, 20, 21, 2, 3, 4, 7, 8, 9, 11, 10, 6, 22, 23],
  west: [1, 2, 3, 4, 5, 6, 7],
  north: [1, 3, 4],
}
const percent = (n) => n * 100 + '%'

export function campusPlan({ jump, go, update }) {
  const panel = document.querySelector('#orientation')
  const sheet = panel.querySelector('.map-frame')
  const toggle = document.querySelector('#mapToggle')
  const arrow = document.querySelector('#heading')
  const labels = document.querySelector('#mapLabels')
  let current,
    anchors = [],
    mapWidth = 0
  function close(focus = false) {
    if (panel.hidden) return
    document.body.classList.remove('map-open')
    panel.hidden = true
    toggle.setAttribute('aria-expanded', 'false')
    toggle.setAttribute('aria-label', '打开园区地图')
    toggle.title = '打开园区地图'
    if (focus) toggle.focus({ preventScroll: true })
  }
  function open() {
    document.body.classList.add('map-open')
    document.querySelector('#status').hidden = true
    panel.hidden = false
    toggle.setAttribute('aria-expanded', 'true')
    toggle.setAttribute('aria-label', '收起园区地图')
    toggle.title = '收起园区地图'
    update()
    panel.querySelector('#mapClose').focus({ preventScroll: true })
  }
  function populate(key, views, north) {
    current = key
    mapWidth = 0
    const image = panel.querySelector('#ortho')
    image.src = asset('/atlas/' + key + '.webp')
    image.alt = views[0].title + '俯视图'
    panel.querySelector('h2').textContent = views[0].title
    panel.querySelector('#mapNorth').style.transform =
      'rotate(' + north + 'deg)'
    panel.querySelector('#scale').style.width = percent(100 / frames[key][2])
    labels.replaceChildren()
    const connectors = document.createElementNS(
      'http://www.w3.org/2000/svg',
      'svg',
    )
    connectors.setAttribute('aria-hidden', 'true')
    connectors.id = 'mapLinks'
    labels.append(connectors)
    for (const id of names[key]) {
      const v = views[id]
      const [u, y] = project(key, ...v.pin)
      const b = document.createElement('button')
      b.type = 'button'
      b.textContent = v.short
      b.dataset.index = id
      b.title = '前往' + v.title
      b.style.left = percent(u)
      b.style.top = percent(y)
      b.onclick = () => {
        close()
        jump(id)
      }
      labels.append(b)
      connectors.append(
        document.createElementNS(connectors.namespaceURI, 'line'),
      )
    }
  }
  // Fit a label next to its landmark if the live heading or another name would cover it.
  // The marker remains at its exact world coordinate, even while walking.
  function placeLabels(u, v) {
    const width = sheet.clientWidth
    if (width !== mapWidth) {
      mapWidth = width
      anchors = Array.from(labels.querySelectorAll('button'), (b, i) => ({
        b,
        line: labels.firstChild.children[i],
        x: (width * parseFloat(b.style.left)) / 100,
        y: (width * parseFloat(b.style.top)) / 100,
        w: b.offsetWidth / 2,
        h: b.offsetHeight / 2,
      }))
    }
    const taken = [
      [u * width, v * width, 21, 21],
      [width - 18, 21, 14, 17],
      [27, width - 19, 22, 13],
    ]
    for (const { b, x, y, w, h, line } of anchors) {
      line.style.display = 'none'
      if (!w) continue
      const dx = w + 24,
        dy = h + 24
      const options = [
        [0, 0],
        [0, -dy],
        [0, dy],
        [-dx, 0],
        [dx, 0],
        [-dx, -dy],
        [dx, -dy],
        [-dx, dy],
        [dx, dy],
      ]
      const hit = options.find(([sx, sy]) => {
        const cx = x + sx,
          cy = y + sy
        return (
          cx > w + 1 &&
          cx < width - w - 1 &&
          cy > h + 1 &&
          cy < width - h - 1 &&
          !taken.some(
            ([bx, by, bw, bh]) =>
              Math.abs(bx - cx) < w + bw + 3 && Math.abs(by - cy) < h + bh + 3,
          )
        )
      })
      b.style.visibility = hit ? '' : 'hidden'
      if (hit) {
        taken.push([x + hit[0], y + hit[1], w, h])
        b.style.translate = hit[0] + 'px ' + hit[1] + 'px'
        if (hit[0] || hit[1]) {
          line.style.display = ''
          line.setAttribute('x1', x)
          line.setAttribute('y1', y)
          line.setAttribute('x2', x + hit[0])
          line.setAttribute('y2', y + hit[1])
        }
      }
    }
  }
  sheet.addEventListener('click', (e) => {
    if (e.target.closest('button')) return
    const bounds = sheet.getBoundingClientRect()
    const [x, y] = unproject(
      current,
      (e.clientX - bounds.x) / bounds.width,
      (e.clientY - bounds.y) / bounds.height,
    )
    go(x, y)
  })
  toggle.addEventListener('click', () => (panel.hidden ? open() : close()))
  panel.querySelector('#mapClose').addEventListener('click', () => close(true))
  function paint(key, views, active, world, north) {
    if (panel.hidden) return
    if (current !== key) populate(key, views, north)
    const walk = world.walk
    const at = world.controls.target
    const [u, v] = project(
      key,
      walk.active ? walk.x : at.x,
      walk.active ? walk.y : -at.z,
    )
    const heading = walk.active ? walk.yaw : world.controls.getAzimuthalAngle()
    arrow.style.left = percent(u)
    arrow.style.top = percent(v)
    arrow.style.transform =
      'translate(-50%,-50%) rotate(' + (-heading * 180) / Math.PI + 'deg)'
    placeLabels(u, v)
    for (const { b } of anchors)
      b.setAttribute(
        'aria-current',
        +b.dataset.index === active && !walk.active,
      )
  }
  return {
    paint,
    close,
    get visible() {
      return !panel.hidden
    },
  }
}
