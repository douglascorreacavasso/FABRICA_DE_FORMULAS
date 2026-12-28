"""Bounded CAIN R24 pure arithmetic exploration; symbolic syntax planning then Fraction oracle."""
import ast, hashlib, itertools, json, math, random, shutil, sqlite3, subprocess
from contextlib import closing
from fractions import Fraction
from pathlib import Path
ENGINE=Path(__file__).with_name("cain24")
SHAPES=(((0,1),2),3),((0,(1,2)),3),((0,1),(2,3)),(0,((1,2),3)),(0,(1,(2,3)))
OPS="+-*/"
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def inputs(v,t):
    if not isinstance(v,list) or len(v)!=4 or any(type(a) is not int or not 1<=a<=99 for a in v) or type(t) is not int or abs(t)>100000:raise ValueError("quatro inteiros e alvo inteiro")
def op(a,b,o):
    return a+b if o=="+" else a-b if o=="-" else a*b if o=="*" else a/b
def build(shape,vals,ops):
    if type(shape) is int:return Fraction(vals[shape]),str(vals[shape])
    a,x=build(shape[0],vals,ops);b,y=build(shape[1],vals,ops);o=next(ops)
    return op(a,b,o),f"({x}{o}{y})"
def checked(expr,vals,target):
    used=[]
    def ev(x):
        if isinstance(x,ast.Constant) and type(x.value) is int and 1<=x.value<=99:
            used.append(x.value);return Fraction(x.value),("n",x.value)
        if not isinstance(x,ast.BinOp):raise ValueError("arithmetic only")
        a,k=ev(x.left);b,l=ev(x.right)
        o={ast.Add:"+",ast.Sub:"-",ast.Mult:"*",ast.Div:"/"}.get(type(x.op))
        if not o:raise ValueError("operator")
        parts=[k,l]
        if o in "+*":
            # Flatten associativity and canonicalise commutative order: avoid rearrangements only.
            parts=[z for p in parts for z in (p[1:] if p[0]==o else (p,))]
            parts=sorted(parts,key=canon)
        return op(a,b,o),(o,*parts)
    if not isinstance(expr,str) or len(expr)>100:raise ValueError("expression")
    a,k=ev(ast.parse(expr,mode="eval").body)
    if sorted(used)!=sorted(vals) or a!=target:raise ValueError("oracle")
    from .engine import evaluate
    native=float(evaluate(expr,["x"],[[0]])[0])
    if not math.isfinite(native) or abs(native-target)>1e-8:raise ValueError("native evaluator")
    return digest(k)
def solve_shape(vals,target,i,excluded):
    if type(i) is not int or not 0<=i<len(SHAPES):raise ValueError("shape")
    work=0
    for v in sorted(set(itertools.permutations(vals))):
        for ops in itertools.product(OPS,repeat=3):
            work+=1
            try:a,e=build(SHAPES[i],v,iter(ops))
            except ZeroDivisionError:continue
            if a!=target:continue
            try:k=checked(e,vals,target)
            except (ValueError,ZeroDivisionError):continue
            if k not in excluded:return e,k,work
    return None,None,work
def request():
    def a(id,req,assign):return {"id":id,"role":id,"requires":req,"delta":[],"assign":assign}
    return {"version":3,"id":"arithmetic-variation","goal":"plan",
      "context":{"domain":"pure-four-integer-arithmetic","initial":[0,0],"limits":[5,1],"target":[[0,1,5],[1,1,1]],
      "actions":[a(f"shape_{i}",[[0,0,0]],[[0,i]]) for i in range(1,6)]+[a("oracle",[[0,1,5],[1,0,0]],[[1,1]])],"horizon":2},
      "constraints":{"budget":300,"alternatives":5}}
def bridge(file,x):
    node=shutil.which("node")
    if not node:raise RuntimeError("CAIN Node indisponível")
    r=subprocess.run([node,str(ENGINE/file)],input=canon(x),encoding="utf-8",text=True,capture_output=True,timeout=15,check=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0));return json.loads(r.stdout)
def generate_shapes():
    o=bridge("bridge-r24.cjs",{"action":"request","request":request(),"memory":{}});r=o["result"]
    if o["ok"] is not True or r["version"]!=3 or r["id"]!="arithmetic-variation" or type(r["used"]) is not int or not 0<=r["used"]<=300:raise ValueError("planner")
    out=[]
    for a in r["alternatives"]:
        i,verified=a["state"]
        if i not in range(1,6) or verified!=1 or a["path"]!=[f"shape_{i}","oracle"] or a["roles"]!=a["path"] or a["cost"]!=2 or i-1 in out:raise ValueError("replay")
        out.append(i-1)
    if set(out)!=set(range(5)):raise ValueError("plan coverage")
    return out,r["used"]
def row_for(vals,target,i,excluded,cycle):
    inputs(vals,target)
    if not isinstance(excluded,list) or any(not isinstance(k,str) or len(k)!=64 for k in excluded):raise ValueError("exclusion")
    expr,key,work=solve_shape(vals,target,i,set(excluded))
    features=[round(v*1000/99) for v in sorted(vals)]+[round((target+100000)/200),i*250,(4-len(set(vals)))*250,min(1000,len(excluded)*200)]
    d=dict(vals=vals,target=target,shape=i,excluded=sorted(excluded),cycle=cycle,expression=expr,key=key,work=work,features=features,label=int(expr is not None))
    return {**d,"receipt":digest(d)}
def explore(base,project,vals,target,prior):
    inputs(vals,target)
    excluded=[]
    for expr in prior:
        try:k=checked(expr,vals,target)
        except (ValueError,ZeroDivisionError,SyntaxError):continue
        if k not in excluded:excluded.append(k)
    try:shapes,used=generate_shapes()
    except (OSError,ValueError,RuntimeError,KeyError,TypeError,subprocess.SubprocessError):return {"status":"cain_unavailable","candidates":[]}
    proj=digest(project.strip())
    path=Path(base)/"cain_r24"/"formulas"/proj/"experiencia.sqlite"
    path.parent.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(path,timeout=5)) as db,db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS receipts (cycle INTEGER, request TEXT, record TEXT, digest TEXT PRIMARY KEY)")
        db.execute("CREATE TABLE IF NOT EXISTS state (name TEXT PRIMARY KEY,snapshot TEXT)")
        req=digest([vals,target,sorted(excluded)])
        cycle=db.execute("SELECT COALESCE(max(cycle),0)+1 FROM receipts").fetchone()[0]
        existing=db.execute("SELECT cycle FROM receipts WHERE request=? LIMIT 1",(req,)).fetchone()
        if existing:cycle=existing[0]
        rows=[]
        for (raw,) in db.execute("SELECT record FROM receipts ORDER BY cycle,rowid"):
            r=json.loads(raw)
            # The independently verified result and work are reproduced from bounded pure input.
            if r!=row_for(r["vals"],r["target"],r["shape"],r["excluded"],r["cycle"]):raise ValueError("stored receipt mismatch")
            rows.append(r)
        new=[];seen={r["receipt"] for r in rows};result=[];known=excluded[:]
        for i in shapes:
            r=row_for(vals,target,i,known,cycle)
            result.append(r)
            if r["key"]:known.append(r["key"])
            if r["receipt"] not in seen:
                if len(rows)+len(new)>=100:raise RuntimeError("archive full; preserve")
                new.append(r)
        states={k:json.loads(v) for k,v in db.execute("SELECT name,snapshot FROM state")}
        out=bridge("formula-memory.cjs",{"project":proj,"rows":rows+new,"added":[r["receipt"] for r in new],"state":states})
        for r in new:db.execute("INSERT INTO receipts VALUES(?,?,?,?)",(cycle,req,canon(r),r["receipt"]))
        for k,v in out["state"].items():db.execute("INSERT OR REPLACE INTO state VALUES(?,?)",(k,canon(v)))
    proposals=[{"expression":r["expression"],"exact":str(target),"verified":True,"structure":r["shape"],"receipt":r["receipt"]} for r in result if r["label"]]
    return {"status":"candidato_verificado" if proposals else "abstencao","engine":"CAIN R24 typed syntax plans + exact Fraction receiver","planner_used":used,"arithmetic_evaluations":sum(r["work"] for r in result),"candidates":proposals,"negative_shapes":sum(not r["label"] for r in result),"new_receipts":len(new),"graph":out["stats"],"ranking_previous":out["ranking_previous"],"neural":out["neural"],"automatic_promotion":False}

