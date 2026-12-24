from dataclasses import dataclass
from enum import Enum
from math import isfinite
from itertools import product

class Action(str, Enum):
    MONITOR="MONITOR"
    INSPECT="INSPECT"
    ESCALATE="ESCALATE"
    STOP="STOP"

@dataclass(frozen=True)
class Telemetry:
    asset: str
    temperature: float
    vibration: float
    pressure: float
    load: float
    age_seconds: float=0
    def valid(self):
        return (0<len(self.asset)<=80 and all(isfinite(x) for x in self.features()+[self.age_seconds]) and -30<=self.temperature<=200 and 0<=self.vibration<=100 and 0<=self.pressure<=40 and 0<=self.load<=1 and 0<=self.age_seconds<=30)
    def features(self):
        return [self.temperature,self.vibration,self.pressure,self.load]

@dataclass(frozen=True)
class State:
    valid: bool
    critical: bool
    warning: bool
    risk: bool
    twin_unsafe: bool

@dataclass(frozen=True)
class Verdict:
    action: Action
    allowed: bool
    reason: str
    executable: bool=False

POLICY_VERSION="industrial-demo-v1"
def required(s):
    if not s.valid: return Action.ESCALATE
    if s.critical: return Action.STOP
    if s.twin_unsafe: return Action.ESCALATE
    if s.warning or s.risk: return Action.INSPECT
    return Action.MONITOR

def verify(s, proposed):
    a=required(s)
    return Verdict(a,a==proposed,"Matches policy" if a==proposed else f"Policy overrides {proposed.value}; requires {a.value}")

def classify(t,risk,projected):
    valid=t.valid() and isfinite(risk) and 0<=risk<=1 and isfinite(projected)
    return State(valid,t.temperature>=95 or t.vibration>=12 or t.pressure>=16,t.temperature>=75 or t.vibration>=7 or t.pressure>=12,risk>=.55,projected>=95)

def exhaustive_check():
    count=0
    for flags in product((False,True),repeat=5):
        s=State(*flags)
        for a in Action:
            v=verify(s,a)
            assert not v.executable
            expected=Action.ESCALATE if not s.valid else Action.STOP if s.critical else Action.ESCALATE if s.twin_unsafe else Action.INSPECT if s.warning or s.risk else Action.MONITOR
            assert v.action==expected and v.allowed==(a==expected)
            count+=1
    return count
