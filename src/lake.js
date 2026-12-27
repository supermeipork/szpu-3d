import { Vector3, Quaternion } from 'three'

// Left/right turns and lap times match the keyed Blender objects in model/wildlife.py.
const paths = [
  [33.2, 80.1, -0.71, -1.29, 52],
  [35.5, 82.2, 0.58, 1.69, 62],
  [9.9, 153.9, 0.44, 1.58, 58],
]
const up = new Vector3(0, 1, 0)
export class Lakeshore {
  constructor(scene, clock) {
    this.clock = clock
    clock.value = 0
    this.birds = []
    this.last = 0
    this.slow = 0
    this.time = 0
    scene.traverse((node) => {
      const id = node.name.match(/^Swan(\d+)/)
      if (!id || !node.isMesh) return
      const [x, y, a, r, period] = paths[Number(id[1]) - 1]
      const center = new Vector3(x - r * Math.sin(a), 0, -y - r * Math.cos(a))
      this.birds.push({
        node,
        center,
        offset: node.position.clone().sub(center),
        start: node.quaternion.clone(),
        speed: (Math.sign(r) * Math.PI * 2) / period,
      })
      // The reflection is live. Exclude these swimmers from the static terrain shadow.
      node.castShadow = false
    })
  }
  pose(seconds) {
    const turn = new Quaternion()
    for (const bird of this.birds) {
      const angle = bird.speed * (seconds + 0.59 * Math.sin(1.07 * seconds))
      turn.setFromAxisAngle(up, angle)
      bird.node.position
        .copy(bird.offset)
        .applyQuaternion(turn)
        .add(bird.center)
      bird.node.quaternion.multiplyQuaternions(turn, bird.start)
    }
    this.clock.value = seconds
  }
  update(viewer, now, move) {
    // Only schedule extra renders at the water's edge. Slow devices stay interactive on demand.
    if (this.sample != null) {
      const delay = now - this.sample
      this.sample = null
      if (delay > 125 && delay < 60000) this.slow += 1
      else if (delay < 85) this.slow = Math.max(this.slow - 1, 0)
    }
    if (
      viewer.reduced ||
      document.hidden ||
      navigator.connection?.saveData ||
      this.slow >= 2 ||
      viewer.camera.position.distanceTo(viewer.lake) > 164 ||
      document.querySelector('dialog[open]')
    ) {
      this.last = 0
      return false
    }
    if (move) {
      this.last = now
      return false
    }
    if (!this.last) {
      this.last = now
      return false
    }
    const dt = now - this.last
    if (dt < (viewer.mobile ? 82 : 50)) return false
    this.sample = this.last = now
    this.time += Math.min(dt, 200) * 0.001
    this.pose(this.time)
    return true
  }
}
