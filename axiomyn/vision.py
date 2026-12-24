from io import BytesIO
import base64,warnings
import numpy as np
from PIL import Image,ImageOps
from scipy.ndimage import gaussian_filter,label,find_objects

def read_rgb(data):
    if len(data)>2_000_000: raise ValueError("Image exceeds 2 MB")
    with warnings.catch_warnings():
        warnings.simplefilter("error",Image.DecompressionBombWarning)
        with Image.open(BytesIO(data)) as im:
            if im.width*im.height>4_000_000 or im.format not in {"PNG","JPEG"}: raise ValueError("Unsupported image")
            im=ImageOps.exif_transpose(im).convert("RGB")
            if min(im.size)<32: raise ValueError("Image too small")
            return im.copy()

def inspect_image(data):
    im=read_rgb(data)
    arr=np.asarray(im.convert("L"))
    f=float(np.mean(arr<45))
    return dict(dark_pixel_fraction=f,flagged=f>=.02,method="threshold-baseline",advisory_only=True)

def compare_images(reference,candidate):
    """Registered, same-view comparison; no learned universal defect classifier."""
    a,b=read_rgb(reference),read_rgb(candidate)
    if abs(a.width/a.height-b.width/b.height)>0.025: raise ValueError("Image aspect ratios differ")
    b.thumbnail((448,448),Image.Resampling.LANCZOS)
    a=a.resize(b.size,Image.Resampling.LANCZOS)
    x=np.asarray(a,dtype=np.float32)/255
    y=np.asarray(b,dtype=np.float32)/255
    # Robust illumination compensation, limited so large shifts remain visible.
    shift=np.clip(np.median(y-x,axis=(0,1)),-.10,.10)
    yc=np.clip(y-shift,0,1)
    chroma=np.mean(np.abs(x-yc),axis=2)
    lx=x.mean(2); ly=yc.mean(2)
    gx=np.hypot(*np.gradient(lx)); gy=np.hypot(*np.gradient(ly))
    texture=np.abs(gx-gy)
    raw=.7*chroma+.3*texture
    score=gaussian_filter(raw,1)
    mask=score>.10
    labels,n=label(mask)
    regions=[]
    for idx,slices in enumerate(find_objects(labels),1):
        if slices is None: continue
        pixels=int(np.sum(labels[slices]==idx))
        if pixels<max(12,score.size*.0004): continue
        sy,sx=slices
        regions.append({"x":sx.start,"y":sy.start,"width":sx.stop-sx.start,"height":sy.stop-sy.start,"pixels":pixels,"score":round(float(score[slices].max()),4)})
    regions=sorted(regions,key=lambda r:r["pixels"],reverse=True)[:20]
    fraction=sum(r["pixels"] for r in regions)/score.size
    strength=np.clip(score/.25,0,1)
    heat=np.stack([np.ones_like(strength),1-strength,np.zeros_like(strength)],2)
    alpha=(strength*.72)[...,None]
    overlay=np.uint8(np.clip(y*(1-alpha)+heat*alpha,0,1)*255)
    image=Image.fromarray(overlay)
    out=BytesIO();image.save(out,format="PNG",optimize=True)
    return dict(method="registered-reference-v2",flagged=bool(fraction>=.003),changed_fraction=round(float(fraction),5),
        anomaly_score=round(float(np.quantile(score,.99)),5),regions=regions,image_width=b.width,image_height=b.height,
        heatmap_base64=base64.b64encode(out.getvalue()).decode(),advisory_only=True,
        limitations="Aligned images of the same part and camera required. Lighting, pose and alignment can cause false alerts. Thresholds are illustrative and not production calibrated.")
