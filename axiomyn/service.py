from dataclasses import asdict
from datetime import datetime,timezone
from .domain import Action,POLICY_VERSION,classify,verify
from .twin import project
from .knowledge import retrieve
from .assurance import forecast

class Engine:
    def __init__(self,model,store): self.model=model; self.store=store
    def evaluate(self,t, persist=True):
        risk=float(self.model.predict_proba([t.features()])[0,1]) if t.valid() else 0.0
        predicted=project(t) if t.valid() else 0.0
        s=classify(t,risk,predicted)
        proposal=Action.INSPECT if risk>=.55 else Action.MONITOR
        v=verify(s,proposal)
        q="stale invalid telemetry" if not s.valid else "temperature vibration pressure critical" if s.critical else "projected unsafe temperature digital twin" if s.twin_unsafe else "temperature vibration pressure warning shadow mode"
        e=dict(timestamp=datetime.now(timezone.utc).isoformat(),telemetry=asdict(t),risk=round(risk,5) if s.valid else None,projected_temperature=predicted if s.valid else None,state=asdict(s),proposal=proposal.value,recommendation=v.action.value,proposal_accepted=v.allowed,reason=v.reason,executable=False,policy_version=POLICY_VERSION,evidence=retrieve(q),mode="SHADOW",source="user-supplied" if persist else "synthetic-preview",thermal_trace=forecast(t) if s.valid else [])
        return self.store.append(e) if persist else e
