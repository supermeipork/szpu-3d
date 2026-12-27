"""Inspect H.264 structure, range-playback layout and motion for a web route."""
import json,hashlib,subprocess,struct
from fractions import Fraction
from pathlib import Path
import numpy as np

FRAME_COUNTS={'willow':566,'jun':672}
FPS=24
SIZE=(1440,1080)


def check_container(p,n,dimensions=SIZE):
    p=Path(p)
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format',
        '-show_packets','-show_entries',
        'stream=codec_name,codec_type,width,height,color_space,color_transfer,color_primaries,pix_fmt,nb_frames,duration,avg_frame_rate,start_time:format=duration,size:packet=pts_time,flags',
        '-of','json',str(p)]))
    (s,)=info['streams']
    assert s['codec_type']=='video' and s['codec_name']=='h264' and s['pix_fmt']=='yuv420p'
    assert (s['width'],s['height'])==tuple(dimensions),(p,s)
    assert s['color_space']==s['color_transfer']==s['color_primaries']=='bt709',s
    assert Fraction(s['avg_frame_rate'])==FPS and int(s['nb_frames'])==n,(p,s)
    assert abs(float(s['duration'])-n/FPS)<.001 and float(s['start_time'])==0
    packets=info['packets']
    assert len(packets)==n
    keyframes=sorted(round(float(f['pts_time'])*FPS) for f in packets if 'K' in f['flags'])
    assert keyframes[0]==0 and max(np.diff(keyframes+[n]))<=FPS,(p,keyframes)
    data=p.read_bytes()
    assert 0<len(data)<25*1024*1024 and len(data)==int(info['format']['size'])
    # Check top-level MP4 boxes only. Streaming should need a single first range.
    offset=0
    boxes=[]
    while offset<len(data):
        size,name=struct.unpack_from('>I4s',data,offset)
        assert 8<=size<=len(data)-offset
        offset+=size
        boxes.append(name)
    assert boxes.index(b'moov')<boxes.index(b'mdat')
    return dict(bytes=len(data),seconds=round(n/FPS,4),frames=n,gop=len(keyframes),
                sha256=hashlib.sha256(data).hexdigest())

def motion(p,n):
    # Small luma samples are used only for verification. Preserve every time step.
    cmd=['ffmpeg','-nostdin','-loglevel','error','-threads','2','-i',str(p),'-an',
        '-filter_threads','1','-vf','scale=192:144:flags=area:in_color_matrix=bt709:out_range=full,format=gray',
        '-f','rawvideo','-']
    seq=np.frombuffer(subprocess.check_output(cmd),dtype='u1').reshape((n,144,192))
    step=np.abs(np.diff(seq.astype('i2'),axis=0)).mean(axis=(1,2))
    assert np.min(step)>.045,('Repeated frames',np.where(step<=.045)[0].tolist()[:8])
    assert np.max(step)<32,('Unexpected cut',step.max(),step.argmax())
    assert seq.std(axis=(1,2)).min()>9 and seq.mean(axis=(1,2)).min()>24
    lum=np.abs(np.diff(seq.mean(axis=(1,2))))
    assert lum.max()<12,('Exposure jump',int(lum.argmax()),lum.max())
    return dict(motion_luma_mae=[round(float(v),3) for v in np.percentile(step,[0,50,95,100])],
                max_luma_change=round(float(lum.max()),3))

def check_paths(root,decode=True):
    for name,n in FRAME_COUNTS.items():
        path=Path(root)/'paths'/(name+'.mp4')
        result=check_container(path,n)
        if decode:result.update(motion(path,n))
        print('WALK PASS',name,result,flush=True)

if __name__=='__main__':
    import sys
    check_paths(sys.argv[1] if len(sys.argv)>1 else 'public')

