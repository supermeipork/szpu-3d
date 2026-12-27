// Use the bookmarks used by the player. The two introductory frames also serve
// as posters before the first MP4 packet has arrived.
import {readFileSync,mkdirSync} from 'node:fs'
import {chapters} from '../src/film.js'
import sharp from 'sharp'
const root='public/paths/'
mkdirSync(root,{recursive:true})
const paths=JSON.parse(readFileSync('build/paths.json','utf8'))
for (const [index,entry] of chapters.entries()) {
  const {slug:key,t,short}=entry
  const n=paths[key].frames.length-1
  const i=t>.995?n:Math.round(t*n)
  const p='build/runs/'+key+'-'+String(i).padStart(4,'0')+'.png'
  const image=sharp(p)
  const slot=index%4
  if(slot===0) await image.clone().resize(1200).webp({quality:91}).toFile(root+key+'-cover.webp')
  await image.resize(336,215,{fit:'cover'}).webp({quality:89}).toFile(root+key+slot+'.webp')
  console.log(short, i, t)
}
