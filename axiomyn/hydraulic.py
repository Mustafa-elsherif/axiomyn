"""Safe inference from a transparent fitted model; no executable serialization."""
from functools import lru_cache
from pathlib import Path
import json,math
import numpy as np

@lru_cache(maxsize=1)
def artifact():
    return json.loads((Path(__file__).parent/"hydraulic-model.json").read_text())

def model_info():
    m=artifact()
    return dict(model=m["model"],dataset=m["dataset"],doi=m["doi"],feature_names=m["feature_names"],samples=[dict(cycle=s["cycle"],features=s["features"],label=s["label"]) for s in m["test_samples"]],scope=m["training_scope"],workflow=m["workflow"])

def infer(features):
    m=artifact()
    x=np.asarray(features,dtype=np.float64)
    if x.shape!=(40,) or not np.isfinite(x).all() or np.max(np.abs(x))>1e12:
        raise ValueError("Expected 40 finite measured features in the declared order and units")
    z=(x-np.asarray(m["mean"]))/np.asarray(m["scale"])
    logit=float(z@np.asarray(m["coef"])+m["intercept"])
    p=1/(1+math.exp(-max(-700,min(700,logit))))
    return dict(probability=p,classification="leakage" if p>=.5 else "no_leakage",max_abs_z=float(np.max(np.abs(z))),scope=m["training_scope"],advisory_only=True,executable=False)
