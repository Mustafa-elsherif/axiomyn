import itertools
import pytest
from axiomyn.domain import Action,State,Telemetry,verify,exhaustive_check
from axiomyn.store import Store

@pytest.mark.parametrize("flags",list(itertools.product((False,True),repeat=5)))
def test_abstract_policy(flags):
    s=State(*flags)
    expected=Action.ESCALATE if not s.valid else Action.STOP if s.critical else Action.ESCALATE if s.twin_unsafe else Action.INSPECT if s.warning or s.risk else Action.MONITOR
    for proposal in Action:
        v=verify(s,proposal)
        assert v.action==expected and not v.executable and v.allowed==(expected==proposal)

def test_proof_count(): assert exhaustive_check()==128

@pytest.mark.parametrize("age",[-1,31,100])
def test_invalid_age(age): assert not Telemetry("pump",60,3,9,.5,age).valid()

def test_hash_chain(tmp_path):
    s=Store(tmp_path/"events.db")
    s.append({"a":1});s.append({"a":2})
    assert s.audit()["valid"] and s.audit()["checked"]==2
    with s.connect() as c: c.execute("UPDATE events SET payload='{}' WHERE seq=1")
    assert not s.audit()["valid"]
