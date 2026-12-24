"""Read-only public endpoint smoke checks; synthetic image pair never persisted."""
import os,json,time,base64
from io import BytesIO
from urllib.request import urlopen,Request
from PIL import Image,ImageDraw

base=os.environ.get("AXIOMYN_TEST_URL","https://axiomyn-demo.onrender.com")
def request(path,body=None):
    data=None if body is None else json.dumps(body).encode()
    with urlopen(Request(base+path,data=data,headers={"Content-Type":"application/json","User-Agent":"Axiomyn-release-smoke/0.3"}),timeout=90) as r:return json.load(r)

for n in range(16):
    try:
        c=request("/api/demo/capabilities")
        if c["version"]=="0.3.0" and c["deep_vision"]=="ONNX DINOv2 available":break
    except Exception as exc:print("Waiting for live release:",type(exc).__name__)
    time.sleep(8)
else:raise RuntimeError("Live deep capability not ready")
assert request("/health")["status"]=="ok"
m=request("/api/demo/hydraulic/model")
s=m["samples"][0]
p=request("/api/demo/hydraulic/predict",{"features":s["features"]})
assert 0<=p["probability"]<=1 and not p["executable"]
def image(defect):
    im=Image.new("RGB",(224,224),(120,140,160))
    if defect:ImageDraw.Draw(im).rectangle((65,65,145,145),fill=(0,0,0))
    buf=BytesIO();im.save(buf,format="PNG")
    return base64.b64encode(buf.getvalue()).decode()
pair={"reference_base64":image(False),"image_base64":image(True)}
v=request("/api/demo/deep-compare",pair)
assert v["model"]=="DINOv2-small Q8 ONNX" and v["anomaly_score"]>.001 and not v["executable"]
f=request("/api/demo/fusion",dict(pair,telemetry={"asset":"SMOKE-ONLY","temperature":105,"vibration":14,"pressure":17,"load":.9}))
assert f["recommendation"]=="STOP" and not f["executable"]
print("LIVE SMOKE PASSED: health, measured inference, deep ONNX, conservative fusion")
