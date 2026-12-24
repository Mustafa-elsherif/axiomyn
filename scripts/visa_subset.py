"""Acquire a bounded, reproducible exploratory VisA subset from a CC BY 4.0 mirror.
The source is the Amazon Science VisA dataset. This custom split is NOT its official protocol.
"""
import argparse,random,shutil,json
from pathlib import Path
from huggingface_hub import HfApi,hf_hub_download

def main():
    p=argparse.ArgumentParser();p.add_argument("--category",default="pcb1");p.add_argument("--root",default="data/visa-subset");a=p.parse_args()
    repo="imaadd05/visa-anomaly-detection"
    api=HfApi();rev=api.dataset_info(repo).sha
    files=api.list_repo_files(repo,repo_type="dataset",revision=rev)
    def group(kind):
        return sorted(f for f in files if f.lower().startswith(a.category.lower()+"/") and "/images/"+kind+"/" in f.lower() and f.lower().endswith((".jpg",".jpeg",".png")))
    good,bad=group("normal"),group("anomaly")
    if len(good)<28 or len(bad)<12: raise ValueError(f"Expected image paths; normal={len(good)}, anomaly={len(bad)}")
    rng=random.Random(42);good=rng.sample(good,28);bad=rng.sample(bad,12)
    selection={"train/good":good[:16],"test/good":good[16:],"test/anomaly":bad}
    root=Path(a.root)
    for folder,paths in selection.items():
        out=root/folder;out.mkdir(parents=True,exist_ok=True)
        for n,name in enumerate(paths):
            src=hf_hub_download(repo_id=repo,filename=name,repo_type="dataset",revision=rev)
            shutil.copyfile(src,out/(str(n).zfill(3)+Path(name).suffix))
    (root/"provenance.json").write_text(json.dumps(dict(source="Amazon Science VisA (CC BY 4.0)",original="https://registry.opendata.aws/visa/",mirror=repo,revision=rev,category=a.category,seed=42,selection=selection),indent=2))
if __name__=="__main__":main()
