"""Verify that the stills, panorama tiles and encoded walks derive from one model.

A complete check needs the temporary render directory, intentionally excluded
from the public site and the portable source archive. A partial check reads
only finished, atomically renamed frames while Blender is running.
"""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image

cli=argparse.ArgumentParser()
cli.add_argument('folder',type=Path,nargs='?',default=Path('.'))
cli.add_argument('--partial',action='store_true')
cli.add_argument('--last',type=int,help='Only inspect this many most recent frame headers')
args=cli.parse_args()
site=args.folder
build=site/'build'
if args.last:assert args.partial and args.last>0
def checksum(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').digest()

def manifest(name):
    keys={}
    for line in (build/name).read_text().splitlines():
        digest,rel=line.split('  ',1)
        path=site/rel
        assert checksum(path).hex()==digest,path
        keys[rel]=digest
    return keys

sources=manifest('runs/model.sha256')
stills=manifest('current-stills.sha256')
assert sources['model/SZPU-east.blend']==stills['model/SZPU-east.blend']
poses=json.loads((build/'paths.json').read_text())
tiles=json.loads((build/'panorama/regions/tiles.json').read_text())
assert len(tiles)==8
def inspect(path,samples,shape=None):
    with Image.open(path) as im:
        assert im.format=='PNG' and im.mode=='RGB',path
        assert not shape or im.size==shape,(path,im.size,shape)
        assert im.info['File'].replace('\\','/').endswith('/model/SZPU-east.blend'),path
        assert int(im.info['cycles.ViewLayer.samples'])==samples,(path,im.info['cycles.ViewLayer.samples'])
        value=im.info['RenderTime']
        elapsed=0.
        for part in value.split(':'):
            elapsed=elapsed*60+float(part)
        if not args.partial:im.verify()
        return elapsed


photos=[site/k for k in stills if k.startswith('delivery/') and k.endswith('.png')]
assert len(photos)==16
for p in photos:inspect(p,96)
print('Model and 16 stills verified at 96 samples',flush=True)
sectors=0
for slug,group in poses.items():
    for stop in group['chapters']:
        tag=slug+'-'+str(stop['index']).zfill(4)
        for i,tile in enumerate(tiles):
            p=build/'panorama'/'regions'/(tag+'-'+str(i)+'.png')
            if args.partial and not p.exists():continue
            inspect(p,56,(tile['w'],tile['h']))
            sectors+=1
        if not args.partial:
            with Image.open(build/'panorama'/(tag+'.png')) as im:
                assert im.size==(6144,3072)
                im.verify()
print('Checked',sectors,'of 64 panorama tiles at 56 samples',flush=True)
if not args.partial:assert sectors==64
for slug,group in poses.items():
    count=len(group['frames'])
    assert count=={'willow':566,'jun':672}[slug]
    inputs=[build/'runs'/f'{slug}-{i:04d}.png' for i in range(count)]
    if args.partial:
        inputs=[p for p in inputs if p.exists()]
    total=len(inputs)
    if args.last:inputs=sorted(inputs,key=lambda p:p.stat().st_mtime)[-args.last:]
    chain=hashlib.sha256()
    times=[]
    for path in inputs:
        times.append(inspect(path,40,(1440,1080)))
        if not args.partial:chain.update(checksum(path))
    print(slug,total,'of',count,'frames',len(times),'checked at 40 samples,',
        round(sum(times)/max(1,len(times)),2),'s average for checked frames',flush=True)
    if args.partial:continue
    data=json.loads((build/'encoded'/(slug+'.json')).read_text())
    movie=site/'public/paths'/(slug+'.mp4')
    assert data['frames']==count and data['source_sha256']==chain.hexdigest()
    assert data['sha256']==checksum(movie).hex()
    assert data['bytes']==movie.stat().st_size
    print('Video matches source frames',slug,'SSIM',data['ssim'],flush=True)
print('Current headers OK' if args.partial else 'FRAMES PASS')

