import pytest
from fastapi.testclient import TestClient
from axiomyn.api import create_app

@pytest.fixture(scope="module")
def client(tmp_path_factory):
    with TestClient(create_app(tmp_path_factory.mktemp("api")/"test.db","test-only")) as c: yield c

def test_health(client): assert client.get("/health").json()["mode"]=="SHADOW"
def test_dashboard(client): assert "Intelligence." in client.get("/").text
def test_auth(client): assert client.get("/api/events").status_code==401
def test_public_metrics(client):
    assert client.get("/api/demo/metrics").json()["model"]["dataset"]=="synthetic-v1"
def test_preview_no_persist(client):
    x={"asset":"PUMP","temperature":105,"vibration":14,"pressure":17,"load":.9,"age_seconds":0}
    auth={"X-API-Key":"test-only"}
    before=len(client.get("/api/events",headers=auth).json())
    r=client.post("/api/demo/evaluate",json=x)
    assert r.status_code==200 and r.json()["recommendation"]=="STOP" and not r.json()["executable"]
    assert len(client.get("/api/events",headers=auth).json())==before
    assert client.post("/api/events",json=x,headers=auth).status_code==201
    assert client.get("/api/audit",headers=auth).json()["valid"]
def test_invalid_image(client):
    r=client.post("/api/vision",json={"image_base64":"invalid!"},headers={"X-API-Key":"test-only"})
    assert r.status_code==400
