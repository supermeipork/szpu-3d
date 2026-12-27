import * as T from 'three'
import { resolveEdges } from './resolve.js'

// Reconstruct view positions from the resolved depth buffer. The shorter
// derivative on each axis stays on the current surface at window and leaf edges.
const projection = `
varying vec2 v;
uniform sampler2D sceneDepth;
uniform float nearZ, farZ;
uniform vec2 stepUv;
uniform vec2 halfFov;
float distanceAt(vec2 uv){
  float s=texture2D(sceneDepth,uv).x;
  return nearZ/(1.-s*(1.-nearZ/farZ));
}
vec3 positionAt(vec2 uv) {
  return vec3((2.*uv-1.)*halfFov,-1.)*distanceAt(uv);
}
`
const contact =
  projection +
  `
uniform float samples;
vec3 tangent(vec3 p,vec2 offset) {
  vec3 pos=positionAt(v+offset)-p, neg=p-positionAt(v-offset);
  return abs(pos.z)<abs(neg.z) ? pos : neg;
}
void main(){
  vec3 p=positionAt(v);
  float z=-p.z;
  if(z>940.) {gl_FragColor=vec4(1.); return;}
  vec3 dx=tangent(p,vec2(stepUv.x,0.)),dy=tangent(p, vec2(0.,stepUv.y));
  vec3 cr=cross(dx,dy);
  vec3 n=cr*inversesqrt(max(1.e-19,dot(cr,cr)));
  float meters=max(1.e-5,2.*halfFov.y*z*stepUv.y);
  float radius=mix(.78,3.6,smoothstep(0.,64.,z)) + min(12.,meters*8.);
  float pixels=clamp(radius/meters,5.,78.);
  float attenuation=.66/(radius*radius);
  float turn=fract(52.982*fract(dot(gl_FragCoord.xy, vec2(.06711056,.00583715))))*6.283185;
  vec2 a=vec2(cos(turn),sin(turn));
  mat2 spiral=mat2(-.737368878,.675490294,-.675490294,-.737368878);
  float sum=0.;
  for(int i=0;i<24;i++){
    if(float(i)>=samples) break;
    a=spiral*a;
    float u=(float(i)+.5)/samples;
    float l=1.21+pixels*u*u;
    vec2 uv=v+round(a*l)*stepUv;
    vec3 d=positionAt(uv)-p;
    float d2=dot(d,d);
    float facing=dot(n,d)*inversesqrt(max(.0000001,d2));
    float occl=max(0.,facing-.101-.021/l);
    sum+=occl*max(0.,1.-attenuation*d2);
  }
  float ao=max(.31,exp(-5.9*sum/samples));
  gl_FragColor=vec4(ao,ao,ao,1.);
}`
const grade =
  projection +
  `
uniform sampler2D lit, ambient;
uniform vec2 stepAo;
uniform float daylight;
uniform float useAo;
${resolveEdges}
float filterAO(float z) {
  // Bilateral gather removes grain without drawing halos on the skyline.
  float occlusion=0.,w=0.;
  for(int i=-1;i<=1;++i) for(int j=-1;j<=1;++j) {
    vec2 delta=vec2(float(i),float(j));
    vec2 uv=v+delta*stepAo;
    float diff=(distanceAt(uv)-z)/(.014+z*.023);
    float k=1./(1.+.39*dot(delta,delta)+diff*diff);
    w+=k;
    occlusion+=texture2D(ambient,uv).x*k;
  }
  return occlusion/w;
}
vec3 compress(vec3 c) {
  float peak=max(c.r,max(c.g,c.b));
  if(peak<.64) return c;
  float h=1.-.1296/(peak-.28);
  return mix(c*h/peak,vec3(h),1.-1./(1.+.17*(peak-h)));
}
void main() {
  vec3 c=texture2D(lit,v).rgb;
  if(edgeGain>.0)c=softenEdges(c);
  float z=distanceAt(v);
  float ao=z>920.||useAo<.1 ? 1. : filterAO(z);
  c*=ao;
  // Light response on diffuse surfaces, with a softer shoulder on clouds and plaster.
  c*=mix(1.04,1.07,daylight);
  c-=daylight*.018*(1.-exp(-c*22.));
  float L=dot(c,vec3(.2126,.7152,.0722));
  c=mix(vec3(L),c,mix(.97,1.03,daylight));
  c=compress(max(c,vec3(.0001)));
  vec2 r=v*2.-1.;
  c*=1.-.061*pow(.5*dot(r,r),1.49);
  gl_FragColor=vec4(c,1.);
  #include <colorspace_fragment>
}`

export class AmbientPass {
  constructor(renderer) {
    this.r = renderer
    this.high = renderer.extensions.has('EXT_color_buffer_float')
    this.camera = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1)
    this.scene = new T.Scene()
    this.scratch = new T.Vector2()
    this.uniforms = {
      edgeGain: { value: 0 },
      stepUv: { value: new T.Vector2() },
      stepAo: { value: new T.Vector2() },
      nearZ: { value: 0 },
      farZ: { value: 0 },
      samples: { value: 18 },
      sceneDepth: { value: null },
      lit: { value: null },
      ambient: { value: null },
      halfFov: { value: new T.Vector2() },
      daylight: { value: 1 },
      useAo: { value: 1 },
    }
    const create = (fragmentShader) =>
      new T.ShaderMaterial({
        uniforms: this.uniforms,
        depthTest: false,
        depthWrite: false,
        fragmentShader,
        vertexShader:
          'varying vec2 v; void main(){ v=uv;gl_Position=vec4(position.xy,0.,1.); }',
      })
    this.ao = create(contact)
    this.finish = create(grade)
    this.rect = new T.Mesh(new T.PlaneGeometry(2, 2), this.ao)
    this.rect.frustumCulled = false
    this.scene.add(this.rect)
  }
  resize(mobile, quick) {
    const size = this.r.getDrawingBufferSize(this.scratch)
    const x = size.x,
      y = size.y
    const aa =
      quick || mobile || x * y > 2400000
        ? 0
        : Math.min(4, this.r.capabilities.maxSamples)
    const m = this.uniforms
    if (
      this.base?.width !== x ||
      this.base?.height !== y ||
      this.base.samples !== aa
    ) {
      this.base?.dispose()
      const texture = new T.DepthTexture(x, y, T.UnsignedIntType)
      this.base = new T.WebGLRenderTarget(x, y, {
        type: this.high ? T.HalfFloatType : T.UnsignedByteType,
        samples: aa,
        depthTexture: texture,
      })
      m.stepUv.value.set(1 / x, 1 / y)
      m.sceneDepth.value = texture
      m.lit.value = this.base.texture
    }
    // A phone can keep the same colour buffer during a drag. Restore
    // the higher resolution ambient pass independently when it comes to rest.
    const scale = quick ? 0.48 : mobile ? 0.67 : 0.84
    const w = Math.ceil(x * scale),
      h = Math.ceil(y * scale)
    if (this.ambient?.width === w && this.ambient?.height === h) return
    this.ambient?.dispose()
    this.ambient = new T.WebGLRenderTarget(w, h, { depthBuffer: false })
    m.stepAo.value.set(1 / w, 1 / h)
    m.ambient.value = this.ambient.texture
  }
  draw(world, quick) {
    const r = this.r,
      camera = world.camera,
      u = this.uniforms
    this.resize(world.mobile, quick)
    const h = Math.tan((camera.fov * Math.PI) / 360) / camera.zoom
    u.halfFov.value.set(h * camera.aspect, h)
    u.nearZ.value = camera.near
    u.farZ.value = camera.far
    u.daylight.value = [1, 0.65, 0][world.shared.timeMode.value]
    u.samples.value = quick ? 8 : world.mobile ? 14 : 24
    const useAo = !quick || world.motionScale > 0.62
    u.useAo.value = +useAo
    u.edgeGain.value = this.base.samples
      ? 0
      : quick
        ? world.motionScale > 0.8
          ? 0.82
          : 0
        : 1
    r.setRenderTarget(this.base)
    r.render(world.scene, camera)
    this.cost = { ...r.info.render }
    if (useAo) {
      this.rect.material = this.ao
      r.setRenderTarget(this.ambient)
      r.render(this.scene, this.camera)
    }
    this.rect.material = this.finish
    r.setRenderTarget(null)
    r.render(this.scene, this.camera)
  }
}
