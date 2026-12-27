"""Convert the inferred camera depths into adaptive, UV-mapped reliefs.

All camera distances are reconstructions, not ground control measurements.
A camera looks down -Z in Blender and glTF. Both industry formats use the
same vertex and index arrays. See model/survey.py for the saved study scenes.
"""
import json, math, re, sys, struct
from pathlib import Path
from PIL import Image
import numpy as np
from scipy import ndimage
from scipy.spatial import Delaunay

gallery="https://www.szpu.edu.cn/info/1010/20913.htm"
by_id=json.loads(Path("build/east-views.json").read_text())
east=[s.split("\t") for s in Path("references/east.tsv").read_text().splitlines()]
# File ID, source, link to a walkable location, label, short name, lens in
# full-frame mm, near offset, far offset, centre for responsive compositions.
cameras=[
 ("gate",16,1,"西丽湖园区正门","正门",28.3846,10.41,570,.503,.618),
 ("willow",56,22,"柳园 · F、G 栋","柳园院落",27.15,6.28,370,.509,.545),
 ("jun","uniform",26,"均园 · E 栋","均园 E 栋",24.8775,3.61,290,.506,.465),
 ("college","shuimu",22,"柳园 · 水木书院","水木书院",38,5.5,144,.551,.526),
 ("residence",28,7,"柳园 · A、B 栋","柳园双塔",25.65,37,1470,.43,.484),
 ("chongli",36,27,"柳园 · 崇理书院","崇理书院",15.148,5.82,410,.54,.562),
 ("lane","approach",13,"正业路","正业路",25,2.9,210,.51,.506),
 ("lake",38,3,"东湖","东湖",27,19.4,720,.486,.502),
 ("island",21,19,"东湖 · 题刻","东湖题刻",25,3.18,248,.608,.507),
 ("promenade",9,12,"正德路","正德路",23,3.52,182,.50,.562),
 ("motto",12,12,"正德路 · 校训石","校训石",29,2.68,155,.489,.489),
 ("globe",13,17,"群英谱雕塑","群英谱",24,4.18,154,.5,.527),
 ("houde",14,2,"厚德楼","厚德楼",28,19.21,862,.519,.511),
 ("clock",15,16,"厚德楼 · 钟塔","钟塔",29,20.4,1060,.724,.508),
 ("rixin",20,4,"日新楼","日新楼",28,27,750,.502,.46),
 ("flame",22,18,"思维火焰雕塑","思维火焰",31,3.19,213,.493,.51),
 ("plaza",10,5,"大运广场","大运广场",27,32.1,790,.5,.563),
 ("stadium",32,8,"田径运动场","田径场",21,7.12,870,.51,.56),
 ("gewuyuan",30,9,"格物园 E 座","格物园",27.5,66,1200,.52,.498),
 ("gym",27,10,"体育馆与体育公园","体育馆",23,46,1300,.51,.532),
 ("campus",2,0,"西丽湖园区全景","园区全景",21,81,2350,.50,.51),
 ("tablet",7,1,"正门 · 校名墙","校名墙",24,3.04,201,.49,.521),
]
poses={
 "gate":([390.2186,6.7082,8.632],[354,5.4429,10.317]),
 "college":([-60.74,347.37,9.97],[-73,352.17,11.86]),
 "chongli":([27.82,288.42,7.30],[53.61,317.88,29.69]),
 "promenade":([331,5.38,1.71],[303,5.45,4.98]),
 "campus":([528,4,77],[225,29,1]),
 "tablet":([360,2.93,1.63],[355.8,5.54,2.51]),
 "island":([45,65.18,1.96],[49.2,71,1.76]),
}

def source(which):
    if isinstance(which,int):
        file,link,title=east[which]
        artist=re.search("拍摄：([^）]+)",title).group(1)
        return Path(file),link,gallery,artist
    file,site,link=Path('references/additional/'+which+'.tsv').read_text().splitlines()[0].split('\t')
    return Path(file),link,site,"深圳职业技术大学"

def project_field(source_id,raw):
    lo,hi=np.percentile(raw,[.03,99.9])
    depth=np.clip((raw-lo)/(hi-lo),0.,1.)
    # Stabilise large planes. Gradients are measured in inverse metres to
    # preserve fine silhouette changes from railings, foliage and sky.
    blur=ndimage.gaussian_filter(depth,.84)
    delta=np.abs(depth-blur)
    depth=np.where(delta<.014,.35*depth+.65*blur,depth)
    v,u=np.indices(depth.shape,dtype=np.float32)
    u/=depth.shape[1]-1
    v/=depth.shape[0]-1
    def steady(mask,d,amount):
        nonlocal depth
        if not isinstance(d,np.ndarray):d=np.full_like(depth,d)
        depth[mask]+=(d[mask]-depth[mask])*amount
    if source_id=="gate":
        mask=(v>.679)&(v<.789)&(np.abs(u-.503)<.108)&(depth>.24)&(depth<.49)
        steady(mask,.291,.971)
        mask=(depth>.26)&(depth<.47)&(v>.439)&(v<.72)&(abs(u-.5)<.4)
        steady(mask,.291,.71)
        steady((v>.813)&(depth<.6)&(np.abs(u-.5)<.35),.429+3.047*(v-.813),.63)
    if source_id=="willow":
        # Fitted against the roof, stairs and arcade, tools/align_hall.py.
        # The high ledge and the centre gallery are separate physical planes.
        steady((u>.425)&(u<.51)&(v>.506)&(v<.795)&(depth>.035)&(depth<.094),.074,.89)
        steady((u>.09)&(u<.26)&(v>.265)&(v<.49)&(depth>.082)&(depth<.187),.136,.77)
        steady((u>.863)&(u<.935)&(v>.045)&(v<.31)&(depth>.142)&(depth<.263),.194,.78)
    if source_id=="jun":
        steady((u>.422)&(u<.586)&(v>.274)&(v<.616)&(depth>.046)&(depth<.119),.092,.872)
    if source_id in ('clock','motto','globe'):
        # Smooth single-material interiors, preserve the silhouette.
        avg=ndimage.gaussian_filter(depth,3.09)
        steady(abs(depth-avg)<.026,avg,.72)
    return np.clip(depth,.0,1.)

def mesh(depth,ratio,focal,near,far):
    h,w=depth.shape
    grid=np.zeros((h,w),bool)
    grid[::14,::14]=True
    grid[::7,[0,-1]]=True
    grid[[0,-1],::7]=True
    grid[0,-1]=grid[-1,0]=grid[-1,-1]=True
    edge=ndimage.maximum_filter(depth,5)-ndimage.minimum_filter(depth,5)
    grid[::6,::6] |= edge[::6,::6]>.024
    extra=np.zeros_like(grid)
    extra[1::3,1::3]=edge[1::3,1::3]>.048
    extra[::2,::2] |= edge[::2,::2]>.21
    index=np.flatnonzero(extra)
    if len(index):
        # Bound the triangle count even for foliage close to the lens.
        index=np.random.default_rng(888).choice(index,min(13800,len(index)),replace=False)
        grid.ravel()[index]=True
    y,x=np.nonzero(grid)
    plane=np.column_stack([x,y]).astype(float)
    triangles=Delaunay(plane).simplices[:,::-1].copy()
    u=x/(w-1)
    v=y/(h-1)
    z=1/(1/far+depth[y,x]*(1/near-1/far))
    vertices=np.column_stack([(u-.5)*z/focal,(.5-v)*z/(ratio*focal),-z])
    uv=np.column_stack([u,v])
    assert np.isfinite(vertices).all() and len(vertices)<65534
    return vertices.astype('<f4'),uv.astype('<f4'),triangles.astype('<u2')

def write_glb(fn,points,coord,index,image,entry):
    # Store the original camera space and UVs without lossy position
    # quantization. Significant near/far ratios amplify subpixel errors.
    storage=bytearray()
    blocks=[]; access=[]
    def block(b,target=None):
        start=len(storage)
        storage.extend(b)
        blocks.append(dict(buffer=0,byteOffset=start,byteLength=len(b)))
        if target:blocks[-1]['target']=target
        storage.extend(b'\0'*(-len(storage)%4))
        return len(blocks)-1
    for a,t in [(points,'VEC3'),(coord,'VEC2'),(index.reshape(-1,1),'SCALAR')]:
        tri=t=='SCALAR'
        access.append(dict(bufferView=block(a.tobytes(),34963 if tri else 34962),
                           componentType=5123 if tri else 5126,count=len(a),type=t,
                           min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist()))
    assert image[:2]==b'\xff\xd8'
    im=block(image)
    # This is the same mesh assembled in Blender by model/survey.py.
    doc=dict(asset=dict(version="2.0",generator="SZPU / Blender relief studies",
             copyright=f"Photo © {entry['artist']} · 深圳职业技术大学 · {entry['source']}"),
             scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=entry['slug'],extras=entry)],
             meshes=[dict(primitives=[dict(attributes=dict(POSITION=0,TEXCOORD_0=1),indices=2,material=0)])],
             materials=[dict(name="Projection",doubleSided=True,extensions={"KHR_materials_unlit":{}},
             pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0))],
             extensionsUsed=["KHR_materials_unlit"],textures=[dict(source=0,sampler=0)],
             samplers=[dict(wrapS=33071,wrapT=33071)],images=[dict(mimeType="image/jpeg",bufferView=im)],
             buffers=[dict(byteLength=len(storage))],bufferViews=blocks,accessors=access)
    content=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    content+=b' '*(-len(content)%4)
    fn.write_bytes(struct.pack("<4sIII4s",b"glTF",2,28+len(content)+len(storage),len(content),b"JSON")+
                   content+struct.pack("<I4s",len(storage),b"BIN\0")+storage)
def build(selected=()):
    folder=Path('build/fields')
    folder.mkdir(exist_ok=True,parents=True)
    dist=Path('public/survey')
    dist.mkdir(exist_ok=True,parents=True)
    previous={entry["slug"]:entry for entry in json.loads(Path("src/catalog.json").read_text())} if selected else {}
    if selected:assert all(t in previous for t in selected)
    catalog=[]
    for slug,src,site,label,short,lens,near,far,u,v in cameras:
        if selected and slug not in selected:
            catalog.append(previous[slug])
            continue
        file,link,url,artist=source(src)
        photo=Image.open(file)
        width,height=photo.size
        depth=project_field(slug,np.load("build/depth/"+file.stem+".npy"))
        ratio=width/height
        xyz,uv,tri=mesh(depth,ratio,lens/36,near,far)
        eye,aim=poses.get(slug,(by_id[site]['eye'],by_id[site]['aim']))
        entry=dict(slug=slug,view=site,name=label,short=short,artist=artist,source=url,original=link,
                   width=width,height=height,lens=lens,near=near,far=far,focus=[u,v],eye=eye,aim=aim,
                   vertices=len(xyz),faces=len(tri))
        catalog.append(entry)
        np.savez(folder/(slug+'.npz'),xyz=xyz,uv=uv,tri=tri,photo=np.array(str(file)))
        dest=dist/(slug+'.glb')
        write_glb(dest,xyz,uv,tri,file.read_bytes(),entry)
        print(slug,width,height,len(xyz),len(tri),dest.stat().st_size,flush=True)
    Path("src/catalog.json").write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
    build(sys.argv[1:])
