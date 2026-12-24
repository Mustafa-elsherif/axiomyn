from itertools import product
from .domain import Action
from .twin import project

def forecast(t):
    return [{"seconds":s,"temperature":project(t,s)} for s in range(0,61,5)]

def final_action(action,flagged,valid):
    # Vision is conservative and may never downgrade a safety recommendation.
    if not valid: return Action.ESCALATE
    if action==Action.MONITOR and flagged: return Action.INSPECT
    return action

def fuse(event,visual):
    previous=Action(event["recommendation"])
    result=final_action(previous,visual["flagged"],event["state"]["valid"])
    changed=result!=previous
    return dict(event,recommendation=result.value,telemetry_recommendation=previous.value,
                proposal_accepted=event["proposal"]==result.value,visual=visual,
                reason=(event["reason"]+"; reference comparison requires inspection" if changed else event["reason"]),
                executable=False,mode="SHADOW")

def proof_fusion():
    count=0
    for a,flagged,valid in product(Action,(False,True),(False,True)):
        r=final_action(a,flagged,valid)
        assert (not valid and r==Action.ESCALATE) or (valid and (r==a or (a==Action.MONITOR and flagged and r==Action.INSPECT)))
        count+=1
    return count
