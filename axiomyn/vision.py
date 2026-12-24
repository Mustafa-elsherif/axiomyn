from io import BytesIO
import warnings
import numpy as np
from PIL import Image

def inspect_image(data):
    if len(data)>2_000_000: raise ValueError("Image exceeds 2 MB")
    with warnings.catch_warnings():
        warnings.simplefilter("error",Image.DecompressionBombWarning)
        with Image.open(BytesIO(data)) as im:
            if im.width*im.height>4_000_000 or im.format not in {"PNG","JPEG"}: raise ValueError("Unsupported image")
            arr=np.asarray(im.convert("L"))
    f=float(np.mean(arr<45))
    return dict(dark_pixel_fraction=f,flagged=f>=.02,method="threshold-baseline",advisory_only=True)
