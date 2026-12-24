"""Offline, measured-data benchmark. Never imports the synthetic policy envelope."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss,balanced_accuracy_score

def load(root):
    root=Path(root)
    matches=list(root.rglob("profile.txt"))
    if len(matches)!=1: raise ValueError("Extract UCI archive; expected exactly one profile.txt")
    root=matches[0].parent
    profile=np.loadtxt(root/"profile.txt",ndmin=2)
    if profile.shape!=(2205,5): raise ValueError("Unexpected UCI profile shape")
    columns=[]; names=[]; hashes={}
    for sensor in ("TS1","TS2","TS3","TS4","VS1","FS1","FS2","PS1","PS2","EPS1"):
        p=root/(sensor+".txt")
        hashes[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
        x=np.loadtxt(p,ndmin=2)
        if x.shape[0]!=len(profile) or not np.isfinite(x).all(): raise ValueError("Invalid sensor matrix: "+sensor)
        columns.extend([x.mean(1),x.std(1),x.min(1),x.max(1)])
        names.extend(sensor+"_"+s for s in ("mean","std","min","max"))
    hashes["profile.txt"]=hashlib.sha256((root/"profile.txt").read_bytes()).hexdigest()
    stable=profile[:,4]==0
    return np.column_stack(columns), (profile[:,2]>0).astype(int),stable,names,hashes

def run(root):
    x,y,stable,names,hashes=load(root)
    # Ordered holdout, with 10 cycles purged at the train/test boundary.
    split=int(.75*len(y)); i=np.arange(len(y)); train=(i<split-10)&stable; test=(i>=split+10)&stable
    if min(len(np.unique(y[train])),len(np.unique(y[test])))<2:
        raise ValueError("Ordered holdout lacks both classes; report this rather than switching to a favorable split")
    models={"logistic":make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,random_state=42)),
            "random_forest":RandomForestClassifier(n_estimators=200,min_samples_leaf=4,random_state=42,n_jobs=2)}
    metrics={}
    for name,m in models.items():
        m.fit(x[train],y[train]); p=m.predict_proba(x[test])[:,1]
        metrics[name]={"roc_auc":float(roc_auc_score(y[test],p)),"average_precision":float(average_precision_score(y[test],p)),"brier":float(brier_score_loss(y[test],p)),"balanced_accuracy":float(balanced_accuracy_score(y[test],p>=.5))}
    return {"dataset":"UCI hydraulic condition monitoring","doi":"10.24432/C5CW21","source":"measured test rig","target":"current pump leakage (not future failure)","split":"ordered 75/25, purged 10 cycles each side, stable only","train_rows":int(train.sum()),"test_rows":int(test.sum()),"test_prevalence":float(y[test].mean()),"features":names,"sha256":hashes,"metrics":metrics,"limitations":["single test rig; no cross-site validation","adjacent operating regimes may be correlated","not a safety certified model"]}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root");p.add_argument("--output",default="artifacts/hydraulic-report.json");a=p.parse_args()
    report=run(a.root);out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
