"""Fetch the public model export and verify the publisher's SHA256 before use."""
from pathlib import Path
from urllib.request import urlopen,Request
import hashlib

URL="https://huggingface.co/onnx-community/dinov2-small-ONNX/resolve/main/onnx/model_quantized.onnx"
SHA="7cfc69bd1874d20b9dbecdab057f21aeac7b90c2f560bd0fb66af86c78024f62"
PATH=Path(__file__).parent/"weights"/"dinov2-small-q8.onnx"
def main():
    PATH.parent.mkdir(parents=True,exist_ok=True)
    if PATH.exists() and hashlib.sha256(PATH.read_bytes()).hexdigest()==SHA: return
    tmp=PATH.with_suffix(".tmp")
    h=hashlib.sha256();size=0
    try:
        with urlopen(Request(URL,headers={"User-Agent":"Axiomyn-model-fetch/0.3"}),timeout=120) as r, tmp.open("wb") as f:
            while chunk:=r.read(1024*1024):
                size+=len(chunk)
                if size>30_000_000: raise ValueError("Unexpected model size")
                h.update(chunk);f.write(chunk)
        if h.hexdigest()!=SHA: raise ValueError("Model checksum mismatch")
        tmp.replace(PATH)
        print("Verified DINOv2 ONNX SHA256:",SHA,"bytes:",size)
    finally:
        tmp.unlink(missing_ok=True)
if __name__=="__main__": main()
