"""Verify the calibrated GLBs or recover the editable input for model/survey.py.

All inputs are already embedded locally. No web access, depth model or GPU is
needed. Use --write to populate missing Blender inputs under build/fields.
"""
import argparse, hashlib, io, json, struct
from pathlib import Path
from PIL import Image
import numpy as np


def unpack(file, entry):
    raw=file.read_bytes()
    magic,version,n,count,chunk=struct.unpack_from("<4sIII4s",raw)
    assert (magic,version,n,chunk)==(b"glTF",2,len(raw),b"JSON"),file
    info=json.loads(raw[20:20+count])
    size,tag=struct.unpack_from("<I4s",raw,20+count)
    data=memoryview(raw)[28+count:]
    assert tag==b"BIN\0" and len(data)==size
    assert info["nodes"][0]["extras"]==entry,file
    assert "KHR_materials_unlit" in info["materials"][0]["extensions"]
    assert len(info["buffers"])==1 and "uri" not in info["buffers"][0]

    def block(i):
        b=info["bufferViews"][i]
        assert b["buffer"]==0 and b["byteOffset"]%4==0
        content=data[b["byteOffset"]:b["byteOffset"]+b["byteLength"]]
        assert len(content)==b["byteLength"]
        return content

    def array(which,dtype,width):
        a=info["accessors"][which]
        return np.frombuffer(block(a["bufferView"]),dtype=dtype).reshape((a["count"],width))

    prim=info["meshes"][0]["primitives"][0]
    p=array(prim["attributes"]["POSITION"],"<f4",3)
    uv=array(prim["attributes"]["TEXCOORD_0"],"<f4",2)
    tri=array(prim["indices"],"<u2",1).reshape((-1,3))
    assert len(p)==len(uv)==entry["vertices"] and len(tri)==entry["faces"]
    assert tri.max()<len(p) and np.isfinite(p).all() and (p[:,2]<0).all()
    assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
    w,h=entry["width"],entry["height"]
    projected=.5+p[:,:2]*np.array([1,-w/h])*entry["lens"]/36/(-p[:,2:])
    err=np.max(np.abs(projected-uv)*[w,h])
    assert err<.002,(file,err)
    assert info["images"][0]["mimeType"]=="image/jpeg"
    jpg=block(info["images"][0]["bufferView"])
    with Image.open(io.BytesIO(jpg)) as im:
        assert im.size==(w,h) and im.format=="JPEG"
        im.verify()
    return {"xyz":p,"uv":uv,"tri":tri},jpg,float(err)


def study(root,write=False):
    catalog=json.loads(Path("src/catalog.json").read_text())
    assert len(catalog)==len({s['slug'] for s in catalog})==22
    hashes=set()
    out=Path("build/fields")
    if write:out.mkdir(exist_ok=True,parents=True)
    count=verts=faces=0
    worst=0.
    for item in catalog:
        name=item['slug']
        values,jpeg,err=unpack(root/"survey"/(name+".glb"),item)
        worst=max(worst,err)
        hashes.add(hashlib.sha256(jpeg).hexdigest())
        if write:
            f=out/(name+".npz")
            if not f.exists():
                image=out/(name+".jpg")
                image.write_bytes(jpeg)
                np.savez(f,**values,photo=np.array(str(image)))
            with np.load(f,allow_pickle=False) as d:
                assert all(np.array_equal(d[k],v) for k,v in values.items()),f
                assert Path(d["photo"].item()).read_bytes()==jpeg
        count+=1
        verts+=item['vertices']
        faces+=item['faces']
    assert len(hashes)==count
    print('PHOTO PASS',count,'cameras',verts,'vertices',faces,'triangles',round(worst,6),'px max vertex error')


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--write",action="store_true")
    ap.add_argument("root",type=Path,default=Path("public"),nargs="?")
    opts=ap.parse_args()
    study(opts.root,opts.write)

