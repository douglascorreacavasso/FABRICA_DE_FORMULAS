"""Seleção por erro de validação, com parcimônia em empate numérico."""
from __future__ import annotations
import math
import numpy as np

def grouped_mae(p,y,idx):
    e=np.abs(np.asarray(p,float)-np.asarray(y,float))
    if not np.isfinite(e).all(): return None
    counts=np.bincount(idx)
    sums=np.bincount(idx,weights=e)
    value=float(np.mean(sums/counts))
    return value if math.isfinite(value) else None

def choose(scored, scale):
    # scored: (legacy-key, family, expression, train, selection).
    # Holdout is intentionally absent from the interface.
    valid=[v for v in scored if v[4]["mae_grupos"] is not None and v[3]["mae_grupos"] is not None]
    if not valid: return min(scored,key=lambda v:v[0]), [], []
    best_accuracy=max(v[4]["acerto"] for v in valid)
    accepted=[v for v in valid if v[4]["acerto"]==best_accuracy]
    # Validation sample size penalizes extra syntax more heavily when the evidence
    # is thin. This is a declared heuristic, not a statistical BIC estimate.
    n=max(1,accepted[0][4]["distintos"])
    def score(v):
        relative=v[4]["mae_grupos"]/max(scale,1e-300)
        return math.log(max(relative,1e-12)) + .30*math.log(max(2,n))/n*v[0][2]
    best_score=min(score(v) for v in accepted)
    near=[v for v in accepted if score(v)<=best_score+math.log(1.10)]
    winner=min(near,key=lambda v:(v[0][2],-v[3]["acerto"],score(v),v[3]["mae_grupos"]))
    # Keep one representative per distinct expression; include the best rivals
    # by loss, and ensure known near ties have priority.
    def distinct(rows):
        seen={winner[2]}; out=[winner]
        for v in rows:
            if v[2] not in seen:
                out.append(v);seen.add(v[2])
        return out
    ordered=distinct(sorted(accepted,key=lambda v:(score(v),v[0][2],v[3]["mae_grupos"])))
    strict=distinct(sorted(near,key=lambda v:(score(v),v[0][2])))
    # The factory already caps its candidate search; bound the probe summary.
    return winner,ordered[:16],strict[:16]

def compact(v):
    return {"familia":v[1],"expressao":v[2],"mae_selecao_grupos":v[4]["mae_grupos"],
            "acerto_selecao":v[4]["acerto"],"complexidade":v[0][2]}

def family(kind,expr,names):
    """Recognize a polynomial candidate reduced to fewer active terms."""
    if kind not in ("quadrática","cúbica","composição esparsa"): return kind
    import ast
    def degree(n):
        if isinstance(n,ast.Constant) and isinstance(n.value,(float,int)): return 0
        if isinstance(n,ast.Name) and n.id in names: return 1
        if isinstance(n,ast.UnaryOp): return degree(n.operand)
        if isinstance(n,ast.BinOp):
            a,b=degree(n.left),degree(n.right)
            if a is None or b is None:return None
            if isinstance(n.op,(ast.Add,ast.Sub)): return max(a,b)
            if isinstance(n.op,ast.Mult):return a+b
            if isinstance(n.op,ast.Div) and b==0:return a
            if isinstance(n.op,ast.Pow) and isinstance(n.right,ast.Constant) and type(n.right.value) is int and 0<=n.right.value<=20:return a*n.right.value
        return None
    d=degree(ast.parse(expr,mode="eval").body)
    return {0:"constante",1:"linear",2:"quadrática",3:"cúbica"}.get(d,kind)
