import { tangents } from './look.js'
// Camera coordinates agree with the Blender rig. Y points uphill at zero
// bearing, +Z is up. The pole is continuous across the image seam.
const vertex = `#version 300 es
out vec2 screen;
void main(){
  vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);
  screen=p;
  gl_Position=vec4(p,0.,1.);
}`
const fragment = `#version 300 es
precision highp float;
in vec2 screen;
uniform highp sampler2D photo;
uniform highp sampler2D detail;
uniform bool useDetail;
uniform vec4 basis;
uniform vec4 lens;
uniform float heading;
out vec4 pixel;
const float PI = 3.14159265359;
void main(){
  vec2 d=screen*lens.xy;
  float horizontal=lens.z-d.y*lens.w;
  float vertical=lens.w+d.y*lens.z;
  float u=(atan(d.x,horizontal)-heading)/ (2.*PI) + .5;
  float v=.5-atan(vertical,length(vec2(d.x,horizontal)))/PI;
  // Derivatives of atan jump at the wrap. Measure the short arc so the
  // hardware does not substitute a low mip for the whole meridian.
  vec2 dx=vec2(fract(dFdx(u)+.5)-.5,dFdx(v));
  vec2 dy=vec2(fract(dFdy(u)+.5)-.5,dFdy(v));
  pixel=textureGrad(photo,vec2(u,v),dx,dy);
  // Reproject the world ray into the original 36 x 27 mm gate of the
  // perspective camera. Both renders have the same optical centre.
  if (useDetail) {
    float side=basis.x*d.x-basis.y*horizontal;
    float along=basis.x*horizontal+basis.y*d.x;
    float up=basis.z*vertical-basis.w*along;
    float front=basis.z*along+basis.w*vertical;
    vec2 p=vec2(side,-up)*vec2(18.9/36.,18.9/27.)/max(.1,front);
    vec2 dpdx=dFdx(p),dpdy=dFdy(p);
    float edge=max(abs(p.x),abs(p.y));
    if (front>.1 && edge<.495) {
      vec4 hi=textureGrad(detail,p+.5,dpdx,dpdy);
      pixel=mix(hi,pixel,smoothstep(.415,.495,edge));
    }
  }
}`

function gpu(canvas, gl) {
  const program = gl.createProgram()
  for (const [type, text] of [
    [gl.VERTEX_SHADER, vertex],
    [gl.FRAGMENT_SHADER, fragment],
  ]) {
    const s = gl.createShader(type)
    gl.shaderSource(s, text)
    gl.compileShader(s)
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS))
      throw Error(gl.getShaderInfoLog(s))
    gl.attachShader(program, s)
    gl.deleteShader(s)
  }
  gl.linkProgram(program)
  if (!gl.getProgramParameter(program, gl.LINK_STATUS))
    throw Error(gl.getProgramInfoLog(program))
  gl.useProgram(program)
  let tex, patch, azimuth, altitude
  const lens = gl.getUniformLocation(program, 'lens')
  const heading = gl.getUniformLocation(program, 'heading')
  const detail = gl.getUniformLocation(program, 'detail')
  const useDetail = gl.getUniformLocation(program, 'useDetail')
  const basis = gl.getUniformLocation(program, 'basis')
  const limit = gl.getParameter(gl.MAX_TEXTURE_SIZE)
  function replace(bitmap, previous, planar) {
    const next = gl.createTexture()
    if (!next) throw new Error('无法分配纹理')
    gl.activeTexture(planar ? gl.TEXTURE1 : gl.TEXTURE0)
    try {
      gl.bindTexture(gl.TEXTURE_2D, next)
      gl.texParameteri(
        gl.TEXTURE_2D,
        gl.TEXTURE_WRAP_S,
        planar ? gl.CLAMP_TO_EDGE : gl.REPEAT,
      )
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE)
      gl.texParameteri(
        gl.TEXTURE_2D,
        gl.TEXTURE_MIN_FILTER,
        gl.LINEAR_MIPMAP_LINEAR,
      )
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR)
      gl.texImage2D(
        gl.TEXTURE_2D,
        0,
        gl.RGBA8,
        gl.RGBA,
        gl.UNSIGNED_BYTE,
        bitmap,
      )
      gl.generateMipmap(gl.TEXTURE_2D)
      if (gl.getError() !== gl.NO_ERROR) throw new Error('纹理超出显存限制')
      if (previous) gl.deleteTexture(previous)
      return next
    } catch (error) {
      gl.deleteTexture(next)
      gl.bindTexture(gl.TEXTURE_2D, previous || null)
      throw error
    } finally {
      gl.activeTexture(gl.TEXTURE0)
    }
  }
  return {
    limit,
    upload(bitmap) {
      tex = replace(bitmap, tex, false)
      if (patch) gl.deleteTexture(patch)
      patch = null
    },
    uploadDetail(bitmap, yaw, pitch) {
      patch = replace(bitmap, patch, true)
      azimuth = yaw
      altitude = pitch
    },
    paint(x, y, yaw, pitch) {
      gl.viewport(0, 0, canvas.width, canvas.height)
      gl.uniform4f(lens, x, y, Math.cos(pitch), Math.sin(pitch))
      gl.uniform1f(heading, yaw)
      gl.uniform1i(detail, patch ? 1 : 0)
      gl.uniform1i(useDetail, patch ? 1 : 0)
      if (patch) {
        const delta = yaw - azimuth
        gl.uniform4f(
          basis,
          Math.cos(delta),
          Math.sin(delta),
          Math.cos(altitude),
          Math.sin(altitude),
        )
      }
      gl.drawArrays(gl.TRIANGLES, 0, 3)
    },
    destroy() {
      if (tex) gl.deleteTexture(tex)
      if (patch) gl.deleteTexture(patch)
      gl.deleteProgram(program)
      gl.getExtension('WEBGL_lose_context')?.loseContext()
    },
  }
}

// Devices with WebGL blocked still get perspective, zoom and a continuous
// horizon. Downsample only while dragging. Use the same rays on both paths.
function software(canvas) {
  const dest = canvas.getContext('2d', { alpha: false })
  let image, sw, sh, buffer
  return {
    limit: 3072,
    cpu: true,
    upload(bitmap) {
      const src = document.createElement('canvas')
      sw = src.width = bitmap.width
      sh = src.height = bitmap.height
      const ctx = src.getContext('2d', {
        willReadFrequently: true,
        alpha: false,
      })
      ctx.drawImage(bitmap, 0, 0)
      image = ctx.getImageData(0, 0, sw, sh).data
      src.width = src.height = 1
    },
    paint(u, v, yaw, pitch, quick) {
      const { width: w, height: h } = canvas
      if (buffer?.width !== w || buffer?.height !== h)
        buffer = dest.createImageData(w, h)
      const c = Math.cos(pitch),
        s = Math.sin(pitch),
        pixels = buffer.data
      const turn = sw / (2 * Math.PI),
        shift = sw * 0.5 - yaw * turn - 0.5
      let i = 0
      for (let j = 0; j < h; j++) {
        const slope = (1 - (2 * j + 1) / h) * v
        const along = c - s * slope,
          high = s + c * slope
        for (let k = 0; k < w; k++) {
          const side = ((2 * k + 1) / w - 1) * u
          let col = shift + Math.atan2(side, along) * turn
          col -= Math.floor(col / sw) * sw
          const row = Math.max(
            0,
            Math.min(
              sh - 1,
              sh * 0.5 -
                0.5 -
                turn * Math.atan2(high, Math.sqrt(along * along + side * side)),
            ),
          )
          const x = col | 0,
            y = row | 0,
            p = (y * sw + x) * 4
          if (quick) {
            pixels[i++] = image[p]
            pixels[i++] = image[p + 1]
            pixels[i++] = image[p + 2]
          } else {
            const q = x === sw - 1 ? p - sw * 4 + 4 : p + 4
            const down = y === sh - 1 ? 0 : sw * 4
            const a = col - x,
              b = row - y
            for (let t = 0; t < 3; t++) {
              const A = image[p + t] * (1 - a) + image[q + t] * a
              pixels[i++] =
                A * (1 - b) +
                (image[p + down + t] * (1 - a) + image[q + down + t] * a) * b
            }
          }
          pixels[i++] = 255
        }
      }
      dest.putImageData(buffer, 0, 0)
    },
    destroy() {
      image = buffer = null
    },
  }
}

export function sphere(host, fail, forceCPU = false) {
  let canvas = document.createElement('canvas')
  let device
  if (!forceCPU) {
    const gl = canvas.getContext('webgl2', {
      alpha: false,
      antialias: false,
      depth: false,
      stencil: false,
      powerPreference: 'low-power',
    })
    if (gl) {
      try {
        device = gpu(canvas, gl)
      } catch {
        gl.getExtension('WEBGL_lose_context')?.loseContext()
        canvas = document.createElement('canvas')
      }
    }
  }
  if (!device) device = software(canvas)
  canvas.setAttribute('aria-hidden', 'true')
  canvas.addEventListener('webglcontextlost', fail)
  host.replaceChildren(canvas)
  let ready = false
  return {
    device: device.cpu ? 'canvas' : 'webgl',
    limit: device.limit,
    uploadDetail: device.uploadDetail,
    upload(pic) {
      device.upload(pic)
      ready = true
    },
    draw(yaw, pitch, zoom, quick) {
      if (!ready) return
      const w = host.clientWidth,
        h = host.clientHeight
      if (!w || !h) return
      const cap = device.cpu ? (quick ? 205000 : 1200000) : 4200000
      const factor = Math.min(
        window.devicePixelRatio || 1,
        2,
        Math.sqrt(cap / (w * h)),
      )
      const width = Math.max(1, Math.round(w * factor)),
        height = Math.max(1, Math.round(h * factor))
      if (width !== canvas.width || height !== canvas.height) {
        canvas.width = width
        canvas.height = height
      }
      const [x, y] = tangents(w / h, zoom)
      device.paint(x, y, yaw, pitch, quick)
    },
    still(yaw, pitch, zoom) {
      if (!ready) return null
      try {
        // Draw immediately before reading the non-persistent WebGL buffer.
        this.draw(yaw, pitch, zoom, false)
        const src = canvas.toDataURL('image/webp', 0.91)
        return src.length > 64 ? src : null
      } catch {
        return null
      }
    },
    release() {
      canvas.removeEventListener('webglcontextlost', fail)
      device.destroy()
      canvas.width = canvas.height = 1
      canvas.remove()
    },
  }
}
