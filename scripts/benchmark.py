import json
from axiomyn.model import train
from axiomyn.domain import exhaustive_check
if __name__=="__main__":
    _,m=train()
    print(json.dumps(dict(model=m,policy_cases_verified=exhaustive_check()),indent=2))
