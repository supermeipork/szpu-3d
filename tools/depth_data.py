"""Travel-limited depths in source-camera coordinates, shared by Blender and tests."""
import struct, json
import numpy as np


def raw_depth(package):
    blob=package.read_bytes()
    count=struct.unpack_from('<I',blob,12)[0]
    meta=json.loads(blob[20:20+count])
    m=meta['meshes'][0]['primitives'][0]
    a=meta['accessors'][m['attributes']['_VIEW_DEPTH']]
    assert a['type']=='SCALAR' and a['componentType']==5126
    v=meta['bufferViews'][a['bufferView']]
    d=np.frombuffer(blob,dtype='<f4',count=a['count'],offset=28+count+v['byteOffset']).astype('d')
    assert np.isfinite(d).all() and d.min()>0
    return d

