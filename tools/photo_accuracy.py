"""Inspect native-camera Cycles output without modifying any photographs."""
from pathlib import Path
import numpy as np
from PIL import Image
import sys

for i,key in enumerate(('gate','willow','jun') if '--test' in sys.argv else ('gate','willow','jun','chongli','residence'),1):
    path=Path('build/'+('testfit-'+str(i) if '--test' in sys.argv else 'proof-'+key)+'.png')
    with np.load('build/fields/'+key+'.npz',allow_pickle=False) as data:
        raw=Image.open(data['photo'].item()).convert('RGB')
    img=Image.open(path)
    assert img.size==raw.size,path
    err=np.abs(np.array(img.convert("RGB"),dtype="i2")-np.array(raw))
    mae=float(err.mean())
    print(path.stem,raw.size,'RGB mean',round(mae,4),'99.8%',np.percentile(err,99.8),flush=True)
    assert mae<1.25,(path,mae)


    if '--motion' in sys.argv and key in ('gate','willow','jun'):
        moved=Image.open('build/proof-motion-'+key+'.png')
        assert moved.size==raw.size and moved.getchannel('A').getextrema()==(255,255)
        diff=np.abs(np.array(moved.convert('RGB'),dtype='i2')-np.array(img.convert('RGB'))).mean()
        assert 1<diff<90,(key,diff)
        print('DOLLY PASS',key,'fully covered',round(diff,4))
