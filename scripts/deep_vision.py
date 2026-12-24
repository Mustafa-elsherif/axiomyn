"""Optional offline DINOv2 patch embedding benchmark with user-provided normal and test images.
Expected directory: train/good, test/good, test/<defect>. No test data is used to fit.
Run with requirements-vision-research.txt; model weights are downloaded from the model provider.
"""
import argparse,json,random
from pathlib import Path
import numpy as np
from PIL import Image
from sklearn.metrics import roc_auc_score,average_precision_score
import torch
from transformers import AutoImageProcessor,AutoModel

def paths(p): return sorted(x for x in p.rglob("*") if x.suffix.lower() in {".jpg",".jpeg",".png",".bmp"})
def main():
    p=argparse.ArgumentParser();p.add_argument("root",type=Path);p.add_argument("--model",default="facebook/dinov2-small");p.add_argument("--max-train",type=int,default=80);p.add_argument("--bank",type=int,default=4096);p.add_argument("--output",default="artifacts/deep-vision.json");a=p.parse_args()
    device="cuda" if torch.cuda.is_available() else "cpu"
    proc=AutoImageProcessor.from_pretrained(a.model); model=AutoModel.from_pretrained(a.model).to(device).eval()
    @torch.inference_mode()
    def embed(path):
        with Image.open(path) as im: inputs=proc(images=im.convert("RGB"),return_tensors="pt").to(device)
        h=model(**inputs).last_hidden_state[0,1:]
        return torch.nn.functional.normalize(h.float(),dim=-1).cpu()
    train=paths(a.root/"train"/"good"); test=paths(a.root/"test")
    if len(train)<5 or not test: raise ValueError("Need normal training and test images")
    rng=random.Random(42);train=rng.sample(train,min(a.max_train,len(train)))
    bank=torch.cat([embed(x) for x in train]); generator=torch.Generator().manual_seed(42)
    bank=bank[torch.randperm(len(bank),generator=generator)[:a.bank]].to(device)
    y=[]; scores=[]
    for path in test:
        h=embed(path).to(device); dist=(1-h@bank.T).amin(dim=1)
        scores.append(float(torch.quantile(dist,.95)));y.append(int(path.parent.name!="good"))
    if len(set(y))!=2: raise ValueError("Test needs normal and anomalous examples")
    result=dict(model=a.model,method="frozen patch embeddings with sampled normal memory bank",train_images=len(train),test_images=len(test),roc_auc=roc_auc_score(y,scores),average_precision=average_precision_score(y,scores),device=device,limitations="Offline research; no calibrated production threshold or pixel-level benchmark.")
    out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=="__main__": main()
