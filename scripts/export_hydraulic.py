"""Export a transparent fitted logistic model and held-out measured examples, no pickle."""
import argparse,json
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from scripts.hydraulic_benchmark import load

def run(root):
    x,y,stable,names,hashes=load(root)
    i=np.arange(len(y)); split=int(.75*len(y))
    train=(i<split-10)&stable;test=(i>=split+10)&stable
    m=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,random_state=42)).fit(x[train],y[train])
    scale=m.named_steps["standardscaler"];lr=m.named_steps["logisticregression"]
    cases=[]
    for label in (0,1):
        ix=np.where(test&(y==label))[0]
        for j in ix[np.linspace(0,len(ix)-1,3,dtype=int)]:
            cases.append(dict(cycle=int(j),features=x[j].tolist(),label=int(y[j]),probability=float(m.predict_proba(x[j:j+1])[0,1])))
    return dict(schema_version=1,model="standardized-logistic",dataset="UCI hydraulic condition monitoring",doi="10.24432/C5CW21",feature_names=names,mean=scale.mean_.tolist(),scale=scale.scale_.tolist(),coef=lr.coef_[0].tolist(),intercept=float(lr.intercept_[0]),test_samples=cases,hashes=hashes,training_scope="single measured rig; current leakage, not future failure")

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root");p.add_argument("--output",default="artifacts/hydraulic-model.json");a=p.parse_args()
    d=run(a.root);out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(d,indent=2));print("MODEL_EXPORT_JSON="+json.dumps(d,separators=(",",":")))
