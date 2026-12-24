"""Measured UCI feature lake: Parquet partitions, data-quality assertions and DuckDB SQL."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import duckdb
from scripts.hydraulic_benchmark import load

def build(root,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    x,y,stable,names,hashes=load(root)
    i=np.arange(len(y));boundary=int(.75*len(i))
    split=np.where(~stable,"unstable",np.where(i<boundary-10,"train",np.where(i>=boundary+10,"test","purged")))
    cols={"cycle":pa.array(i),"condition":pa.array(y),"stable":pa.array(stable)}
    for n,v in zip(names,x.T):cols[n]=pa.array(v)
    table=pa.table(cols)
    partitions=[]
    for name in sorted(set(split)):
        folder=out/"silver"/("split="+name);folder.mkdir(parents=True,exist_ok=True)
        file=folder/"features.parquet";pq.write_table(table.filter(pa.array(split==name)),file,compression="zstd")
        partitions.append({"path":str(file.relative_to(out)),"sha256":hashlib.sha256(file.read_bytes()).hexdigest(),"bytes":file.stat().st_size})
    con=duckdb.connect()
    try:
        con.execute("SET threads=2")
        query="SELECT split, COUNT(*) AS cycles, COUNT(DISTINCT cycle) AS unique_cycles, SUM(condition) AS leakage_cycles, AVG(TS1_mean) AS mean_ts1 FROM read_parquet(?, hive_partitioning=true) GROUP BY split ORDER BY split"
        rows=con.execute(query,[str(out/"silver"/"split=*"/"*.parquet")]).fetchall()
        assert sum(r[1] for r in rows)==len(i)
        assert all(r[1]==r[2] for r in rows)
        summary=[dict(split=r[0],cycles=int(r[1]),unique_cycles=int(r[2]),leakage_cycles=int(r[3]),mean_ts1=float(r[4])) for r in rows]
    finally:con.close()
    report=dict(dataset="UCI hydraulic condition monitoring",doi="10.24432/C5CW21",engine="DuckDB "+duckdb.__version__,format="Apache Parquet / Zstandard",cycles=len(i),features=len(names),quality="pass: finite inputs, complete cycle coverage and unique cycles per partition",partitions=partitions,summary=summary,source_hashes=hashes,limitations="Single-node batch data engineering pipeline; no distributed throughput or production-scale claim.")
    (out/"lakehouse-report.json").write_text(json.dumps(report,indent=2))
    print("LAKEHOUSE_JSON="+json.dumps(report,separators=(",",":")))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root");p.add_argument("--output",default="artifacts/lakehouse");a=p.parse_args();build(a.root,a.output)
