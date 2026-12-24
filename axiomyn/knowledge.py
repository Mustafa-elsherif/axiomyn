import re
from collections import Counter
from math import sqrt

DOCS={
"SOP-01":"Illustrative temperature warning at 75 C, critical at 95 C.",
"SOP-02":"Illustrative vibration warning at 7 mm/s, critical at 12 mm/s.",
"SOP-03":"Illustrative pressure warning at 12 bar, critical at 16 bar.",
"SOP-04":"Stale or invalid telemetry requires escalation.",
"SOP-05":"Shadow mode is advisory; no equipment commands are issued.",
"SOP-06":"Projected unsafe temperature requires digital twin review."}

def retrieve(query,k=3):
    def tokens(s): return Counter(re.findall(r"[a-z0-9]+",s.lower()))
    q=tokens(query)
    def score(s):
        d=tokens(s)
        den=sqrt(sum(v*v for v in q.values())*sum(v*v for v in d.values()))
        return sum(v*d[w] for w,v in q.items())/den if den else 0
    ranked=sorted(((score(v),i,v) for i,v in DOCS.items()),reverse=True)
    return [dict(id=i,text=v,score=round(s,4)) for s,i,v in ranked[:k] if s>0]
