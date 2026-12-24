import base64
from io import BytesIO
from PIL import Image,ImageDraw
import pytest
from fastapi.testclient import TestClient
from axiomyn.api import create_app
from axiomyn.vision import compare_images
from axiomyn.assurance import final_action,proof_fusion
from axiomyn.domain import Action

def image(defect=False):
    im=Image.new("RGB",(128,128),(150,160,170))
    if defect: ImageDraw.Draw(im).rectangle((42,42,79,79),fill=(10,10,10))
    b=BytesIO(); im.save(b,format="PNG"); return b.getvalue()

def encoded(defect=False): return base64.b64encode(image(defect)).decode()

def test_identical_reference():
    r=compare_images(image(),image())
    assert not r["flagged"] and r["changed_fraction"]==0

def test_localized_change():
    r=compare_images(image(),image(True))
    assert r["flagged"] and r["regions"] and r["heatmap_base64"]

def test_fusion_never_downgrades():
    assert proof_fusion()==16
    assert final_action(Action.STOP,True,True)==Action.STOP
    assert final_action(Action.MONITOR,True,True)==Action.INSPECT
    assert final_action(Action.MONITOR,False,False)==Action.ESCALATE

@pytest.fixture(scope="module")
def client(tmp_path_factory):
    with TestClient(create_app(tmp_path_factory.mktemp("v3")/"events.db","test-only")) as c: yield c

def test_fusion_endpoint(client):
    x={"asset":"PUMP","temperature":105,"vibration":14,"pressure":17,"load":.9}
    r=client.post("/api/demo/fusion",json={"telemetry":x,"reference_base64":encoded(),"image_base64":encoded(True)})
    assert r.status_code==200
    d=r.json()
    assert d["visual"]["flagged"] and d["recommendation"]=="STOP" and not d["executable"]
    assert len(d["thermal_trace"])==13

def test_body_limit(client):
    r=client.post("/api/demo/compare",content=b"x"*5_600_001)
    assert r.status_code==413

def test_bad_pair(client):
    assert client.post("/api/demo/compare",json={"reference_base64":"bad!","image_base64":encoded()}).status_code==400

def test_capabilities(client):
    d=client.get("/api/demo/capabilities").json()
    assert d["fusion_cases"]==16 and d["execution"] is False
