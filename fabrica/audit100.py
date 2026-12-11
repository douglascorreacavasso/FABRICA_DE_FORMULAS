"""100k reproducible adversarial cycles; programmed verifiers, not LLMs."""
import argparse,json,time,hashlib,tempfile
from pathlib import Path
import numpy as np
from .engine import evaluate,metrics,compile_expr,split
from .research23 import equivalence,pareto,discover_sparse,challenge,dynamics
from .storage import save,concepts
from .composition import dimensions
from .audit import rejects

def run(cycles,seed,out):
    if cycles<1:raise ValueError('Ciclos positivos.')
    rng=np.random.default_rng(seed);counts={};fail=[];trace=hashlib.sha256();start=time.monotonic();out=Path(out);names=['x','z'];L=[0,1,0,0,0,0,0];T=[0,0,1,0,0,0,0]
    def report(n):
        r={'versao':'2.3','ciclos_solicitados':cycles,'ciclos_executados':n,'semente':seed,'especialistas':counts,'participacoes':sum(c['executados'] for c in counts.values()),'falhas':fail,'sha256_trilha':trace.hexdigest(),'segundos':round(time.monotonic()-start,3),'metodo':'Verificadores programáticos; 5 verificações por ciclo; testes especializados periódicos; interrupção em falha; sem autocorreção LLM.'};tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(out);return r
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'audit.sqlite'
        for i in range(cycles):
            a,b,c=map(int,rng.integers(-20,21,3));x,z=rng.uniform(-3,3,2);e=f'({a})*x+({b})*z+({c})';X=[[x,z]];y=[a*x+b*z+c]
            def arith():assert abs(evaluate(e,names,X)[0]-y[0])<1e-11
            def exact():
                f=f'(x+({a}))**2';g=f'x*x+({2*a})*x+({a*a})';assert equivalence(f,g,names)['estado']=='equivalentes_no_anel_polinomial';assert equivalence(f,g+'+1',names)['estado']=='polinomios_distintos'
            def numeric():
                scale=10.**int(rng.integers(-300,301));p=scale*1.1;assert metrics([p],[scale],atol=0,rtol=.01)['acerto']==0;assert metrics([p],[scale],atol=0,rtol=.2)['acerto']==1;assert metrics([1e308],[-1e308],atol=1e308,rtol=.1)['acerto']==0
            def frontier():
                points=[tuple(map(int,r)) for r in rng.integers(0,12,(6,2))];expected=[j for j,(v,w) in enumerate(points) if not any(q<=v and r<=w and (q<v or r<w) for q,r in points)];assert pareto(points)==expected
            def counter():
                d=challenge(e,names,X,[y[0]+1],atol=0,rtol=0);assert d['total_contraexemplos']==1 and d['contraexemplos'][0]['esperado']==y[0]+1
            def domain():
                assert equivalence('x/x','1',names)['estado']=='indeterminado';rejects(lambda:compile_expr('x.__class__',names));assert metrics(evaluate('1/(x-x)',names,X),y)['invalidos']==1
            def discovery():
                k=(i//200)%4;xx=rng.uniform(-1,1,(200,2));v,w=xx.T;amp=float(rng.uniform(1,4));off=float(rng.uniform(-2,2));fs=[lambda v,w:amp*v*v*w+3*w**3+off,lambda v,w:amp*np.sin(v*w)+3*w,lambda v,w:amp*np.cos(v*v)+off,lambda v,w:amp*v**4+2*w**3+off];f=fs[k];r=discover_sparse(xx,f(v,w),names,seed=i);assert r['estado']=='validada_empiricamente',r;zz=rng.uniform(-1.2,1.2,(50,2));assert challenge(r['expressao'],names,zz,f(*zz.T))['total_contraexemplos']==0,r
            def dim():
                xx=rng.uniform(.2,2,(80,2));r=discover_sparse(xx,3*xx[:,0]/xx[:,1],names,seed=i,units={'x':L,'z':T},target_units=[0,1,-1,0,0,0,0]);assert r['estado']=='validada_empiricamente',r;assert dimensions(r['expressao'],names,{'x':L,'z':T})['T']=='-1'
            def dynamic():
                t=np.linspace(0,2,100);v=np.exp(-.4*t);r=dynamics(t,v[:,None],(-.4*v)[:,None],['x']);assert r['equacoes']['x']['estado']=='validada_empiricamente',r
            def memory():
                r={'expressao':e,'variaveis':names,'estado':'validada_empiricamente','ciclo':i};ident=save(r,db);assert ident==save(r,db);assert concepts(db)
            def isolation():
                xx=rng.uniform(-1,1,(20,2));g,n=split(np.repeat(xx,2,axis=0),np.repeat(xx[:,0],2),i);s=[set(map(tuple,v[0])) for v in g];assert n==20 and not any(s[j]&s[k] for j in range(3) for k in range(j))
            agents=[('aritmetica',arith),('equivalencia',exact),('precisao_extrema',numeric),('pareto',frontier),('contraexemplos',counter)]
            if i%10==0:agents.extend([('dominio_seguranca',domain),('isolamento',isolation)])
            if i%200==0:agents.append(('descoberta_esparsa',discovery))
            if i%500==0:agents.extend([('dimensional',dim),('memoria',memory)])
            if i%1000==0:agents.append(('dinamica',dynamic))
            for n,fn in agents:
                stat=counts.setdefault(n,{'executados':0,'falhas':0});stat['executados']+=1
                try:fn()
                except Exception as exc:stat['falhas']+=1;fail.append({'ciclo':i+1,'especialista':n,'tipo':type(exc).__name__,'erro':str(exc)[:3000]})
            trace.update(f'{i}:{a}:{b}:{c}:{x.hex()}:{z.hex()}:{len(fail)}'.encode())
            if fail:return report(i+1)
            if (i+1)%5000==0:report(i+1);print(f'{i+1}/{cycles}',flush=True)
        return report(cycles)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cycles',type=int,default=100000);p.add_argument('--seed',type=int,default=230100);p.add_argument('--out',default='RELATORIO_CICLOS.json');a=p.parse_args();r=run(a.cycles,a.seed,a.out);print(json.dumps(r,ensure_ascii=False));raise SystemExit(bool(r['falhas']))
