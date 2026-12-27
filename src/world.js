import sites from './probes.json'
import { AmbientPass } from './ambient.js'
import { MotionQuality } from './quality.js'
import { assembleAvenue, treeAtlas } from './trees.js'
import { loadRelief } from './relief.js'
import { roadLight, roadLamps } from './contact.js'
import { roomField, spill, boothLighting } from './evening.js'
import { assignWindows, paneLight } from './windows.js'
import { tangents } from './look.js'
import { assembleCycles, cycleSupport } from './mobility.js'
import { Lakeshore } from './lake.js'
import { asset } from './asset.js'
import * as T from 'three'
import { Reflector } from 'three/addons/objects/Reflector.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { prepareDetails } from './detail.js'
import { prepareWoods } from './woodland.js'

const vec = ([x, y, z]) => new T.Vector3(x, z, -y)
const presets = [
  {
    sun: [421, -672, 942],
    direct: 3.78,
    ambient: 1.93,
    sky: 0xd0e5ff,
    ground: 0xadb0ad,
    color: 0xffefd8,
    fog: 0xc1dce9,
  },
  {
    sun: [-740, -390, 390],
    direct: 3.2,
    ambient: 1.62,
    sky: 0xe7d7ed,
    ground: 0xc4a391,
    color: 0xffac62,
    fog: 0xf4cab1,
  },
  {
    sun: [-400, 300, 550],
    direct: 0.53,
    ambient: 1.01,
    sky: 0x86abed,
    ground: 0x616a9d,
    color: 0x95b8f3,
    fog: 0x344865,
  },
]
const styles = [
  'stone',
  'grass',
  'glass',
  'metal',
  'water',
  'asphalt',
  'paving',
  'city',
  'cityroof',
  'hills',
  'light',
  'reservoir',
  'granite',
  'enamel',
  'kiosk',
  'ceramic',
  'mulch',
]
const vertPars = 'varying vec3 pWorld; varying vec3 nWorld;'
const fragPars =
  vertPars +
  `
uniform sampler2D groundMap, skyTex, lightMapCampus, lakeMirror, detailTex;
uniform mat4 lakeProject;
uniform float mirrorReady,probeReady,waterClock;
uniform sampler2D plazaTex, gradeMap,glassAtlas;
uniform vec3 probes[8];
uniform float glassReady;
uniform float reliefOn;
uniform float streetOn;
uniform sampler2D streetVisibility, lightPools;
uniform float lampsOn, hasRooms;
uniform highp sampler3D windowField;

uniform float span, timeMode;
float shash(vec2 p){
  vec3 a=fract(vec3(p.xyx)*vec3(.1031,.103,.0973)); a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);
}
float valueNoise(vec2 p) {
 vec2 u=fract(p);u=u*u*(3.-2.*u); vec2 q=floor(p);
 return mix(mix(shash(q),shash(q+vec2(1,0)),u.x),mix(shash(q+vec2(0,1)),shash(q+1.),u.x),u.y);
}
vec2 polar(vec3 d) {return vec2(atan(d.x,d.z)*.15915494+.5,.5+asin(clamp(d.y,-1.,1.))*.31830989);}
vec3 surroundings(vec3 env, vec3 ray, float rough) {
  // Eight calibrated viewpoints near entrances. Parallax correction keeps
  // the pavement low in the pane as the observer moves along the street.
  float d2=1.e6;
  int index=0;
  for(int i=0;i<8;i++){
    vec3 delta=(pWorld-probes[i])*vec3(1.,.75,1.);
    float score=dot(delta,delta);
    if(score<d2){d2=score;index=i;}
  }
  if(d2>3100.) return env;
  vec3 offset=pWorld-probes[index];
  float t=min(39.,4.2/max(-.005-ray.y,.007));
  vec3 sampleDir=normalize(ray*t+offset*.46);
  vec2 tile=vec2(mod(float(index),2.),float(index/2));
  vec2 uv=clamp(polar(sampleDir),vec2(.005,.011),vec2(.995,.989));
  vec3 local=textureLod(glassAtlas,(tile+uv)*vec2(.5,.25),rough).rgb;
  return mix(env,local,(1.-smoothstep(448.,3100.,d2))*.97);
}
`
const surface = `
vec2 ground=pWorld.xz; vec2 uvGround=ground*vec2(1.,-1.)/span+.5;
float shade=texture2D(groundMap,clamp(uvGround,.0001,.9999)).r;
float localLight=texture2D(lightMapCampus,uvGround).r;
float night=smoothstep(1.,2.,timeMode); float dusk=max(0.,1.-abs(1.-timeMode));
float datum=reliefOn>.5 ? 12.75 * texture2D(gradeMap,uvGround+vec2(.5,-.5)/span).r : 0.;
float above=pWorld.y-datum;
float contact=mix(shade,1.,smoothstep(.38,7.,above));
if (lampsOn>.5 && timeMode>.5 && ground.y < -156. && ground.x<75.) {
  bool west=ground.x < -123.;
  bool court=ground.x < -18. && !west;
  vec2 center=west?vec2(-181.,-207.):court?vec2(-54.,-349.):vec2(25.,-280.);
  float size=court?58.:84.;
  vec2 tile=west?vec2(1.,0.):court?vec2(0.,1.):vec2(0.);
  vec2 uv=(ground-center)/size;
  float mask=(1.-smoothstep(.436,.495,max(abs(uv.x),abs(uv.y))));
  vec2 gradX=dFdx(ground)*(.5/size),gradY=dFdy(ground)*(.5/size);
  if(mask>.001 && above<2.) {
    float power=textureGrad(lightPools,(tile+.5+uv)*.5,gradX,gradY).r;
    float level=mask*(1.-smoothstep(.3,2.,above));
    localLight=mix(localLight,.33*localLight+2.*power*power,level);
  }
}
// Four independent skylight bakes, north at the top. Keep the wide, soft
// base contact and add short-range shelter only on receiving surfaces.
if(streetOn>.5 && (styleId==1. || styleId==5. || styleId==6. || styleId==16. || styleId==0.)){
 bool east=ground.x>146.;
 bool west=ground.x < -123.;
 bool court=ground.x < -18. && !west;
 vec2 center=east?vec2(347.,-5.5):west?vec2(-181.,-207.):court?vec2(-54.,-349.):vec2(25.,-280.);
 float size=east?74.:court?58.:84.;
 vec2 tile=east?vec2(1.):west?vec2(1.,0.):court?vec2(0.,1.):vec2(0.);
 vec2 uv=(ground-center)/size;
 float border=1.-smoothstep(.432,.495,max(abs(uv.x),abs(uv.y)));
 float weight=border*(1.-smoothstep(.22,.52,abs(above)))*smoothstep(.65,.96,abs(nWorld.y));
 vec2 gradX=dFdx(ground)*(.5/size),gradY=dFdy(ground)*(.5/size);
 if(weight>.001) {
   float openSky=textureGrad(streetVisibility,(tile+.5+uv)*.5,gradX,gradY).r;
   // The detailed trace replaces the broad parking footprint, which would
   // otherwise darken the dry paving between two wheels a second time.
   float closeContact=.12+.88*openSky*sqrt(openSky);
   contact=mix(contact,closeContact*mix(.72,1.,contact),weight);
 }
}
vec3 viewDir=normalize(pWorld-cameraPosition);
vec3 normW=normalize(nWorld);
float grain=shash(floor((pWorld.xz+pWorld.y*.65)*14.));
float nearby=1.-smoothstep(70.,320.,length(pWorld-cameraPosition));
vec2 wallUV=vec2(dot(ground,vec2(-normW.z,normW.x)),pWorld.y);
if (grove>.5) {
 // Dense translucent foliage scatters light, particularly when backlit.
 if(grove<1.5 && abs(dot(viewDir,normW))<.14)discard;
 outgoingLight=diffuseColor.rgb*(vec3(.38,.53,.61)+normW.y*.026) + outgoingLight*.36;
 outgoingLight*=mix(1.,.166,night)*mix(1.,.78,dusk);
 outgoingLight*=mix(.88,1.13,smoothstep(3.,13.,pWorld.y));
} else if(styleId==1. || styleId==5. || styleId==6.) {
 float s=valueNoise(ground*.16)*.27 + valueNoise(ground*.61)*.12 + grain*.04;
 if(styleId==1.){
  vec3 lawn=texture2D(detailTex,ground*.262).rgb;
  outgoingLight*=.61+s*1.75+.11*(valueNoise(ground*4.1)-.4);
  outgoingLight*=mix(vec3(1.),clamp(lawn*vec3(3.2,4.12,9.55),vec3(.25),vec3(2.2)),nearby*.67);
 }
 if(styleId==5.){
  float asphalt=texture2D(detailTex,ground*.222).g;
  float fines=texture2D(detailTex,(ground.yx+vec2(.317,.08))*1.33).r;
  vec2 closeUV=ground*vec2(.78,.361);
  float wear=valueNoise(closeUV*.41)*.26+valueNoise(closeUV)*.07;
  outgoingLight*=.55+s*1.16+.09*(grain-.45)+wear;
  outgoingLight*=mix(1.,asphalt*14.2+fines*2.55,nearby*.9);
  outgoingLight+=vec3(.004,.008,.011)*pow(1.-abs(viewDir.y),2.)*(1.-night);
 }
 if(styleId==6.){
  vec2 grout=smoothstep(vec2(0.),fwidth(ground)+.01,abs(fract(ground*.55+.5)-.5));
  vec3 pav=texture2D(detailTex,ground*.298).rgb;
  outgoingLight*=.76+s*.95+.05*grout.x*grout.y;
  outgoingLight*=mix(vec3(1.),pav*vec3(4.08,5.01,6.29),.65*nearby);
 }
 outgoingLight*=contact;
} else if(styleId==16.) {
 float grit=dot(texture2D(detailTex,ground*1.883).rgb,vec3(.2126,.7152,.0722));
 outgoingLight*=contact*(.28+3.04*grit);
} else if(styleId==2. || styleId==3. || styleId==14.) {
 vec3 d=reflect(viewDir,normW);
 vec3 env=texture2D(skyTex,polar(d)).rgb;
 env=mix(vec3(.036,.12,.105),env,smoothstep(-.14,.19,d.y));
 float facing=pow(max(0.,1.-abs(dot(normW,viewDir))),3.);
 float factor=styleId==3.?.52:.16; if(styleId==3.)env=env*1.6+.06;
 if(styleId==2.||styleId==14.){
  float mullion=fract(dot(ground,vec2(-normW.z,normW.x))*.8);
  float panel=shash(floor(vec2(dot(ground,vec2(-normW.z,normW.x))*.7,pWorld.y/3.63)));
  float slats=smoothstep(.93,.99,mullion)*(1.-smoothstep(22.,180.,length(cameraPosition-pWorld)));
  float dry=1.-night;
  float blinds=step(.64,panel)*(1.-smoothstep(.015,.095,fwidth(wallUV.y)));
  float gap=.5+.5*sin((wallUV.y-.3*viewDir.y)*67.);
  float shadow=1.-.23*smoothstep(.52,.84,fract(mullion+viewDir.x*.06));
  outgoingLight=outgoingLight*(.49+.36*panel)*shadow+vec3(.058,.069,.071)*slats*dry;
  if(styleId==2.) outgoingLight+=vec3(.032,.028,.017)*gap*blinds*dry;
  if(glassReady>.5&&reliefOn>.5&&nearby>.24){
    d=normalize(d+vec3((panel-.5)*.0075,(panel-.5)*.005,0.));
    env=surroundings(env,d,styleId==14.?1.11:1.58);
  }
  factor=(styleId==14.?.46:.205)+.075*panel;
  env*=vec3(.72,.966,1.1)*(.70+.34*panel);
  env*=mix(vec3(1.),vec3(1.04,.73,.61),dusk);
  env*=1.-.032*valueNoise(wallUV*4.);
 }
 outgoingLight=mix(outgoingLight,env*(1.-night*.93),factor+facing*.25);
 if(styleId==3.&&probeReady>.5){
  vec3 delta=pWorld-vec3(225.,2.19,-5.5);
  bool arch=length(delta)>2.;
  if(arch)delta=pWorld-vec3(354.,10.62,-5.5);
  if(abs(length(delta)-(arch?.98:1.04))<.035){
   vec3 v=reflect(viewDir,normalize(delta));
   vec2 local=polar(v);
   local.y=clamp(local.y*.5,.006,.494)+(arch?.5:0.);
   vec3 steel=textureLod(plazaTex,local,0.).rgb;
   float score=step(.976,fract(atan(delta.z,delta.x)*2.54648));
   vec3 film=vec3(1.,1.,1.)-vec3(.17,.28,.42)*dusk;
   outgoingLight=(steel*1.06+vec3(.15,.17,.21))*(1.-.81*night)*film*(1.-score*.22);
  }
 }
 if(styleId==2. && timeMode>.5){
  #ifdef RESIDENCE_PANES
  ${paneLight}
  #else
  float lit=shash(floor(vec2((ground.x*.89+ground.y)/3.,pWorld.y/3.65)));
  outgoingLight+=vec3(1.1,.63,.28)*smoothstep(.43,.57,lit)*(.17*dusk+.59*night);
  #endif
 }
} else if(styleId==13.) {
 // The Flame of Thought has a lacquered stainless steel surface.
 vec3 gloss=reflect(viewDir,normW);
 vec3 highlight=texture2D(skyTex,polar(gloss)).rgb*smoothstep(.004,.32,gloss.y);
 float fresnel=pow(clamp(1.-abs(dot(viewDir,normW)),0.,1.),3.);
 outgoingLight=outgoingLight*1.21+vec3(.134,.002,.001)+highlight*(.036+.26*fresnel)*(1.-night*.96);
} else if(styleId==4. || styleId==11.){
 float longWave=valueNoise(ground*vec2(.45,1.3)+vec2(.091,-.246)*waterClock);
 float rip=mix(valueNoise(ground*vec2(1.36,8.1)+vec2(.22,.55)*waterClock),longWave,.24);
 float crossRip=valueNoise(ground*vec2(7.,1.88)+vec2(.53,.19)*waterClock);
 vec3 refl=reflect(viewDir,normalize(vec3((rip-.5)*.069,1.,(crossRip-.5)*.061)));
 vec3 waterSky=texture2D(skyTex,polar(vec3(refl.x,abs(refl.y),refl.z))).rgb;
 vec3 pond=outgoingLight*vec3(.59,.86,.71);
 if(reliefOn>.5 && styleId==4.) {
   // Donghu appears greener in the school photographs. Scatter warm, turbid
   // light through its shallows and preserve the blue reflection at low angles.
   float drift=.64*valueNoise(ground*.056)+.36*valueNoise(ground*.214);
   pond=outgoingLight*mix(vec3(2.18,.785,.204),vec3(3.01,1.06,.388),drift);
   pond*=.95+.06*longWave;
 }
 outgoingLight=mix(pond,waterSky*(1.-night*.96),.028+.159*pow(1.-abs(viewDir.y),4.));
 if(mirrorReady>.5 && pWorld.y<.32) {
  vec4 p=lakeProject*vec4(pWorld.x,-pWorld.z,0.,1.);
  vec2 q=p.xy/p.w;
  q+=vec2((crossRip-.5)*.0042,(rip-.5)*.017+(longWave-.5)*.003);
  vec3 wet=texture2D(lakeMirror,clamp(q,.002,.998)).rgb;
  float reflectance=pow(1.-abs(viewDir.y),3.);
  outgoingLight=mix(outgoingLight,wet*vec3(.93,1.,.96),.116+.466*reflectance);
 }
 outgoingLight*=.86+rip*.26;
 if(styleId==4.)outgoingLight*=.48+.52*contact;
} else if(styleId==7.){
 vec2 gv=vec2(dot(ground,vec2(-normW.z,normW.x))*.34,pWorld.y/3.1);
 float wall=step(.26,fract(gv.x))*step(.29,fract(gv.y))*step(abs(normW.y),.5);
 float rnd=shash(floor(gv));
 outgoingLight*=1.-wall*(.54+rnd*.28);
 outgoingLight*=.68+.29*smoothstep(.1,10.,pWorld.y);
 outgoingLight*=.98-.22*step(.923,fract(gv.x/3.));
 outgoingLight+=vec3(.79,.42,.2)*wall*step(.82,rnd)*night;
 outgoingLight*=vec3(.84,.91,.99);
} else if(styleId==9.){
 float n=valueNoise(ground*.009)*.39+valueNoise(ground*.03)*.19;
 float undergrowth=texture2D(detailTex,ground*.021).g;
 outgoingLight*=vec3(.71,.89,1.08)*(.48+n+grain*.08+undergrowth*.91);
} else if(styleId==12.){
 vec2 uv=vec2(pWorld.z,pWorld.y);
 float band=valueNoise(uv*2.)*.36+valueNoise(uv*13.)*.19+grain*.06;
 float vein=1.-smoothstep(0.,.043,abs(sin(uv.x*7.+band*4.+uv.y*1.21)));
 vec3 rock=texture2D(detailTex,(wallUV+vec2(.237,.37))*.298).rgb;
 outgoingLight*=rock*vec3(2.47,3.47,6.55);
 outgoingLight*=vec3(.78+band,.68+band,.56+band*1.2)*(1.-vein*.34);
} else if(styleId==15.) {
 // Small, vertically laid exterior tiles fitted to the dining hall.
 vec2 pair=wallUV*vec2(11.75,6.35);
 vec2 fw=fwidth(pair);
 vec2 edge=smoothstep(vec2(.0),fw+vec2(.039,.018),abs(fract(pair)-.5));
 float grout=1.-min(edge.x,edge.y);
 float tile=shash(floor(pair));
 outgoingLight*=mix(.97,1.015+.063*(tile-.67)-.31*grout,1.-smoothstep(.17,.71,max(fw.x,fw.y)));
 outgoingLight*=.864+.121*contact+.023*valueNoise(wallUV);
} else if(styleId==10.) {
 outgoingLight+=vec3(1.,.69,.34)*(.19+night*2.);
} else {
 outgoingLight*=.952+.089*grain;
 if(styleId==0.)outgoingLight*=mix(1.,texture2D(detailTex,(abs(normW.y)>.8?ground:wallUV)*.147).g*4.46,nearby*.34);
 vec2 tiles=vec2((pWorld.x+pWorld.z)*1.44,pWorld.y*2.14);
 float joints=smoothstep(.015,.045,min(fract(tiles.x),fract(tiles.y)));
 outgoingLight*=mix(.964,1.,joints);
 if(pWorld.y<12. && length(ground-vec2(354.,-5.5))<21.)outgoingLight+=diffuseColor.rgb*night*.59;
 outgoingLight*=mix(.56+.44*contact,1.,smoothstep(.1,4.,above));
}
// The walk and the station views use the same camera. Match indirect and
// direct response separately, measured on the Cycles material passes.
// Keep the lighting of other districts, night windows and sunset intact.
if(reliefOn>.5 && timeMode<.5 && nearby>.001 &&
   (styleId==0.||styleId==1.||styleId==2.||styleId==3.||styleId==5.||styleId==6.||styleId==14.)) {
 float district=min(length(ground-vec2(25.,-280.)),length(ground-vec2(-181.,-207.)));
 district=min(district,length(ground-vec2(-54.,-349.)));
 float coverage=(1.-smoothstep(52.,128.,district))*nearby;
 if(coverage>.001) {
   vec3 directIrradiance=reflectedLight.directDiffuse/max(diffuseColor.rgb,vec3(.004));
   float day=smoothstep(.045,.75,dot(directIrradiance,vec3(.25,.60,.15)));
   vec3 response=vec3(1.);
   if(styleId==5.) {
     response=mix(vec3(1.19,1.27,1.30),vec3(1.45,1.50,1.56),day);
   } else if(styleId==6.) {
     response=mix(vec3(1.32,1.31,1.35),vec3(1.08,1.14,1.26),day);
   } else if(styleId==14.) {
     response=vec3(.11,.19,.20);
     diffuseColor.a=mix(diffuseColor.a,.54,coverage);
   } else if(styleId==2.) {
     response=mix(vec3(.31,.40,.42),vec3(1.18,1.56,1.79),day);
   } else if(styleId==3.) {
     response=vec3(.41,.39,.45);
   } else if(styleId==1.) {
     response=mix(vec3(.88,.91,1.14),vec3(1.56,1.43,2.44),day);
   } else if(styleId==0.) {
     float floorBounce=smoothstep(1.6,11.,above);
     response=mix(mix(vec3(.67,.72,.72),vec3(.91,.99,1.),floorBounce),vec3(1.24,1.30,1.44),day);
     if(abs(normW.y)>.88)response*=mix(.82,.91,day);
     if(abs(normW.y)>.88 && above<.171 && above>.082 && diffuseColor.r>.38) {
       // Road paint fades into the aggregate. High frequencies are tied to
       // world metres so a white stripe does not shimmer as the camera moves.
       float wear=valueNoise(ground*2.71);
       float scuff=(.52+.29*wear+.17*grain);
       if(diffuseColor.b<.37) {
         vec3 plastered=mix(outgoingLight,vec3(dot(outgoingLight,vec3(.26,.60,.14))),.52);
         outgoingLight=mix(outgoingLight,plastered,coverage);
         response=vec3(.99,1.025,1.095)*scuff;
       }else response=mix(vec3(1.41,1.4,1.43),vec3(.84,.89,1.04),day)*scuff;
     }
   }
   outgoingLight*=mix(vec3(1.),response,coverage);
 }
}
outgoingLight+=diffuseColor.rgb*vec3(.87,.52,.25)*localLight*(.23*dusk+1.04*night)*(1.-smoothstep(.1,9.,above));
${boothLighting}
${spill}
if(styleId==3.&&distance(ground,vec2(354.,-5.5))<23.)outgoingLight+=vec3(.14,.20,.30)*night;
if(styleId==4.)outgoingLight+=vec3(.09,.17,.17)*localLight*night;
`
const fog = `
float distanceFog=length(pWorld-cameraPosition);
float low=1.-smoothstep(0.,580.,cameraPosition.y);
float f=1.-exp(-pow(distanceFog*(.00031+.00037*low),2.2));
float rim=length(pWorld.xz-vec2(0.,-100.));
float distant=1.-exp(-max(0.,distanceFog-260.)*.00051);
float edge=smoothstep(480.,1250.,rim);
f=mix(f,distant,edge);
if(styleId==9. || styleId==11.)f=distant;
if(styleId!=11.)f=mix(f,.78,smoothstep(580.,1050.,rim)*.61*(1.-smoothstep(1380.,2950.,rim)));
if(styleId==7.||styleId==8.)f+=.165;
if(rim>4200.)f=mix(f,1.,smoothstep(4200.,6930.,rim));
gl_FragColor.rgb=mix(gl_FragColor.rgb,fogColor,clamp(f,0.,1.));
`
const loader = new T.TextureLoader()
const textureTypes = {
  grass: 'grass',
  hills: 'grass',
  mulch: 'grass',
  stone: 'plaster',
  asphalt: 'asphalt',
  paving: 'paving',
  granite: 'sandstone',
}
async function surfaceTextures() {
  const result = {}
  await Promise.all(
    [...new Set(Object.values(textureTypes))].map(async (name) => {
      const tex = await loader.loadAsync(asset('/materials/' + name + '.webp'))
      tex.wrapS = tex.wrapT = T.RepeatWrapping
      tex.colorSpace = T.SRGBColorSpace
      tex.anisotropy = 4
      result[name] = tex
    }),
  )
  return result
}
const meshLoader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
export class World {
  constructor(container) {
    this.renderer = new T.WebGLRenderer({
      // AmbientPass resolves the multisampled colour and depth in its own target.
      antialias: false,
      powerPreference: 'high-performance',
      alpha: false,
    })
    const renderer = this.renderer
    this.post = new AmbientPass(renderer)
    this.el = renderer.domElement
    this.el.setAttribute(
      'aria-label',
      '三维校园，拖动旋转、滚轮缩放，双击地面移动视角',
    )
    this.el.tabIndex = 0
    this.scene = new T.Scene()
    this.scene.background = new T.Color('#accaeb')
    this.scene.fog = new T.FogExp2(0xc1dce9, 0.00047)
    this.camera = new T.PerspectiveCamera(40, 1, 0.41, 14900)
    this.camera.position.set(780, 480, 200)
    this.mobile = matchMedia('(max-width:760px)').matches
    this.quality = new MotionQuality()
    this.motionScale = this.quality.scale
    this.lookAxis = new T.Vector3()
    container.append(this.el)
    this.controls = new OrbitControls(this.camera, this.el)
    const c = this.controls
    c.minDistance = 9
    c.maxDistance = 1380
    c.minPolarAngle = 0.01
    c.maxPolarAngle = Math.PI * 0.769
    c.zoomSpeed = 1.18
    c.panSpeed = 0.93
    c.rotateSpeed = 0.62
    c.screenSpacePanning = false
    this.reduced = matchMedia('(prefers-reduced-motion: reduce)').matches
    c.enableDamping = !this.reduced
    c.dampingFactor = 0.15
    c.addEventListener('change', () => {
      this.dirty = true
    })
    c.addEventListener('start', () => {
      this.interacting = true
      this.stop()
    })
    c.addEventListener('end', () => {
      this.interacting = false
    })
    this.scene.add(
      (this.fill = new T.HemisphereLight()),
      (this.sun = new T.DirectionalLight()),
      this.sun.target,
    )
    renderer.shadowMap.enabled = true
    renderer.shadowMap.type = T.PCFShadowMap
    renderer.shadowMap.autoUpdate = false
    this.sun.castShadow = true
    const shadow = this.sun.shadow
    const mapSize = Math.min(
      this.mobile ? 2048 : 4096,
      renderer.capabilities.maxTextureSize,
    )
    shadow.mapSize.set(mapSize, mapSize)
    Object.assign(shadow.camera, {
      left: -630,
      right: 630,
      top: 630,
      bottom: -630,
      near: 30,
      far: 2400,
    })
    shadow.camera.updateProjectionMatrix()
    shadow.normalBias = 0.165
    shadow.bias = -0.00012
    shadow.radius = 1.47
    this.mirror = new Reflector(new T.PlaneGeometry(1, 1), {
      textureWidth: this.mobile ? 320 : 640,
      textureHeight: this.mobile ? 320 : 440,
      multisample: 0,
    })
    this.mirror.rotation.x = -Math.PI / 2
    if (!renderer.extensions.has('EXT_color_buffer_float'))
      this.mirror.getRenderTarget().texture.type = T.UnsignedByteType
    this.shared = {
      probeReady: { value: 0 },
      probes: { value: sites.map((p) => new T.Vector3(...p)) },
      glassReady: { value: 0 },
      glassAtlas: { value: null },
      waterClock: { value: 0 },
      plazaTex: { value: null },
      lakeMirror: { value: null },
      lakeProject: this.mirror.material.uniforms.textureMatrix,
      mirrorReady: { value: 0 },
      lightMapCampus: { value: null },
      horizon: { value: this.scene.fog.color },
      timeMode: { value: 0 },
      groundMap: { value: null },
      streetOn: { value: 0 },
      streetVisibility: { value: null },
      lightPools: { value: null },
      lampsOn: { value: 0 },
      hasRooms: { value: 0 },
      windowField: { value: null },
      gradeMap: { value: null },
      reliefOn: { value: 0 },
      span: { value: 1408 },
      skyTex: { value: null },
    }
    const sky = new T.Mesh(
      new T.SphereGeometry(12600, 52, 27),
      new T.ShaderMaterial({
        side: T.BackSide,
        depthWrite: false,
        uniforms: this.shared,
        vertexShader:
          'varying vec3 d; void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
        fragmentShader: `varying vec3 d;uniform sampler2D skyTex;uniform float timeMode;uniform vec3 horizon;
   void main(){
    vec3 dir=normalize(d);
    vec2 uv=vec2(atan(dir.x,dir.z)*.15915494+.5,.5+asin(dir.y)*.31830989);
    vec3 col=textureLod(skyTex,uv,0.3).rgb;
    float clear=smoothstep(.045,.32,col.b-col.r);
    col=mix(col,col*vec3(.82,1.23,1.14)+vec3(.004,.022,.02),clear*.75);
    float dusk=1.-abs(1.-timeMode);
    col=mix(col,col*vec3(1.1,.68,.56)+vec3(.36,.12,.028)*pow(1.-abs(dir.y),4.),max(0.,dusk));
    col=mix(col,col*vec3(.026,.046,.12),smoothstep(1.,2.,timeMode));
    col=mix(horizon,col*1.46,smoothstep(.026,.28,dir.y));gl_FragColor=vec4(col,1.);
    #include <colorspace_fragment>
   }`,
      }),
    )
    this.scene.add(sky)
    this.sky = sky
    this.materialsReady = surfaceTextures().then((textures) => {
      this.textures = textures
    })
    this.skyReady = loader.loadAsync(asset('/sky.webp')).then((tex) => {
      tex.wrapS = T.RepeatWrapping
      tex.colorSpace = T.SRGBColorSpace
      this.shared.skyTex.value = tex
    })
    this.light(0)
    this.resize()
    window.addEventListener('resize', () => this.resize())
    this.el.addEventListener('dblclick', (ev) => this.recenter(ev))
    this.dirty = true
  }
  resize() {
    const before = this.mobile
    this.mobile = innerWidth <= 760
    this.fullRatio = Math.min(
      devicePixelRatio,
      this.mobile ? 1.7 : 1.8,
      Math.sqrt(4400000 / (innerWidth * innerHeight)),
    )
    this.renderer.setPixelRatio(this.fullRatio)
    this.renderer.setSize(innerWidth, innerHeight)
    this.camera.aspect = innerWidth / innerHeight
    this.camera.fov =
      !this.walk?.active && !this.framed && this.restoredFov
        ? this.restoredFov
        : this.lens(this.framed)
    this.camera.updateProjectionMatrix()
    if (before !== this.mobile && !this.walk?.active && this.framed)
      this.goto(this.framed, 0)
    this.dirty = true
  }
  lens(view) {
    if (this.walk?.active) {
      if (this.walk.zoom) {
        const [, y] = tangents(this.camera.aspect, this.walk.zoom)
        return 2 * T.MathUtils.radToDeg(Math.atan(y))
      }
      // Match the visible field of the 18.9 mm, 4:3 path camera as it fills
      // the screen. Keep peripheral vision on ultra-wide monitors.
      const aspect = Math.max(4 / 3, this.camera.aspect)
      return Math.max(
        48,
        2 * T.MathUtils.radToDeg(Math.atan(18 / 18.9 / aspect)),
      )
    }
    if (view?.reference) {
      const { width, height, lens } = view.reference
      // A phone fills the frame vertically. A wide monitor keeps the
      // calibrated horizontal angle instead of moving the camera away.
      const ratio = Math.max(width / height, Math.min(2.2, this.camera.aspect))
      return 2 * T.MathUtils.radToDeg(Math.atan(18 / lens / ratio))
    }
    // Match the horizontal field of view of the reference photographs.
    // A vertical phone crops the sides and keeps the height of the façade.
    const focal =
      this.key === 'east' &&
      { 7: 25.65, 22: 27.15, 26: 26.032, 27: 17.69 }[view?.id]
    if (focal) {
      const referenceAspect = view.id === 7 ? 16 / 9 : 1.5
      return (
        2 *
        T.MathUtils.radToDeg(
          Math.atan(
            18 /
              focal /
              Math.min(
                1.91,
                Math.max(referenceAspect * 0.92, this.camera.aspect),
              ),
          ),
        )
      )
    }
    return this.mobile ? 53 : 40
  }
  loadLamps() {
    if (
      !this.shared.reliefOn.value ||
      this.shared.timeMode.value < 0.5 ||
      this.afterDark
    )
      return
    const source = this.model
    if (
      this.rooms?.length &&
      !this.shared.hasRooms.value &&
      !navigator.connection?.saveData &&
      (navigator.deviceMemory || 4) > 2
    ) {
      this.shared.windowField.value = roomField(this.rooms)
      this.shared.hasRooms.value = 1
    }
    this.afterDark = roadLamps(this.renderer.capabilities.maxTextureSize)
      .then((texture) => {
        if (!texture) return
        if (this.model !== source) {
          texture.dispose()
          return
        }
        this.shared.lightPools.value = texture
        this.shared.lampsOn.value = 1
        this.dirty = true
      })
      .catch(() => {
        if (this.model === source) this.afterDark = null
      })
  }
  light(idx) {
    let p = presets[idx]
    this.shared.timeMode.value = idx
    this.loadLamps()
    this.sunVector = vec(p.sun)
    this.sun.position.copy(this.sunVector).add(this.sun.target.position)
    this.sun.color.setHex(p.color)
    this.sun.intensity = p.direct
    this.fill.color.setHex(p.sky)
    this.fill.groundColor.setHex(p.ground)
    this.fill.intensity = p.ambient
    this.scene.fog.color.setHex(p.fog)
    this.renderer.shadowMap.needsUpdate = true
    this.dirty = true
  }
  focusSun() {
    const p = this.camera.position
    const local = p.y - (this.relief?.height(p.x, -p.z) || 0)
    const span = local < 17 ? 78 : local < 58 ? 153 : local < 154 ? 312 : 665
    const step = span * 0.5
    const x = span > 620 ? 0 : Math.round(p.x / step) * step
    const z = span > 620 ? -48 : Math.round(p.z / step) * step
    const shadow = this.sun.shadow,
      c = shadow.camera
    const pos = this.sun.target.position
    if (c.right === span && x === pos.x && z === pos.z) return
    pos.set(x, 17, z)
    this.sun.position.copy(this.sunVector).add(pos)
    Object.assign(c, { left: -span, right: span, top: span, bottom: -span })
    c.updateProjectionMatrix()
    const footprint = (span * 2) / shadow.mapSize.x
    shadow.normalBias = footprint * 0.51
    shadow.bias = (-0.000122 * span) / 630
    shadow.radius = 1.37
    this.renderer.shadowMap.needsUpdate = true
  }
  async load(id, progress, current = () => true) {
    if (id === 'east' && !this.plaza) {
      this.plaza = loader
        .loadAsync(asset('/models/east-probes.webp'))
        .then((tex) => {
          tex.colorSpace = T.SRGBColorSpace
          tex.wrapS = T.RepeatWrapping
          this.shared.plazaTex.value = tex
          this.shared.probeReady.value = 1
        })
        .catch(() => {
          this.plaza = null
        })
    }
    if (id === 'east' && !this.panes) {
      this.panes = loader
        .loadAsync(asset('/models/east-glass.webp'))
        .then((tex) => {
          tex.colorSpace = T.SRGBColorSpace
          this.shared.glassAtlas.value = tex
          this.shared.glassReady.value = 1
        })
        .catch(() => {
          this.panes = null
        })
    }
    const [gl, occ, lights, relief, atlas, street] = await Promise.all([
      meshLoader.loadAsync(asset('/models/' + id + '.glb'), (e) =>
        progress?.(Math.min(0.94, e.loaded / (e.total || 11000000))),
      ),
      loader.loadAsync(asset('/models/' + id + '-occlusion.jpg')),
      loader.loadAsync(asset('/models/' + id + '-light.jpg')),
      loadRelief(id),
      treeAtlas(id),
      roadLight(id, this.renderer.capabilities.maxTextureSize).catch(
        () => null,
      ),
      this.skyReady,
      this.materialsReady,
      cycleSupport,
      this.plaza,
      this.panes,
    ])
    if (!current()) {
      atlas?.dispose()
      street?.dispose()
      relief?.texture.dispose()
      occ.dispose()
      lights.dispose()
      gl.scene.traverse((o) => {
        if (o.isMesh) {
          o.geometry.dispose()
          o.material.map?.dispose()
          o.material.dispose()
        }
      })
      return
    }
    if (this.model) {
      this.scene.remove(this.model)
      const stale = new Set()
      this.model.traverse((o) => {
        if (o.isMesh) {
          o.geometry.dispose()
          if (o.isInstancedMesh) o.dispose()
          o.customDepthMaterial?.dispose()
          stale.add(o.material)
        }
      })
      stale.forEach((m) => {
        m.map?.dispose()
        m.dispose()
      })
      this.shared.groundMap.value.dispose()
      this.shared.lightMapCampus.value.dispose()
    }
    this.key = id
    this.shared.windowField.value?.dispose()
    this.shared.windowField.value = null
    this.shared.hasRooms.value = 0
    this.rooms = []
    this.shared.lightPools.value?.dispose()
    this.shared.lightPools.value = null
    this.shared.lampsOn.value = 0
    this.afterDark = null
    this.shared.streetVisibility.value?.dispose()
    this.shared.streetVisibility.value = street
    this.shared.streetOn.value = street ? 1 : 0
    this.shared.span.value = id === 'east' ? 1408 : 1664
    this.relief?.texture.dispose()
    this.relief = relief
    this.shared.gradeMap.value = relief?.texture || null
    this.shared.reliefOn.value = relief ? 1 : 0
    this.shared.groundMap.value = occ
    this.shared.lightMapCampus.value = lights
    this.lake =
      id === 'north'
        ? null
        : vec(id === 'east' ? [14, 145, 0.21] : [85, -248, 0.225])
    this.mirror.position.y = this.lake?.y || 0
    this.mirror.updateMatrixWorld()
    this.avenue = assembleAvenue(gl.scene, atlas, this.shared)
    this.cycles = assembleCycles(gl.scene, this.shared)
    const cache = new Map(),
      shared = this.shared
    gl.scene.traverse((o) => {
      if (!o.isMesh) return
      if (o.isInstancedMesh && !o.material.name.startsWith('crown')) return
      const src = o.material,
        name = src.name,
        vegetation =
          name.startsWith('crown') || name === 'palm' || name === 'groundflora'
      const panes =
        id === 'east' && name === 'glass' && assignWindows(o, this.rooms)
      // Receive room spill only on the residential facades. The solid
      // return of B hides an older run of panels behind the new end wall.
      const receiver =
        id === 'east' &&
        name === 'stone' &&
        /柳园|均园/.test(o.name) &&
        !/端墙|保安亭|餐厅|社区入口|导视/.test(o.name)
      const cacheName = panes
        ? 'residential-glass'
        : receiver
          ? 'residential-walls'
          : name
      if (!cache.has(cacheName)) {
        const m = new T.MeshLambertMaterial({
          map: src.map || null,
          vertexColors: true,
          side: T.DoubleSide,
          alphaTest: vegetation ? 0.44 : 0,
        })
        if (name === 'kiosk') {
          m.transparent = true
          m.opacity = 0.38
          m.depthWrite = false
        }
        m.name = name
        // Static surface branches let the shader compiler discard unused maps.
        m.defines = {
          ...m.defines,
          styleId: '(' + styles.indexOf(name).toFixed(1) + ')',
          grove: (name === 'palm' ? 2 : +vegetation).toFixed(1),
        }
        if (panes) m.defines.RESIDENCE_PANES = 1
        if (receiver) m.defines.RESIDENCE_WALLS = 1
        if (m.map) {
          m.map.anisotropy = 2
          m.map.colorSpace = T.SRGBColorSpace
        }
        m.onBeforeCompile = (shader) => {
          Object.assign(shader.uniforms, shared, {
            detailTex: { value: this.textures[textureTypes[name]] || null },
          })
          shader.vertexShader =
            vertPars +
            '\n' +
            shader.vertexShader.replace(
              '#include <worldpos_vertex>',
              `#include <worldpos_vertex>
      #ifdef USE_INSTANCING
        pWorld=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;
        nWorld=normalize(mat3(modelMatrix*instanceMatrix)*normal);
      #else
        pWorld=(modelMatrix*vec4(transformed,1.)).xyz;
        nWorld=normalize(mat3(modelMatrix)*normal);
      #endif`,
            )
          if (panes) {
            shader.vertexShader =
              'attribute vec4 windowState; varying vec4 vWindow;\n' +
              shader.vertexShader.replace(
                '#include <begin_vertex>',
                '#include <begin_vertex>\n vWindow = windowState;',
              )
            shader.fragmentShader =
              'varying vec4 vWindow;\n' + shader.fragmentShader
          }
          if (name === 'lime') {
            // Site-specific trunks are separate from the instanced avenues.
            shader.fragmentShader = shader.fragmentShader.replace(
              '#include <color_fragment>',
              '#include <color_fragment>\n diffuseColor.rgb=vec3(.528,.546,.55)+diffuseColor.rgb*.79;',
            )
          }
          shader.fragmentShader =
            fragPars +
            shader.fragmentShader
              .replace(
                '#include <opaque_fragment>',
                surface + '\n#include <opaque_fragment>',
              )
              .replace('#include <fog_fragment>', fog)
        }
        m.customProgramCacheKey = () =>
          name === 'lime' ? 'trunk-paint' : 'campus'
        cache.set(cacheName, m)
      }
      o.material = cache.get(cacheName)
      o.castShadow =
        !o.isInstancedMesh &&
        !['asphalt', 'water', 'grass', 'hills', 'paving', 'reservoir'].includes(
          name,
        )
      o.receiveShadow = !vegetation || name === 'groundflora'
      src.dispose()
    })
    this.water = cache.get('water')
    this.shared.waterClock.value = 0
    this.shore =
      id === 'east' ? new Lakeshore(gl.scene, this.shared.waterClock) : null
    this.woods = prepareWoods(gl.scene)
    this.details = prepareDetails(gl.scene)
    this.scene.add(gl.scene)
    this.model = gl.scene
    this.loadLamps()
    this.framed = null
    this.renderer.shadowMap.needsUpdate = true
    this.dirty = true
  }
  stop() {
    this.flight = null
    this.framed = null
    this.onstop?.()
  }
  restore({ eye, aim, fov }) {
    this.stop()
    this.restoredFov = fov || null
    this.camera.fov = fov || this.lens(null)
    this.camera.updateProjectionMatrix()
    this.controls.enableDamping = false
    this.controls.update()
    this.controls.enableDamping = !this.reduced
    this.setPose(vec(eye), vec(aim))
  }
  goto(view, duration = 1500) {
    this.restoredFov = null
    this.framed = view
    if (!this.walk?.active) {
      this.camera.fov = this.lens(view)
      this.camera.updateProjectionMatrix()
    }
    const eye = vec(view.eye),
      target = vec(view.aim)
    if (
      this.mobile &&
      !view.reference &&
      !(this.key === 'east' && [7, 22, 26, 27].includes(view.id))
    ) {
      eye
        .sub(target)
        .multiplyScalar(view.fit || 1.48)
        .add(target)
      if (view.mobile) eye.copy(vec(view.mobile))
    }
    const start = this.camera.position.clone(),
      focus = this.controls.target.clone()
    this.controls.enableDamping = false
    this.controls.update()
    this.controls.enableDamping = !this.reduced
    if (!duration || this.reduced) {
      this.flight = null
      this.setPose(eye, target)
      return
    }
    this.flight = {
      start,
      focus,
      eye,
      target,
      since: performance.now(),
      duration,
    }
  }
  setPose(eye, target) {
    this.camera.position.copy(eye)
    this.controls.target.copy(target)
    this.controls.maxPolarAngle = Math.PI * 0.769
    this.controls.update()
    this.dirty = true
  }
  recenter(ev) {
    if (this.walk?.active) return
    const r = new T.Raycaster()
    r.setFromCamera(
      new T.Vector2(
        (2 * ev.clientX) / innerWidth - 1,
        1 - (2 * ev.clientY) / innerHeight,
      ),
      this.camera,
    )
    const hit = r.ray.intersectPlane(
      new T.Plane(new T.Vector3(0, 1, 0), 0),
      new T.Vector3(),
    )
    if (!hit || hit.length() > 680) return
    // Intersect the local slopes, not an imaginary horizontal street under them.
    if (this.relief) {
      const plane = new T.Plane(new T.Vector3(0, 1, 0), 0)
      for (let i = 0; i < 4; i++) {
        plane.constant = -this.relief.height(hit.x, -hit.z)
        if (!r.ray.intersectPlane(plane, hit)) return
      }
    }
    this.stop()
    const dir = this.camera.position.clone().sub(this.controls.target)
    const eye = dir.multiplyScalar(0.56).add(hit)
    if (this.reduced) {
      this.setPose(eye, hit)
      return
    }
    this.flight = {
      start: this.camera.position.clone(),
      focus: this.controls.target.clone(),
      eye,
      target: hit,
      since: performance.now(),
      duration: 700,
    }
  }
  update(now) {
    const c = this.controls,
      f = this.flight
    if (f) {
      const t = T.MathUtils.clamp((now - f.since) / f.duration, 0, 1)
      const a = t * t * t * (10 + t * (-15 + 6 * t))
      c.target.lerpVectors(f.focus, f.target, a)
      this.camera.position.lerpVectors(f.start, f.eye, a)
      if (!f.linear)
        this.camera.position.y +=
          Math.sin(a * Math.PI) *
          Math.min(116, 0.25 * f.eye.distanceTo(f.start))
      if (t === 1) this.flight = null
      this.dirty = true
    }
    if (this.walk?.active) {
      this.walk.update(now)
    } else {
      c.target.clamp(new T.Vector3(-635, 0, -635), new T.Vector3(635, 120, 505))
      const p = this.camera.position
      const floor = (this.relief?.height(p.x, -p.z) || 0) + 1.31
      c.maxPolarAngle = Math.acos(
        T.MathUtils.clamp(
          (floor - c.target.y) /
            Math.max(c.minDistance, p.distanceTo(c.target)),
          -0.746,
          0.99,
        ),
      )
      c.update()
    }
    if (!this.model) return false
    if (this.relief && !this.walk?.active) {
      const pos = this.camera.position
      const minY = this.relief.height(pos.x, -pos.z) + 1.32
      if (pos.y < minY) pos.y = minY
    }
    const move =
      (f && f.duration > 90 && this.flight !== null) ||
      this.interacting ||
      this.walk?.moving
    if (this.shore?.update(this, now, move)) this.dirty = true
    if (!this.dirty && (!this.quick || move || now < this.refineAt))
      return false
    // Cap moving pixels and adapt to long frames. At rest redraw once at full resolution.
    const quick = Boolean(move && !this.renderer.shadowMap.needsUpdate)
    if (quick) {
      this.motionScale = this.quality.sample(now, this.quick)
      this.refineAt = now + 100
    }
    if (this.quick && !quick) this.renderer.shadowMap.needsUpdate = true
    this.quick = quick
    this.details(this.camera.position, quick)
    if (this.cycles || this.avenue) {
      const axis = this.camera.getWorldDirection(this.lookAxis)
      const t = Math.tan((this.camera.fov * Math.PI) / 360) / this.camera.zoom
      const cone = Math.cos(
        Math.atan(t * Math.hypot(1, this.camera.aspect)) + 0.16,
      )
      const reach = this.mobile ? (quick ? 34 : 58) : quick ? 42 : 69
      this.cycles?.(this.camera.position, axis, cone, quick)
      this.avenue?.(this.camera.position, reach, axis, cone)
    }
    const travelRatio = Math.min(
      this.mobile ? 1.13 : 1.18,
      Math.sqrt(1380000 / (innerWidth * innerHeight)),
    )
    const dpr = quick
      ? Math.min(this.fullRatio, travelRatio * this.motionScale)
      : this.fullRatio
    if (this.renderer.getPixelRatio() !== dpr) this.renderer.setPixelRatio(dpr)
    if (!quick || this.walk?.active) this.focusSun()
    const location = this.camera.position
    this.camera.near = Math.max(
      0.136,
      Math.min(
        45,
        (location.y - (this.relief?.height(location.x, -location.z) || 0)) *
          0.071,
      ),
    )
    this.camera.updateProjectionMatrix()
    this.sky.position.copy(this.camera.position)
    this.camera.updateMatrixWorld()
    this.shared.mirrorReady.value = 0
    if (
      this.lake &&
      (!quick || (this.motionScale > 0.9 && !this.mobile)) &&
      this.camera.position.distanceTo(this.lake) < 382 &&
      (this.walk?.active
        ? this.camera.position
        : this.controls.target
      ).distanceTo(this.lake) < 165
    ) {
      this.shared.lakeMirror.value = null
      // Do not reflect the quantized surface into itself at shallow viewing angles.
      if (this.water) this.water.visible = false
      this.woods?.(null)
      this.mirror.onBeforeRender(this.renderer, this.scene, this.camera)
      if (this.water) this.water.visible = true
      this.shared.lakeMirror.value = this.mirror.getRenderTarget().texture
      this.shared.mirrorReady.value = 1
    }
    this.woods?.(this.camera)
    this.post.draw(this, quick)
    this.dirty = false
    return true
  }
  project(pos) {
    const p = vec(pos).project(this.camera)
    return [((p.x + 1) * innerWidth) / 2, ((1 - p.y) * innerHeight) / 2, p.z]
  }
}
