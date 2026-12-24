"""Independent SMT encoding of abstract decision invariants. Not a physical safety proof."""
from z3 import Bool,If,IntVal,Solver,And,Not,Implies,unsat
valid,critical,warning,risk,twin,vision=[Bool(x) for x in ("valid","critical","warning","risk","twin","vision")]
MONITOR,INSPECT,ESCALATE,STOP=map(IntVal,range(4))
base=If(Not(valid),ESCALATE,If(critical,STOP,If(twin,ESCALATE,If(And(Not(warning),Not(risk)),MONITOR,INSPECT))))
fused=If(Not(valid),ESCALATE,If(And(base==MONITOR,vision),INSPECT,base))
properties={
    "invalid escalates":Implies(Not(valid),fused==ESCALATE),
    "valid critical stops":Implies(And(valid,critical),fused==STOP),
    "valid unsafe twin escalates absent critical":Implies(And(valid,Not(critical),twin),fused==ESCALATE),
    "vision never downgrades valid base":Implies(valid,fused>=base),
    "valid normal visual flag inspects":Implies(And(valid,base==MONITOR,vision),fused==INSPECT),
}
for name,expr in properties.items():
    solver=Solver();solver.add(Not(expr));assert solver.check()==unsat,name
    print(name+": UNSAT counterexample")
