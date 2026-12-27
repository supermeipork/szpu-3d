"""Non-destructive lighting and framing comparisons.

The reference and model are visually different objects. The values here are
diagnostics of framing, luminance distribution and local contrast only. They
must not be interpreted as a measure of physical reconstruction accuracy.
"""
from pathlib import Path
from io import BytesIO
import json,sys
import numpy as np
from PIL import Image
from unpack_survey import unpack
plates=json.loads(Path('src/plates.json').read_text())
catalog={p["slug"]:p for p in json.loads(Path("src/catalog.json").read_text())}
directory=Path(sys.argv[1]) if len(sys.argv)>1 else Path("delivery")
def sample(im):
    return np.asarray(im.convert('RGB').resize((300,200),Image.Resampling.LANCZOS),dtype=np.float32)
def report(src):
    lum=src@np.array([.2126,.7152,.0722],dtype=np.float32)
    q=np.percentile(lum,[10,50,90])
    mean=src.mean(axis=(0,1))
    return dict(rgb=np.round(mean).astype(int).tolist(),luma=np.round(q).astype(int).tolist(),
                sky=np.round(src[:40,82:216].mean(axis=(0,1))).astype(int).tolist())
rows={}
def distance(a,b):
    # Downsample into blocks without writing any derived images to disk.
    def cells(im,y,x):
        return im.reshape((y,200//y,x,300//x,3)).mean(axis=(1,3))
    return [round(float(np.abs(cells(a,y,x)-cells(b,y,x)).mean()),2) for y,x in [(1,1),(10,15),(50,75),(200,300)]]
for key,spec in plates.items():
    pic=directory/("西丽湖-"+spec["caption"]+".png")
    if not pic.exists():continue
    original=unpack(Path("public/survey")/(key+".glb"),catalog[key])[1]
    a,b=sample(Image.open(BytesIO(original))),sample(Image.open(pic))
    item=dict(original=report(a),render=report(b),difference=distance(a,b))
    print(key,item['difference'],flush=True)
    for group in ('original','render'): print('  ',group,*item[group].values(),flush=True)
    rows[key]=item
if len(sys.argv)>2:Path(sys.argv[2]).write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
