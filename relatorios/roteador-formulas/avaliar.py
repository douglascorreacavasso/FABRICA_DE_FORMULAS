"""Offline synthetic family holdout, external challenge not used to rank predictions."""
import json,tempfile,time
from pathlib import Path
import numpy as np
from fabrica import strategy_learning as S
from fabrica.research23 import challenge

def design(name,x,z,a,b):
    fs={
      'linear1':lambda:a*x+b,'linear2':lambda:a*x+b*z+1,'line_scaled':lambda:b*x-a,
      'line_plane':lambda:a*(x-z)+b,
      'quad':lambda:a*x*x+b*x,'cubic':lambda:a*x**3+b,
      'quadshift':lambda:a*(x-b)**2+2,'sin':lambda:a*np.sin(x)+b,
      'log':lambda:a*np.log(x)+b,'cos':lambda:a*np.cos(x)+b,
      'recip':lambda:a/(x+2)+b,
      'mix':lambda:a*x*x*np.sin(z)+b*z,'mix2':lambda:a*z*z*np.sin(x)+b*x,
      'logmix':lambda:a*np.log(x)+b*np.sin(z),
      'product':lambda:a*x*z+b,'cubicmulti':lambda:a*x*x*z+b*z,
      'quadratic2':lambda:a*x*z+b*z*z,'polyaug':lambda:a*x*z*z+b*x*x,
    }
    return fs[name]()
TRAIN=['linear1','linear2','quad','sin','log','mix','logmix','product','cubicmulti']
TEST=['line_scaled','line_plane','cubic','quadshift','cos','recip','mix2','quadratic2','polyaug']
MULTI={'linear2','line_plane','mix','mix2','logmix','product','cubicmulti','quadratic2','polyaug'}

def task(f,seed):
    r=np.random.default_rng(seed); n=['x','z'] if f in MULTI else ['x'];a,b=r.uniform(.4,2,2)
    def part(count):
        x,z=r.uniform(.2,3.8,(2,count));return np.column_stack((x,z)) if f in MULTI else x[:,None],design(f,x,z,a,b)
    return n,*part(104),*part(37)
def evaluate():
    rows=[]
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'grafo.sqlite3'
        for f in TRAIN:
            for seed in range(10,15):
                n,X,y,H,v=task(f,seed); c=S.context(X,y)
                for arm in S.ARMS:
                    rec=S.execute(arm,X,y,n)
                    S.feedback(p,f'{f}-{seed}',c,arm,rec,n,X,H,v)
        before=S.scores(p)
        for f in TEST:
            for seed in range(100,105):
                n,X,y,H,v=task(f,seed); ctx=S.context(X,y)
                # All choices and bounded expansions are fixed before scoring external challenge.
                replays={}
                for arm in S.ARMS:
                    t=time.perf_counter();rec=S.execute(arm,X,y,n)
                    replays[arm]=(rec,time.perf_counter()-t)
                for policy in ['native','ucb1','contextual']:
                    ranking=S.order(p,ctx,policy)
                    for budget in (1,2):
                        tries=[]
                        for arm in ranking[:budget]:
                            tries.append(replays[arm])
                            if tries[-1][0]['estado']=='validada_empiricamente':break
                        rec=S.preferred([v[0] for v in tries]);res=challenge(rec['expressao'],n,H,v)['metricas']
                        rows.append(dict(family=f,seed=seed,context=ctx,policy=policy,budget=budget,
                                         used=len(tries),first=ranking[0],hit=res['acerto'],pass95=res['acerto']>=.95,
                                         candidates=sum(t[0]['candidatas'] for t in tries),seconds=sum(t[1] for t in tries)))
                runtime=S.run(X,y,n,path=p,budget=2)
                last=rows[-1]; assert challenge(runtime['expressao'],n,H,v)['metricas']['acerto']==last['hit']
        assert S.scores(p)==before
    comparison={}
    for policy in ('native','ucb1','contextual'):
        for budget in (1,2):
            z=[r for r in rows if r['policy']==policy and r['budget']==budget]
            comparison[f'{policy}_{budget}']=dict(n=len(z),pass95=sum(r['pass95'] for r in z),
                accuracy=float(np.mean([r['hit'] for r in z])),attempts=sum(r['used'] for r in z),
                candidates=sum(r['candidates'] for r in z),seconds=sum(r['seconds'] for r in z))
    return dict(train=TRAIN,test=TEST,stored_edges=before,comparison=comparison,rows=rows)
if __name__=='__main__':print(json.dumps(evaluate(),indent=2,ensure_ascii=False))
