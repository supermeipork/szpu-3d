import * as T from 'three'

// The EXT_mesh_gpu_instancing batches cover several hundred metres each.
// A camera in the street sees only a narrow slice of those batches. Copy
// just the visible transforms, retaining the exact crown, detail and order
// of every visible tree. A null camera restores the full scene for baking.
export function prepareWoods(root) {
  const batches = []
  const matrix = new T.Matrix4()
  const sphere = new T.Sphere()
  const frustum = new T.Frustum()
  root.updateMatrixWorld(true)
  root.traverse((o) => {
    if (!o.isInstancedMesh || !o.material.name.startsWith('crown')) return
    const all = o.instanceMatrix.array.slice()
    const bounds = new Float32Array(4 * o.count)
    if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere()
    // This bound remains valid after the visible instances are compacted.
    o.computeBoundingSphere()
    const group = o.boundingSphere.clone().applyMatrix4(o.matrixWorld)
    o.frustumCulled = false
    for (let i = 0; i < o.count; i++) {
      o.getMatrixAt(i, matrix)
      matrix.premultiply(o.matrixWorld)
      sphere.copy(o.geometry.boundingSphere).applyMatrix4(matrix)
      sphere.center.toArray(bounds, i * 4)
      bounds[4*i+3] = sphere.radius + .025
    }
    o.instanceMatrix.setUsage(T.DynamicDrawUsage)
    const indices = Uint16Array.from({length:o.count}, (_, i) => i)
    batches.push({o, all, bounds, indices, group})
  })
  if (!batches.length) return null
  return (camera) => {
    if (camera) {
      camera.updateMatrixWorld(true)
      matrix.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)
      frustum.setFromProjectionMatrix(matrix)
    }
    for (const {o,all,bounds,indices,group} of batches) {
      if (camera && !frustum.intersectsSphere(group)) {
        o.visible = false
        continue
      }
      const attribute = o.instanceMatrix
      let n = 0, dirty = false
      for (let i = 0; i < indices.length; i++) {
        if (camera) {
          sphere.center.fromArray(bounds, i*4)
          sphere.radius = bounds[i*4+3]
          if (!frustum.intersectsSphere(sphere)) continue
        }
        if (indices[n] !== i) {
          const dst = n*16, src = i*16
          for (let j=0;j<16;j++) attribute.array[dst+j] = all[src+j]
          indices[n] = i
          dirty = true
        }
        n++
      }
      if (dirty) attribute.needsUpdate=true
      o.count=n
      o.visible=n>0
    }
  }
}
