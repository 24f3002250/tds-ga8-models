# Q4 Formaliser — instance FG-379345C57F — OR-Tools CP-SAT
# Reconciled per Section G: J5 cleared for M5 (Section F waived). Section E = distractor (ignored).
# Section E2 HARD: M1 runs EXACTLY 3 jobs. Capacity <=4 per line. Target total cost <= 35.
from ortools.sat.python import cp_model
INSTANCE = "FG-379345C57F"
M = ["M1","M2","M3","M4","M5","M6"]
tier = {m:i+1 for i,m in enumerate(M)}  # M1=1 (highest priority) ... M6=6
cost = {
 "J1":{"M1":10,"M2":7,"M3":11,"M4":1,"M5":9,"M6":10},
 "J2":{"M1":7,"M2":3,"M3":13,"M4":9,"M5":13,"M6":12},
 "J3":{"M1":13,"M2":9,"M3":1,"M4":11,"M5":13,"M6":8},
 "J4":{"M1":12,"M2":3,"M3":11,"M4":8,"M5":13,"M6":10},
 "J5":{"M1":12,"M2":8,"M3":10,"M4":9,"M5":1,"M6":8},
 "J6":{"M1":8,"M2":8,"M3":10,"M4":13,"M5":9,"M6":3},
 "J7":{"M1":3,"M2":9,"M3":7,"M4":12,"M5":8,"M6":8},
 "J8":{"M1":2,"M2":8,"M3":10,"M4":8,"M5":8,"M6":8},
 "J9":{"M1":7,"M2":2,"M3":9,"M4":9,"M5":1,"M6":10},
 "J10":{"M1":7,"M2":12,"M3":12,"M4":12,"M5":1,"M6":12},
 "J11":{"M1":12,"M2":12,"M3":11,"M4":1,"M5":8,"M6":10},
 "J12":{"M1":3,"M2":11,"M3":12,"M4":9,"M5":10,"M6":13},
 "J13":{"M1":8,"M2":8,"M3":12,"M4":10,"M5":1,"M6":9},
 "J14":{"M1":9,"M2":12,"M3":10,"M4":11,"M5":1,"M6":8},
 "J15":{"M1":11,"M2":10,"M3":2,"M4":8,"M5":8,"M6":10},
 "J16":{"M1":8,"M2":13,"M3":12,"M4":13,"M5":13,"M6":3},
 "J17":{"M1":12,"M2":8,"M3":1,"M4":9,"M5":8,"M6":12},
 "J18":{"M1":9,"M2":13,"M3":13,"M4":3,"M5":8,"M6":12},
}
clear = {
 "J1":["M1","M4","M5","M6"], "J2":["M2","M5","M6"], "J3":["M1","M2","M3","M5"],
 "J4":["M2","M3","M4"], "J5":["M1","M2","M5","M6"], "J6":["M3","M4","M5","M6"],
 "J7":["M1","M2","M3","M6"], "J8":["M1","M3","M5","M6"], "J9":["M2","M4","M5","M6"],
 "J10":["M4","M5"], "J11":["M2","M4","M6"], "J12":["M1","M2","M5"],
 "J13":["M1","M2","M4","M5"], "J14":["M2","M3","M5","M6"], "J15":["M3","M5"],
 "J16":["M2","M4","M5","M6"], "J17":["M2","M3","M4","M5"], "J18":["M2","M4","M6"],
}
J = list(cost.keys())
sep = [("J1","J13"),("J10","J11"),("J16","J3"),("J13","J18"),("J3","J5")]
prec = [("J12","J5"),("J8","J11"),("J4","J10"),("J4","J5")]  # tier(a) < tier(b)

m = cp_model.CpModel()
x = {(j,k): m.NewBoolVar(f"x_{j}_{k}") for j in J for k in M}
for j in J:
    m.Add(sum(x[j,k] for k in M)==1)
    for k in M:
        if k not in clear[j]:
            m.Add(x[j,k]==0)
for k in M:
    m.Add(sum(x[j,k] for j in J) <= 4)
m.Add(sum(x[j,"M1"] for j in J) == 3)  # Section E2 exact
for a,b in sep:
    for k in M:
        m.Add(x[a,k]+x[b,k] <= 1)
# tier variables
t = {}
for j in J:
    t[j]=m.NewIntVar(1,6,f"t_{j}")
    m.Add(t[j]==sum(tier[k]*x[j,k] for k in M))
for a,b in prec:
    m.Add(t[a] < t[b])
m.Minimize(sum(cost[j][k]*x[j,k] for j in J for k in M))
s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=30
r=s.Solve(m)
print("status",s.StatusName(r))
if r in (cp_model.OPTIMAL,cp_model.FEASIBLE):
    assign={j:[k for k in M if s.Value(x[j,k])][0] for j in J}
    obj=int(s.ObjectiveValue())
    print("objective",obj,"(target <=35)")
    # verify
    from collections import Counter
    cnt=Counter(assign.values())
    print("per-line counts",dict(cnt))
    assert cnt["M1"]==3
    for k in M: assert cnt[k]<=4
    for j in J: assert assign[j] in clear[j]
    for a,b in sep: assert assign[a]!=assign[b]
    for a,b in prec: assert tier[assign[a]]<tier[assign[b]]
    assert sum(cost[j][assign[j]] for j in J)==obj
    print("ALL CHECKS PASS")
    import json
    json.dump({"assignment":assign,"objective":obj}, open("/private/tmp/claude-501/s/185502254673/scratchpad/ga8/formal/solution.json","w"))
    print(json.dumps(assign))
else:
    print("NO SOLUTION")
