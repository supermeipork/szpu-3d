// Resolve subpixel foliage, spokes and rails in the existing final pass.
// The full multisampled desktop path bypasses this filter completely.
export const resolveEdges = /* glsl */ `
uniform float edgeGain;
float perceived(vec3 c){
  return sqrt(max(.0,dot(c,vec3(.2126,.7152,.0722))));
}
vec3 softenEdges(vec3 center) {
  vec2 x=vec2(stepUv.x,0.), y=vec2(0.,stepUv.y);
  vec3 l=texture2D(lit,v-x).rgb,r=texture2D(lit,v+x).rgb;
  vec3 u=texture2D(lit,v+y).rgb,d=texture2D(lit,v-y).rgb;
  float m=perceived(center);
  float a=perceived(l),b=perceived(r),c=perceived(u),e=perceived(d);
  float low=min(m,min(min(a,b),min(c,e)));
  float high=max(m,max(max(a,b),max(c,e)));
  float span=high-low;
  float threshold=max(.032,high*.102);
  if(span<=threshold)return center;
  float adaptive=smoothstep(threshold,threshold*2.6,span);
  // Follow a diagonal rather than blurring straight lines across the edge.
  vec2 gradient=vec2(b-a,c-e);
  float g=length(gradient);
  vec2 axis=vec2(-gradient.y,gradient.x)/max(.00001,g);
  vec2 tap=.78*axis*stepUv;
  vec3 tangent=.5*(texture2D(lit,v+tap).rgb+texture2D(lit,v-tap).rgb);
  vec3 average=(u+d+l+r)*.25;
  float impulse=smoothstep(.27,.8,abs(a+b+c+e-4.*m)*.25/span);
  float align=2.*abs(axis.x*axis.y);
  float weight=.18+.44*align;
  // A narrow line may have both edges inside the same pixel. Clamp the
  // correction on dark silhouettes to keep thin black rims legible.
  vec3 estimate=mix(center,tangent,weight);
  estimate=mix(estimate,average,.43*impulse);
  float limit=m<perceived(estimate)?.38:.62;
  float change=abs(m-perceived(estimate));
  float strength=min(1.,limit*span/max(.0001,change));
  return mix(center,estimate,adaptive*strength*edgeGain);
}
`
