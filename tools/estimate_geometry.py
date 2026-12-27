"""Infer relative inverse depth fields locally for the photo survey.

Input is never sent to a web service. Download the small Apache 2.0 checkpoint
into build/da2 before launching. Depth units are dimensionless and specific to
one photograph. The spatial reconstruction stage handles camera calibration.
"""
import os
os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HOME=os.path.abspath("build/hf"))
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F
from transformers import DepthAnythingForDepthEstimation
from PIL import Image
import sys

@torch.inference_mode()
def extract(paths):
    torch.set_num_threads(3)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if dev.type=="cuda":
        torch.backends.cuda.matmul.allow_tf32=True
    dtype = torch.float16 if dev.type=="cuda" else torch.float32
    net = DepthAnythingForDepthEstimation.from_pretrained(
        "build/da2",local_files_only=True, use_safetensors=True
    ).eval().to(device=dev, dtype=dtype)
    print("Geometry estimator",dev, dtype, flush=True)
    out=Path("build/depth")
    out.mkdir(exist_ok=True, parents=True)
    for fn in paths:
        path = Path(fn)
        target=out/(path.stem + ".npy")
        if target.is_file() and not os.getenv("REGENERATE"):
            continue
        photo=Image.open(path)
        w,h=photo.size
        pixels=torch.as_tensor(np.asarray(photo.convert("RGB"),np.float32)/255.0,device=dev)
        pixels=((pixels-pixels.new_tensor([.485,.456,.406]))/pixels.new_tensor([.229,.224,.225])).permute(2,0,1).unsqueeze(0)
        grid=(max(2,round(960*h/w)),960)
        fields=[]
        for s in [min(518/min(w,h), 1106/max(w,h)), min(812/min(w,h), 1568/max(w,h))]:
            size=[int(round(dim*s/14.0))*14 for dim in [h,w]]
            sample=F.interpolate(pixels, size=size,mode="bicubic",align_corners=False,antialias=True).to(dtype=dtype)
            for flip in [False,True]:
                d=net(pixel_values=sample.flip(-1) if flip else sample).predicted_depth.float()
                if flip:
                    d=d.flip(-1)
                d=F.interpolate(d[:,None], size=grid, mode='bilinear', align_corners=False)[0,0].cpu().numpy()
                fields.append(d)
        # Robustly align the independently scaled layers in the disparity domain.
        ref=(fields[0]+fields[1])*.5
        blend=ref*.38
        for d in fields[2:]:
            a,b=np.polyfit(d[::4,::4].flatten(),ref[::4,::4].flatten(),1)
            blend+=.31*(a*d+b)
        assert np.isfinite(blend).all() and np.std(blend)>.01, path
        np.save(target,blend.astype(np.float32),allow_pickle=False)
        print(path.stem,grid,"disparity percentiles",np.round(np.percentile(blend,[.1,15,50,85,99.9]),2),flush=True)

if __name__=="__main__":
    extract(sys.argv[1:])
