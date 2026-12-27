"""Check local PDF hyperlinks; --scan also decodes the printed QR symbols."""
from pathlib import Path
import subprocess,sys,re,json

src='public/guide.pdf'
assert Path(src).read_bytes()==Path("delivery/SZPU-guide.pdf").read_bytes()
site='https://szpus.zhongmengdong.tech/'
info=subprocess.check_output(['pdfinfo',src],text=True)
assert int(re.search('Pages:\\s+(\\d+)',info)[1])==8
raw=subprocess.check_output(['pdfinfo','-url',src],text=True).splitlines()[1:]
links={row.split()[-1] for row in raw}
assert all(u.startswith('https://') and '://szpu.zhongmengdong' not in u for u in links)
for key,n in [('east',28),('west',8),('north',5)]:
    for i in range(n):
        u=site+f'#park={key}&view={i}'
        assert u in links and u+'&mode=walk' in links,(key,i)
for photo in json.loads(Path('src/catalog.json').read_text()):
    assert site+'#photo='+photo['slug'] in links and photo['source'] in links,photo['slug']
for name in json.loads(Path("src/plates.json").read_text()):
    assert site+'#match='+name in links,name
opt=['#park=east&view=20&mode=walk&route=willow','#park=east&view=21&mode=walk&route=jun',
     '#park=east&view=22','#photo=gate','#photo=globe','#park=east&view=0',
     '#park=east&view=3','#park=west&view=0','#park=north&view=0']
for key in ("willow","jun"):
    for i in range(4):
        assert site+'#around='+key+str(i) in links
for url in opt[:2]:
    assert len([l for l in links if l.startswith(site+url+'&progress=')])==3
opt[:2]=['#route=willow','#route=jun']
assert all(site+u in links for u in opt)
print('GUIDE PASS',len(raw),'PDF links,',len(links),'distinct destinations, 8 pages')
if '--scan' in sys.argv:
    import numpy as np
    import zxingcpp
    from PIL import Image
    from io import BytesIO
    def read(page):
        photo=subprocess.check_output(['pdftoppm','-f',str(page),'-l',str(page),'-singlefile',
                                       '-gray','-r','180',src])
        return np.asarray(Image.open(BytesIO(photo)).convert("L"))
    def decode(im,which):
        result=zxingcpp.read_barcodes(np.ascontiguousarray(im),formats=zxingcpp.BarcodeFormat.QRCode)
        assert len(result)==1,(which,len(result))
        text=result[0].text
        assert text==site+opt[which],(which,text)
        print('QR',which+1,text,flush=True)
    cover=read(1)
    h,w=cover.shape
    for i,y in enumerate((.35,.75)):
        decode(cover[round(h*(y-.078)):round(h*(y+.077)),round(.502*w):round(.685*w)],i)
    for page in range(2,9):
        decode(read(page)[:round(.2*h),round(.779*w):],page)

