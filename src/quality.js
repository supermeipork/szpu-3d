// Several slow frames mean a stop or a crowded area. A slow first frame
// often means shader compilation or a resumed tab. Keep those cases separate.
const scales = [0.56, 0.7, 0.85, 1, 1.12, 1.24]
export class MotionQuality {
  constructor() {
    this.index = 3
    this.last = null
    this.restUntil = 0
    this.slow = 0
    this.fast = 0
  }
  get scale() {
    return scales[this.index]
  }
  sample(now, continued) {
    const elapsed = this.last === null ? 0 : now - this.last
    this.last = now
    if (!continued || elapsed <= 0 || elapsed > 1800) {
      this.fast = 0
      this.slow = 0
      return this.scale
    }
    if (now < this.restUntil) return this.scale
    this.slow =
      elapsed > 47
        ? this.slow + (elapsed > 80 ? 1.5 : 1)
        : Math.max(0, this.slow - 1)
    const quick = elapsed < (this.index >= 3 ? 19.5 : 25)
    this.fast = quick
      ? this.fast + 1
      : elapsed < 32
        ? Math.max(0, this.fast - 1)
        : 0
    if (this.slow >= 3 && this.index > 0) {
      this.index--
      this.restUntil = now + 220
    } else if (
      this.fast >= (this.index >= 3 ? 53 : 21) &&
      this.index < scales.length - 1
    ) {
      this.index++
      this.restUntil = now + 680
    } else return this.scale
    this.fast = this.slow = 0
    return this.scale
  }
}
