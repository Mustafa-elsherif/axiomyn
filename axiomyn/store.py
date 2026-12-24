import hashlib,json,sqlite3
from pathlib import Path
from contextlib import closing

def canonical(v): return json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False)
def digest(prev,p): return hashlib.sha256((prev+"\n"+p).encode()).hexdigest()

class Store:
    def __init__(self,path):
        self.path=str(path); Path(self.path).parent.mkdir(parents=True,exist_ok=True)
        with closing(self.connect()) as c, c:
            c.execute("PRAGMA journal_mode=WAL")
            c.execute("CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY,payload TEXT NOT NULL,previous TEXT NOT NULL,hash TEXT NOT NULL)")
    def connect(self): return sqlite3.connect(self.path,timeout=10)
    def append(self,event):
        p=canonical(event)
        with closing(self.connect()) as c, c:
            c.execute("BEGIN IMMEDIATE")
            last=c.execute("SELECT hash FROM events ORDER BY seq DESC LIMIT 1").fetchone()
            prev=last[0] if last else "0"*64
            h=digest(prev,p)
            seq=c.execute("INSERT INTO events(payload,previous,hash) VALUES(?,?,?)",(p,prev,h)).lastrowid
        return dict(event,seq=seq,hash=h,previous_hash=prev)
    def recent(self,limit=50):
        with closing(self.connect()) as c:
            rows=c.execute("SELECT seq,payload,previous,hash FROM events ORDER BY seq DESC LIMIT ?",(limit,)).fetchall()
        return [dict(json.loads(p),seq=s,previous_hash=prev,hash=h) for s,p,prev,h in rows]
    def audit(self):
        prev="0"*64; count=0
        with closing(self.connect()) as c:
            for seq,p,link,h in c.execute("SELECT seq,payload,previous,hash FROM events ORDER BY seq"):
                count+=1
                if seq!=count or link!=prev or digest(prev,p)!=h: return dict(valid=False,checked=count,bad_seq=seq)
                prev=h
        return dict(valid=True,checked=count,head=prev)
