import sharp from 'sharp'
import {approaches,makeRoute} from '../src/routes.js'
const root=process.argv[2]||'public'
const raster=async (id,scale)=>{
  const {data,info}=await sharp(root+'/models/east-'+id+'.png').greyscale().raw().toBuffer({resolveWithObject:true})
  const n=info.width
  return (x,y)=>data[Math.round(n/2-y*scale)*n+Math.round(n/2+x*scale)]
}
const ground=await raster('walk',2),grade=await raster('grade',1)
let failed=0
function check(name,sample,distance){
  const blocked=[]
  let span, last=0, step=0
  const points=[]
  for(let i=0;i<=2000;i++){
    const t=i/2000,[x,y]=sample(t)
    const h=ground(x,y),z=grade(x,y)
    const k=h+z*5
    if(h>182 || !Number.isFinite(k)){
      if(!span) {span=[x.toFixed(2),y.toFixed(2),t];blocked.push(span)}
      span[3]=t
    } else {
      if(i>0&&!span)step=Math.max(step,Math.abs(k-last))
      span=null
      last=k
    }
    if(i%200===0) points.push(k/100)
  }
  console.log(name,Math.round(distance)+'m',points.map(x=>x.toFixed(2)).join(' '),'max step',step,'cm',blocked)
  if(blocked.length||step>41) failed++
  if(name!=='passage' && points.at(-1)<points[0]+1.2) failed++
}
for(const name of Object.keys(approaches)){
  const a=makeRoute(name)
  check(name,a.sample,a.distance)
}
check('passage',t=>[-83.22+.984808*(11-18*t)+.173648,346.4-.173648*(11-18*t)+.984808],18)
if(failed)process.exitCode=1
