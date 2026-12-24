import pytest
from fastapi.testclient import TestClient
from axiomyn.api import create_app
from axiomyn.hydraulic import artifact,infer

def test_model_export_matches_sklearn_predictions():
    m=artifact()
    assert len(m["feature_names"])==40 and len(m["test_samples"])==6
    for s in m["test_samples"]:
        d=infer(s["features"])
        assert abs(d["probability"]-s["probability"])<1e-8
        assert not d["executable"]

def test_inference_rejects_bad_features():
    with pytest.raises(ValueError): infer([0]*39)
    with pytest.raises(ValueError): infer([float("inf")]*40)

def test_real_data_api(tmp_path):
    with TestClient(create_app(tmp_path/"db.sqlite","test")) as c:
        m=c.get("/api/demo/hydraulic/model").json()
        s=m["samples"][0]
        d=c.post("/api/demo/hydraulic/predict",json={"features":s["features"]})
        assert d.status_code==200 and d.json()["executable"] is False
        assert c.post("/api/demo/hydraulic/predict",json={"features":[0]}).status_code==422
