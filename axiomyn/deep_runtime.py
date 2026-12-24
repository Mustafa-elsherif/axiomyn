"""Quantized frozen DINOv2 patch distance, independent from physical policy."""
import os,base64,hashlib
from pathlib import Path
from threading import Lock
from functools import lru_cache
from io import BytesIO
import numpy as np
from PIL import Image
from .vision import read_rgb
from .fetch_weights import SHA,PATH

lock=Lock()
class DeepBusy(Exception): pass

def path(): return Path(os.getenv("AXIOMYN_DINO_PATH",str(PATH)))
def available(): return path().is_file()

@lru_cache(maxsize=1)
def session():
    import onnxruntime as ort
    p=path()
    if hashlib.sha256(p.read_bytes()).hexdigest()!=SHA: raise RuntimeError("Model integrity verification failed")
    opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
    opts.enable_cpu_mem_arena=False;opts.enable_mem_pattern=False
    return ort.InferenceSession(str(p),sess_options=opts,providers=["CPUExecutionProvider"])

def embed(im,s):
    a=np.asarray(im.resize((224,224),Image.Resampling.BICUBIC),dtype=np.float32)/255
    a=(a-np.array([.485,.456,.406],np.float32))/np.array([.229,.224,.225],np.float32)
    x=np.ascontiguousarray(a.transpose(2,0,1)[None])
    names=[o.name for o in s.get_outputs()]
    output=s.run(["last_hidden_state"] if "last_hidden_state" in names else None,{s.get_inputs()[0].name:x})
    token=next((v for v in output if v.ndim==3 and v.shape[1]==257),None)
    if token is None: raise RuntimeError("Unexpected ONNX patch output")
    h=token[0,1:].astype(np.float32)
    return h/np.maximum(np.linalg.norm(h,axis=1,keepdims=True),1e-8)

def compare_deep(reference,candidate):
    if not lock.acquire(blocking=False): raise DeepBusy()
    try:
        a,b=read_rgb(reference),read_rgb(candidate)
        if abs(a.width/a.height-b.width/b.height)>.025: raise ValueError("Image aspect ratios differ")
        s=session();x=embed(a,s);y=embed(b,s)
        dist=np.clip(1-np.sum(x*y,axis=1),0,2)
        score=float(np.quantile(dist,.95))
        b.thumbnail((448,448),Image.Resampling.LANCZOS)
        m=Image.fromarray(np.uint8(np.clip(dist.reshape(16,16)/.5,0,1)*255)).resize(b.size,Image.Resampling.BILINEAR)
        weight=np.asarray(m,dtype=np.float32)/255
        image=np.asarray(b,dtype=np.float32)/255
        color=np.stack([np.ones_like(weight),1-weight,np.zeros_like(weight)],axis=-1)
        alpha=(weight*.8)[...,None]
        out=BytesIO();Image.fromarray(np.uint8(np.clip(image*(1-alpha)+color*alpha,0,1)*255)).save(out,format="PNG")
        return dict(model="DINOv2-small Q8 ONNX",method="aligned patch cosine distance",anomaly_score=score,mean_distance=float(dist.mean()),heatmap_base64=base64.b64encode(out.getvalue()).decode(),advisory_only=True,executable=False,limitations="Uncalibrated pairwise deep-feature score, not a validated defect probability. Same part and aligned camera view required. Independent of physical policy.")
    finally:
        lock.release()
