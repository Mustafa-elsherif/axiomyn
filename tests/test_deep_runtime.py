import os
from io import BytesIO
from PIL import Image,ImageDraw
import pytest
from axiomyn.deep_runtime import available,compare_deep

@pytest.mark.skipif(os.getenv("AXIOMYN_TEST_DEEP")!="1",reason="Run with verified weights")
def test_actual_onnx_forward():
    assert available()
    im=Image.new("RGB",(224,224),(120,140,160));b=BytesIO();im.save(b,format="PNG")
    a=b.getvalue()
    same=compare_deep(a,a)
    assert same["anomaly_score"]<.001 and not same["executable"]
    ImageDraw.Draw(im).rectangle((65,65,145,145),fill=(0,0,0))
    b=BytesIO();im.save(b,format="PNG")
    different=compare_deep(a,b.getvalue())
    assert different["anomaly_score"]>same["anomaly_score"]+.001 and different["heatmap_base64"]
