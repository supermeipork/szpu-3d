// Horizontal and vertical half-angle tangents for the station camera.
export function tangents(aspect, zoom) {
  const sy = zoom * Math.min(1.035, Math.sqrt(0.75 / aspect), 1.19 / aspect)
  return [sy * aspect, sy]
}

// Keep the touched feature under the finger when moving from a station into
// the real-time scene. The caller supplies the current projection for each
// event, so the same drag covers a smaller angle when the lens is zoomed in.
export function lookControls(
  surface,
  { active, start, field, move, end, toggle },
) {
  const pointers = new Map()
  let begin
  function gesture() {
    const [a, b] = pointers.values()
    if (!a) return null
    return b
      ? {
          x: (a.x + b.x) * 0.5,
          y: (a.y + b.y) * 0.5,
          gap: Math.max(10, Math.hypot(a.x - b.x, a.y - b.y)),
        }
      : a
  }
  surface.addEventListener('pointerdown', (e) => {
    if (!active() || e.button !== 0 || pointers.size > 1) return
    surface.setPointerCapture(e.pointerId)
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY })
    begin = gesture()
    start()
  })
  surface.addEventListener('pointermove', (e) => {
    if (!active() || !pointers.has(e.pointerId) || !begin) return
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY })
    const next = gesture()
    const [x, y] = field()
    move(
      Math.atan(((next.x - begin.x) * 2 * x) / surface.clientWidth),
      Math.atan(((next.y - begin.y) * 2 * y) / surface.clientHeight),
      next.gap && begin.gap ? begin.gap / next.gap : 1,
    )
    begin = next
  })
  function release(e) {
    if (!pointers.delete(e.pointerId)) return
    begin = gesture()
    if (!begin && active()) end()
  }
  for (const type of ['pointerup', 'pointercancel', 'lostpointercapture'])
    surface.addEventListener(type, release)
  surface.addEventListener(
    'wheel',
    (e) => {
      if (!active()) return
      e.preventDefault()
      const step = e.deltaY * (e.deltaMode ? 25 : 1)
      move(0, 0, Math.exp(Math.max(-0.45, Math.min(0.45, step * 0.0012))))
    },
    { passive: false },
  )
  surface.addEventListener('dblclick', () => {
    if (active()) toggle()
  })
  return () => {
    for (const id of pointers.keys()) {
      if (surface.hasPointerCapture(id)) surface.releasePointerCapture(id)
    }
    pointers.clear()
    begin = null
  }
}
