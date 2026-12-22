"""Local, bounded adaptive routing between existing benign regression engines."""
from contextlib import closing
from pathlib import Path
import math
import numpy as np
from .engine import MAX_ROWS, discover
from .research23 import discover_sparse, challenge
from .storage import connect, data_dir

ARMS=('linear','native','sparse')
PRIOR=('native','sparse','linear')
# Illustrative work costs affect tie-breaking, not validity gates.
COST={'linear':0.,'native':.03,'sparse':.06}
DB=data_dir()/'estrategias-formulas.sqlite3'


def context(X,y):
    X=np.asarray(X,float); y=np.asarray(y,float)
    if X.ndim!=2 or not 1<=len(X)<=MAX_ROWS or X.shape[0]!=len(y) or y.shape!=(len(X),):
        raise ValueError('Dados inválidos.')
    if not np.isfinite(X).all() or not np.isfinite(y).all():raise ValueError('Dados não finitos.')
    B=np.column_stack((np.ones(len(X)),X)); norm=np.maximum(np.max(np.abs(B),axis=0),1e-100)
    B=B/norm; scale=max(float(np.max(np.abs(y))),1e-100); z=y/scale
    err=float(np.max(np.abs(z-B@np.linalg.lstsq(B,z,rcond=1e-12)[0])))
    return 'linear-fit' if err<1e-5 else ('curva-1d' if X.shape[1]==1 else 'curva-multi')


def execute(arm,X,y,names,seed=42):
    if arm=='sparse':return discover_sparse(X,y,names,seed=seed)
    if arm in ('linear','native'):return discover(X,y,names,seed=seed,quick=arm=='linear')
    raise ValueError('Estratégia fora do catálogo.')


def _store(path):
    c=connect(path)
    with c:
        c.execute('CREATE TABLE IF NOT EXISTS strategy_edges (context TEXT NOT NULL, strategy TEXT NOT NULL,'
                  ' proof TEXT NOT NULL, success INTEGER NOT NULL CHECK(success IN (0,1)), PRIMARY KEY(context,strategy,proof))')
    return c


def feedback(path,key,ctx,arm,record,names,fit_X,external_X,external_y):
    """Only record an independent challenge once; returns whether a new proof was added."""
    if not isinstance(key,str) or not key.strip() or len(key)>120 or arm not in ARMS or ctx not in ('linear-fit','curva-1d','curva-multi'):
        raise ValueError('Identificador de prova ou estratégia inválida.')
    fit_X=np.asarray(fit_X,float); external_X=np.asarray(external_X,float)
    if fit_X.ndim!=2 or external_X.ndim!=2 or external_X.shape[1]!=len(names) or fit_X.shape[1]!=len(names):
        raise ValueError('Vetores de ajuste e desafio incompatíveis.')
    if not len(fit_X) or not np.isfinite(fit_X).all() or not np.isfinite(external_X).all() or len(np.unique(external_X,axis=0))<12:
        raise ValueError('Exija dados finitos e ao menos 12 vetores externos distintos.')
    if set(map(tuple,fit_X)).intersection(map(tuple,external_X)):
        raise ValueError('Desafio contém vetores já vistos no ajuste.')

    m=challenge(record['expressao'],names,external_X,external_y)['metricas']
    good=int(m['acerto']>=.95 and not m['invalidos'])
    with closing(_store(path)) as c,c:
        inserted=c.execute('INSERT OR IGNORE INTO strategy_edges VALUES(?,?,?,?)',(ctx,arm,key,good)).rowcount
    return bool(inserted),m


def scores(path,ctx=None):
    path=Path(path)
    if not path.exists():return {}
    with closing(_store(path)) as c:
        sql='SELECT strategy,COUNT(*),SUM(success) FROM strategy_edges'
        if ctx is not None:return {a:(n,k) for a,n,k in c.execute(sql+' WHERE context=? GROUP BY strategy',(ctx,))}
        return {a:(n,k) for a,n,k in c.execute(sql+' GROUP BY strategy')}


def order(path,ctx,policy='contextual'):
    if policy not in ('contextual','ucb1','native'):raise ValueError('Política inválida.')
    if policy=='native':return PRIOR
    counts=scores(path,ctx if policy=='contextual' else None)
    total=sum(n for n,_ in counts.values())
    if not total:return PRIOR
    def key(arm):
        n,k=counts.get(arm,(0,0))
        if not n:return math.inf
        if policy=='ucb1':return k/n+math.sqrt(2*math.log(total)/n)
        return (k+1)/(n+2)-COST[arm]
    return tuple(sorted(PRIOR,key=key,reverse=True))


def preferred(records):
    """Compare only the native validation splits, never the external holdout."""
    def key(r):
        return (r['selecao']['acerto'],r['treino']['acerto'],r['teste']['acerto'],
                -(r['selecao']['mae'] if r['selecao']['mae'] is not None else math.inf))
    return max(records,key=key)


def run(X,y,names,*,path=DB,seed=42,budget=2):
    if type(budget) is not int or not 1<=budget<=2:raise ValueError('Orçamento de uma ou duas estratégias.')
    ctx=context(X,y); ranking=order(Path(path),ctx); found=[]; tried=[]
    for arm in ranking[:budget]:
        tried.append(arm)
        try:r=execute(arm,X,y,names,seed)
        except ValueError:continue
        found.append((arm,r))
        if r['estado']=='validada_empiricamente':break
    if not found:raise ValueError('Nenhuma candidata no orçamento informado.')
    choice=preferred([r for _,r in found]); arm=next(a for a,r in found if r is choice)
    return {**choice,'aprendizado_estrategia':{'contexto':ctx,'escolhida':arm,'tentadas':tried,'orcamento':budget,'sem_feedback_automatico':True}}
