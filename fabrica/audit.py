"""Especialistas automatizados determinísticos, não agentes LLM."""
import argparse,json,time,tempfile
from pathlib import Path
import numpy as np
from .engine import evaluate,discover,split,metrics
from .storage import save,listing
from .inputs import csv_data,features

def rejects(fn):
    try:fn()
    except ValueError:return
    raise AssertionError('Entrada inválida aceita')

def run(cycles=10000,seed=20261211,out='RELATORIO_CICLOS.json'):
    rng=np.random.default_rng(seed); start=time.time(); counts={}; failures=[]; out=Path(out)
    def report(done):
        r={'ciclos_solicitados':cycles,'ciclos_executados':done,'semente':seed,'especialistas':counts,'participacoes':sum(v['executados'] for v in counts.values()),'falhas':failures,'segundos':round(time.time()-start,3),'metodo':'Verificadores programáticos, não LLMs independentes. Cenários não exaustivos.'}; tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(out);return r
    with tempfile.TemporaryDirectory() as d:
        db=Path(d)/'audit.sqlite3'
        for i in range(cycles):
            x=rng.uniform(.2,5,(30,2)); a,b,c=rng.integers(-20,21,3); y=a*x[:,0]+b*x[:,1]+c; expr=f'({a})*x+({b})*z+({c})'
            def numeric(): np.testing.assert_allclose(evaluate(expr,['x','z'],x),y,atol=1e-10)
            def discovery():
                if i%100==0:
                    k=(i//100)%5; xx=x[:,:1]; v=xx[:,0]; yy=[v*v+2*v-1,2*np.sin(v)+1,4/(v+2),3*np.log(v)+2,2*np.exp(v)-1][k]; h=discover(xx,yy,['x'],seed=i); assert h['estado']=='validada_empiricamente',h; np.testing.assert_allclose(evaluate(h['expressao'],['x'],xx),yy,rtol=1e-5,atol=1e-6)
                else:
                    h=discover(x,y,['x','z'],seed=i,quick=True); assert h['estado']=='validada_empiricamente',h; np.testing.assert_allclose(evaluate(h['expressao'],['x','z'],x),y,rtol=1e-5,atol=1e-6)
            def isolation():
                X=np.repeat(x,2,axis=0); Y=np.repeat(y,2); groups,_=split(X,Y,i); sets=[set(map(tuple,k[0])) for k in groups]; assert not any(sets[j]&sets[k] for j in range(3) for k in range(j))
            def bad_data():rejects(lambda:discover(np.full((20,1),np.nan),np.zeros(20),['x'])); rejects(lambda:discover(np.ones((20,1)),np.ones(20),['x']))
            def syntax():rejects(lambda:evaluate(['x.__class__','__import__("os")','x[0]','[x]','True','1e999'][i%6],['x'],x[:,:1]))
            def domain():assert np.isnan(evaluate('sqrt(-x)',['x'],x[:,:1])).all(); assert metrics(evaluate('1/(x-x)',['x'],x[:,:1]),y)['invalidos']==len(y)
            def precision():np.testing.assert_allclose(evaluate('1e-15*x',['x'],x[:,:1]),1e-15*x[:,0],rtol=1e-14,atol=0)
            def ingestion():
                X,Y,N=csv_data(f'x,y\n{i},{i+1}\n'); assert X==[[float(i)]] and Y==[float(i+1)] and N==['x']; assert features('a.txt',b'um dois um')['caracteristicas']['palavras_distintas']==2
            def persistence():
                v={'expressao':expr,'ciclo':i}; ident=save(v,db); assert ident==save(v,db); assert any(r['id']==ident for r in listing(db))
            agents=[('aritmetica',numeric),('descoberta',discovery),('isolamento',isolation),('dados_invalidos',bad_data),('seguranca_AST',syntax),('dominio',domain),('precisao',precision),('ingestao',ingestion)]
            if i%100==0:agents.append(('persistencia',persistence))
            for name,fn in agents:
                stat=counts.setdefault(name,{'executados':0,'falhas':0});stat['executados']+=1
                try:fn()
                except Exception as e:stat['falhas']+=1;failures.append({'ciclo':i+1,'especialista':name,'erro':str(e),'tipo':type(e).__name__})
            if failures:return report(i+1)
            if (i+1)%500==0:report(i+1);print(f'{i+1}/{cycles}',flush=True)
        return report(cycles)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cycles',type=int,default=10000);p.add_argument('--seed',type=int,default=20261211);p.add_argument('--out',default='RELATORIO_CICLOS.json');a=p.parse_args();r=run(a.cycles,a.seed,a.out);print(json.dumps(r,ensure_ascii=False));raise SystemExit(bool(r['falhas']))
