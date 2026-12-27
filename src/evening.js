import { Data3DTexture, RedFormat, LinearFilter } from 'three'

// Voxelise only the pane centres that are emitting. Two local volumes
// share the same R8 texture, leaving a dark band between the districts.
export function roomField(rooms) {
  const width = 160,
    height = 128,
    depth = 152
  const data = new Uint8Array(width * height * depth)
  for (const [x, y, z, level] of rooms) {
    const north = x > -104 && y > 240
    const scale = north ? 0.8 : 0.66666667
    const a = (x + (north ? 104 : 224)) * scale - 0.5
    const b = (y - (north ? 240 : 90)) * scale - 0.5
    const c = z + (north ? 0 : 108) - 0.5
    const left = Math.max(0, Math.ceil(a - 3)),
      right = Math.min(width - 1, a + 3)
    const low = Math.max(0, Math.ceil(b - 3)),
      high = Math.min(height - 1, b + 3)
    for (
      let k = Math.max(0, Math.ceil(c - 3));
      k <= Math.min(depth - 1, c + 3);
      k++
    ) {
      const dz = (k - c) * (k - c) * 0.18
      for (let j = low; j <= high; j++) {
        const yz = dz + ((j - b) * (j - b) * 0.14) / (scale * scale)
        if (yz >= 1) continue
        let t = (k * height + j) * width + left
        for (let i = left; i <= right; i++, t++) {
          const factor = 1 - yz - ((i - a) * (i - a) * 0.14) / (scale * scale)
          if (factor > 0)
            data[t] = Math.min(
              255,
              data[t] + Math.round(level * factor * factor),
            )
        }
      }
    }
  }
  const field = new Data3DTexture(data, width, height, depth)
  field.format = RedFormat
  field.minFilter = field.magFilter = LinearFilter
  field.unpackAlignment = 1
  field.needsUpdate = true
  return field
}

export const spill = /* glsl */ `
#ifdef RESIDENCE_WALLS
if (hasRooms>.5 && timeMode>.5) {
  vec2 s=ground*vec2(1.,-1.);
  bool north=s.x>-104. && s.y>240.;
  vec2 pos=north?(s-vec2(-104.,240.))*.8:(s-vec2(-224.,90.))*(2./3.);
  if(pos.x>0. && pos.x<160. && pos.y>0. && pos.y<128. && pWorld.y>1. && pWorld.y<(north?104.:40.)){
    vec3 uv=vec3(pos,pWorld.y+(north?0.:108.))/vec3(160.,128.,152.);
    // Compare the two sides of the surface. A room fully behind a
    // plaster wall should not project a bright spot on its outer face.
    vec3 n=normW*(gl_FrontFacing?1.:-1.);
    vec3 offset=vec3(n.x,-n.z,n.y)*vec3(vec2(north?.8:(2./3.)),1.)*1.04/vec3(160.,128.,152.);
    float outFlux=texture(windowField,uv+offset).r;
    float backFlux=texture(windowField,uv-offset).r;
    float incidence=smoothstep(-.02,.48,outFlux-backFlux);
    float wall=.054*texture(windowField,uv).r+outFlux*(.13+incidence*.77);
    float scatter=.28+.72*smoothstep(.11,.79,dot(diffuseColor.rgb,vec3(.21,.72,.07)));
    vec3 warm=mix(vec3(1.,.809,.585),vec3(1.,.67,.302),smoothstep(32.,58.,pWorld.y));
    outgoingLight+=diffuseColor.rgb*warm*wall*(.15*dusk+.86*night)*scatter;
  }
}
#endif
`

export const boothLighting = /* glsl */ `
if(timeMode>.5 && reliefOn>.5 && above<4.4 && (styleId==0. || styleId==3. || styleId==14.)){
  bool isJun=ground.x<0.;
  vec2 rel=ground*vec2(1.,-1.)-(isJun?vec2(-202.51,226.79):vec2(35.57,285.36));
  if(dot(rel,rel)<13.){
    float z=pWorld.y-(isJun?10.67137:4.87452);
    float a=isJun?.256:-1.71;
    vec2 axis=vec2(cos(a),sin(a));
    vec2 p=vec2(dot(rel,axis),dot(rel,vec2(-axis.y,axis.x)));
    // Eight downlights inside the cabin and the three narrow canopy strips.
    vec2 nearLamp=vec2(min(abs(p.x-.33),abs(p.x-1.23)),abs(abs(p.y)-.92));
    nearLamp.x=min(nearLamp.x,min(abs(p.x+.52),abs(p.x+1.23)));
    vec2 edge=abs(p)-vec2(1.62,1.251);
    float inside=1.-smoothstep(-.21,.032,max(edge.x,edge.y));
    float cover=(1.-smoothstep(2.54,2.66,z))*smoothstep(-.12,.27,z);
    float dz=2.525-z;
    float down=.63/(.43+dot(nearLamp,nearLamp)+.67*dz*dz);
    float front=min(abs(p.y+1.795),abs(abs(p.x)-(isJun?2.05:2.37)));
    float visor=(1.-smoothstep(.35,1.21,front))*(1.-smoothstep(1.36,2.08,p.y));
    float falloff=1.-smoothstep(2.2,3.47,length(p));
    float trimmed=(1.-smoothstep(3.05,3.18,z))*smoothstep(-.1,.32,z);
    float exterior=.095+.81*visor/(.72+pow(abs(2.66-z),2.));
    float light=mix(exterior*trimmed,(.31+down)*cover,inside)*falloff;
    float facing=.74+.26*max(0.,normW.y);
    outgoingLight+=diffuseColor.rgb*vec3(.995,.816,.602)*light*facing*(.27*dusk+1.48*night);
    if(styleId==14.){
      outgoingLight+=vec3(.042,.034,.021)*cover*(.40*dusk+night);
      diffuseColor.a*=1.-.39*night;
    }
  }
}
`

// Small instanced objects receive a soft sample above their contacts. The
// nearest mip levels contain shadows cast by the objects themselves.
export function lampReceivers(shader, shared) {
  Object.assign(shader.uniforms, {
    lightPools: shared.lightPools,
    lampsOn: shared.lampsOn,
    timeMode: shared.timeMode,
  })
  shader.vertexShader =
    'varying vec3 vStreet;\n' +
    shader.vertexShader.replace(
      '#include <worldpos_vertex>',
      `#include <worldpos_vertex>
    #ifdef USE_INSTANCING
      vStreet=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;
    #else
      vStreet=(modelMatrix*vec4(transformed,1.)).xyz;
    #endif`,
    )
  if (!shader.fragmentShader.includes('uniform float timeMode;'))
    shader.fragmentShader = 'uniform float timeMode;\n' + shader.fragmentShader
  shader.fragmentShader =
    'varying vec3 vStreet; uniform sampler2D lightPools; uniform float lampsOn;\n' +
    shader.fragmentShader.replace(
      '#include <opaque_fragment>',
      `if (timeMode>.5 && lampsOn>.5 && vStreet.z < -156. && vStreet.x<75.) {
      bool west=vStreet.x < -123.;
      bool court=vStreet.x < -18. && !west;
      vec2 center=west?vec2(-181.,-207.):court?vec2(-54.,-349.):vec2(25.,-280.);
      float size=court?58.:84.;
      vec2 tile=west?vec2(1.,0.):court?vec2(0.,1.):vec2(0.);
      vec2 uv=(vStreet.xz-center)/size;
      float mask=1.-smoothstep(.436,.495,max(abs(uv.x),abs(uv.y)));
      vec3 worldNormal=normal*mat3(viewMatrix);
      float facing=.22+.70*max(0.,worldNormal.y)+.12*abs(worldNormal.x);
      if(mask>.0){
        float level=textureLod(lightPools,(tile+.5+uv)*.5,3.62).r;
        outgoingLight+=diffuseColor.rgb*vec3(1.,.67,.416)*mask*facing*level*level*(timeMode>1.5?1.93:.42);
      }
    }
    #include <opaque_fragment>`,
    )
}
