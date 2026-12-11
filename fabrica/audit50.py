"""Bancada reproduzível de especialistas programáticos, não LLMs."""
import argparse,json,time,tempfile,hashlib
from pathlib import Path
import numpy as np
from .engine import evaluate,discover,split,metrics,compile_expr
from .composition import compose,dimensions
from .storage import save,listing
from .inputs import csv_data,features
from .audit import rejects

def run(cycles=50000,seed=221250,out='RELATORIO_CICLOS.json'):
    if cycles<=0:raise ValueError('Ciclos positivos exigidos.')
    rng=np.random.default_rng(seed);start=time.monotonic();counts={};failures=[];out=Path(out);families={};trace=hashlib.sha256()
    def report(done):
        r={'versao':'2.2','ciclos_solicitados':cycles,'ciclos_executados':done,'semente':seed,'especialistas':counts,'participacoes':sum(v['executados'] for v in counts.values()),'falhas':failures,'familias_descoberta':families,'sha256_trilha':trace.hexdigest(),'segundos':round(time.monotonic()-start,3),'metodo':'Verificadores programáticos; semente reproduzível; não LLMs; descoberta integral a cada 100 ciclos e rápida a cada 25.'};tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(out);return r
    L=[0,1,0,0,0,0,0];T=[0,0,1,0,0,0,0];names=['x','z']
    with tempfile.TemporaryDirectory() as d:
        db=Path(d)/'db.sqlite'
        for i in range(cycles):
            X=rng.uniform(.3,4,(32,2));x,z=X.T;a,b,c=map(int,rng.integers(-9,10,3));y=a*x+b*z+c;e=f'({a})*x+({b})*z+({c})'
            def arithmetic():np.testing.assert_allclose(evaluate(e,names,X),y,atol=1e-11,rtol=1e-12)
            def composition():
                ex=compose('x**2+z',names,{'x':f'x+({a})','z':f'z*({b})'});np.testing.assert_allclose(evaluate(ex,names,X),(x+a)**2+z*b,atol=1e-11)
            def dimension():
                k=i%4;u={'x':L,'z':T};f=['x/z','sqrt(x**2)','x*z','x+z'][k]
                if k==3:rejects(lambda:dimensions(f,names,u))
                else:
                    r=dimensions(f,names,u);assert (r['L'],r['T'])==[('1','-1'),('1','0'),('1','1')][k]
            def isolation():
                g,n=split(np.repeat(X,2,axis=0),np.repeat(y,2),i);s=[set(map(tuple,v[0])) for v in g];assert n==32 and not any(s[j]&s[k] for j in range(3) for k in range(j))
            def invalid():
                bad=['x.__class__','__import__("os")','x[0]','[x]','True','1e999','sin(x,z)','x//2'][i%8];rejects(lambda:compile_expr(bad,names));rejects(lambda:metrics(y,y,atol=-1));rejects(lambda:compile_expr('x',['for']))
            def domain():
                f=['sqrt(-x)','log(-x)','1/(x-x)'][i%3];assert metrics(evaluate(f,names,X),y)['invalidos']==len(y)
            def precision():
                scale=10.**int(rng.integers(-150,151));np.testing.assert_allclose(evaluate(f'{scale:.17g}*x',names,X),scale*x,rtol=1e-14,atol=0)
            def ingestion():
                x1,y1,n=csv_data(f'x,y\n{i},{a}\n');assert x1==[[float(i)]] and y1==[float(a)] and n==['x'];assert features('t.txt',f'{i} palavra palavra'.encode())['caracteristicas']['palavras_distintas']==2
            def search():
                if i%100==0:
                    k=(i//100)%7;xx=rng.uniform(.3,4,(100,2));v,w=xx.T;amp=float(rng.uniform(1,4));off=float(rng.uniform(-2,2));freq=float(rng.uniform(1.2,2.1));rate=float(rng.uniform(.25,.6));fs=[lambda v,w:amp*np.sin(v+w)+off,lambda v,w:amp*np.sin(v)*np.cos(w)+off,lambda v,w:amp*v/w+off,lambda v,w:amp*np.sqrt(v*v+w*w)+off,lambda v,w:amp*np.sin(freq*v+.2)+off,lambda v,w:amp*np.exp(rate*v)+off,lambda v,w:amp*v**4+off];f=fs[k];nn=names if k<4 else ['x'];h=discover(xx[:,:len(nn)],f(v,w),nn,seed=i);zz=rng.uniform(.3,4,(40,2));assert h['estado']=='validada_empiricamente',h;np.testing.assert_allclose(evaluate(h['expressao'],nn,zz[:,:len(nn)]),f(*zz.T),rtol=1e-5,atol=1e-6);key=f'completa_{k}'
                else:
                    h=discover(X,y,names,seed=i,quick=True);assert h['estado']=='validada_empiricamente',h;np.testing.assert_allclose(evaluate(h['expressao'],names,X),y,rtol=1e-5,atol=1e-6);key='linear_rapida'
                families[key]=families.get(key,0)+1
            def persistence():
                v={'expressao':e,'ciclo':i};ident=save(v,db);assert ident==save(v,db);assert any(r['id']==ident for r in listing(db))
            agents=[('aritmetica',arithmetic),('composicao',composition),('dimensoes',dimension),('isolamento',isolation),('seguranca',invalid),('dominio',domain),('precisao',precision),('ingestao',ingestion)]
            if i%25==0:agents.append(('descoberta',search))
            if i%100==0:agents.append(('persistencia',persistence))
            for name,fn in agents:
                stat=counts.setdefault(name,{'executados':0,'falhas':0});stat['executados']+=1
                try:fn()
                except Exception as ex:stat['falhas']+=1;failures.append({'ciclo':i+1,'especialista':name,'tipo':type(ex).__name__,'erro':str(ex)[:3000]})
            trace.update(X.tobytes());trace.update(f'{i}:{a}:{b}:{c}:{len(failures)}'.encode())
            if failures:return report(i+1)
            if (i+1)%1000==0:report(i+1);print(f'{i+1}/{cycles}',flush=True)
        return report(cycles)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cycles',type=int,default=50000);p.add_argument('--seed',type=int,default=221250);p.add_argument('--out',default='RELATORIO_CICLOS.json');a=p.parse_args();r=run(a.cycles,a.seed,a.out);print(json.dumps(r,ensure_ascii=False));raise SystemExit(bool(r['falhas']))
