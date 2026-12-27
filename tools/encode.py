"""Encode completed Blender sequences. Incomplete footage can never enter public/.

    nice -n 8 .venv/bin/python tools/encode.py willow --prefix 72
    nice -n 8 .venv/bin/python tools/encode.py willow jun --publish
    node tools/chapters.mjs

Two-pass x264 keeps each single silent MP4 within the Pages file limit. The
temporary outputs stay below build/ until decoding every frame succeeds.
"""
from film_checks import check_container,motion,FRAME_COUNTS,SIZE,FPS
from pathlib import Path
import argparse,subprocess,sys,json,time,shutil,hashlib,re
from PIL import Image

OUT=Path('build/encoded')
IN=Path('build/runs')
OUT.mkdir(parents=True,exist_ok=True)
rates={'willow':8160,'jun':6900}
convert='scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p'

def command(argv):
    subprocess.run(argv,check=True)

def validate(name,n):
    m=hashlib.sha256()
    for i in range(n):
        p=IN/f'{name}-{i:04d}.png'
        assert p.exists() and p.stat().st_size>15000,p
        with Image.open(p) as img:
            assert img.size==SIZE and img.mode=='RGB',p
        m.update(hashlib.sha256(p.read_bytes()).digest())
    return m.hexdigest()

def encode(name,n,output,bitrate,preset):
    log=OUT/(output.stem+'-stats')
    base=['ffmpeg','-nostdin','-loglevel','error','-y','-threads','2',
          '-framerate',str(FPS),'-start_number','0','-i',str(IN/(name+'-%04d.png')),
          '-filter_threads','2','-vf',convert,'-an','-map_metadata','-1',
          '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
          '-frames:v',str(n),'-c:v','libx264','-threads','3','-preset',preset,
          '-profile:v','high','-level:v','4.1','-g','24','-keyint_min','12',
          '-sc_threshold','0','-b:v',f'{bitrate}k','-maxrate','14M','-bufsize','16M',
          '-passlogfile',str(log)]
    start=time.monotonic()
    for which,args in [('1',['-f','null','/dev/null']),('2',['-movflags','+faststart',str(output)])]:
        print(output.name,which+'/2',n,bitrate,'kb/s',flush=True)
        command(base+['-pass',which]+args)
        print('Elapsed',round(time.monotonic()-start,1),flush=True)

def similarity(name,n,p):
    # Compare studio and decoded YUV in the same range, primaries and frame rate.
    report=OUT/(p.stem+'-quality.log')
    result=subprocess.run(['ffmpeg','-nostdin','-v','info','-threads','2','-i',str(p),
        '-framerate',str(FPS),'-threads','1','-i',str(IN/(name+'-%04d.png')),
        '-filter_complex_threads','1','-filter_complex',
        '[1:v]'+convert+'[reference];[0:v][reference]ssim=shortest=1:stats_file='+str(report),
        '-frames:v',str(n),'-an','-f','null','/dev/null'],capture_output=True,text=True)
    if result.returncode:raise ValueError(result.stderr[-1300:])
    score=float(re.findall('All:([0-9.]+)',result.stderr)[-1])
    rows=[float(v) for v in re.findall('All:([0-9.]+)',report.read_text())]
    assert len(rows)==n and score>.92 and min(rows)>.83,(p,len(rows),score,min(rows))
    return dict(ssim=score,ssim_low=min(rows),ssim_low_index=rows.index(min(rows)))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('names',choices=list(FRAME_COUNTS),nargs='+')
    ap.add_argument('--preset',default='slow',choices=['slow','veryslow','medium','fast'])
    action=ap.add_mutually_exclusive_group()
    action.add_argument('--prefix',type=int)
    action.add_argument('--publish',action='store_true')
    ap.add_argument('--rate',type=int)
    options=ap.parse_args()
    data=json.loads(Path('build/paths.json').read_text())
    if (IN/'model.sha256').exists():
        command(['sha256sum','--check',str(IN/'model.sha256')])
    for name in options.names:
        expected=FRAME_COUNTS[name]
        assert len(data[name]['frames'])==expected and data[name]['fps']==FPS
        n=expected if options.prefix is None else options.prefix
        assert 2<=n<=expected
        suffix='-test' if options.prefix is not None else ''
        p=OUT/(name+suffix+'.mp4')
        assert not options.publish or n==expected
        source_id=validate(name,n)
        bitrate=options.rate or rates[name]
        encode(name,n,p,bitrate,options.preset)
        qa=check_container(p,n)
        qa.update(motion(p,n))
        qa.update(similarity(name,n,p))
        qa.update(source_sha256=source_id)
        p.with_suffix('.json').write_text(json.dumps(qa,indent=2))
        print('QUALITY',name,json.dumps(qa),flush=True)
        if options.publish:
            out=Path('public/paths')
            out.mkdir(parents=True,exist_ok=True)
            tmp=OUT/(name+'.ready')
            shutil.copy2(p,tmp)
            tmp.replace(out/p.name)
            print('Ready for build:',out/p.name,flush=True)

if __name__=='__main__':main()

