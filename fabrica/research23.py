"""Bounded symbolic search, independent challenges, and sparse dynamics. No eval."""
import ast,itertools,math
from fractions import Fraction
import numpy as np
from .engine import compile_expr,evaluate,names_ok,split,metrics,within,MAX_ROWS
from .composition import dimensions

def polynomial(expr,names):
    """Exact formal polynomial over rational constants; no division by variables.
    Decimal literals are interpreted as their written rational values, not float arithmetic.
    """
    compile_expr(expr,names); zero=(0,)*len(names)
    def add(a,b,sign=1):
        r=a.copy()
        for k,v in b.items():r[k]=r.get(k,Fraction(0))+sign*v
        return {k:v for k,v in r.items() if v}
    def mul(a,b):
        if len(a)*len(b)>1024:raise ValueError('Orçamento polinomial excedido.')
        r={}
        for k,v in a.items():
            for l,w in b.items():
                m=tuple(x+y for x,y in zip(k,l));r[m]=r.get(m,Fraction(0))+v*w
        if len(r)>256 or any(sum(k)>32 or max(v.numerator.bit_length(),v.denominator.bit_length())>4096 for k,v in r.items()):raise ValueError('Orçamento polinomial excedido.')
        return {k:v for k,v in r.items() if v}
    def walk(n):
        if isinstance(n,ast.Constant):
            if isinstance(n.value,float):
                raw=ast.get_source_segment(expr,n).replace('_','').lower()
                if len(raw)>100 or ('e' in raw and abs(int(raw.split('e')[1]))>300):raise ValueError('Literal fora do orçamento exato.')
                v=Fraction(raw)
            else:v=Fraction(n.value)
            return {zero:v} if v else {}
        if isinstance(n,ast.Name) and n.id in names:return {tuple(int(v==n.id) for v in names):Fraction(1)}
        if isinstance(n,ast.UnaryOp):return {k:(-v if isinstance(n.op,ast.USub) else v) for k,v in walk(n.operand).items()}
        if isinstance(n,ast.BinOp):
            a=walk(n.left)
            if isinstance(n.op,ast.Pow):
                p=n.right
                if not isinstance(p,ast.Constant) or type(p.value)!=int or not 0<=p.value<=12:raise ValueError('Expoente fora do subconjunto polinomial.')
                r={zero:Fraction(1)}
                for _ in range(p.value):r=mul(r,a)
                return r
            b=walk(n.right)
            if isinstance(n.op,ast.Add):return add(a,b)
            if isinstance(n.op,ast.Sub):return add(a,b,-1)
            if isinstance(n.op,ast.Mult):return mul(a,b)
            if isinstance(n.op,ast.Div) and set(b)=={zero}:return {k:v/b[zero] for k,v in a.items()}
        raise ValueError('Expressão fora do subconjunto polinomial.')
    return walk(ast.parse(expr,mode='eval').body)

def equivalence(a,b,names):
    try:return {'estado':'equivalentes_no_anel_polinomial' if polynomial(a,names)==polynomial(b,names) else 'polinomios_distintos','aviso':'Identidade formal sobre racionais; não garante igualdade de ponto flutuante.'}
    except ValueError:return {'estado':'indeterminado','aviso':'Fora do subconjunto certificado; não cancelar singularidades.'}

def pareto(points):
    """Indices of nondominated finite (error, complexity) points, stable ordering."""
    p=[(float(e),float(c)) for e,c in points]
    if any(not math.isfinite(e) or not math.isfinite(c) or e<0 or c<0 for e,c in p):raise ValueError('Objetivos inválidos.')
    best=math.inf;out=[];last=None
    for i in sorted(range(len(p)),key=lambda i:p[i]):
        e,c=p[i]
        if c<best or p[i]==last:out.append(i);best=c;last=p[i]
    return sorted(out)

def library_terms(names):
    names_ok(names); terms=['1',*names]
    for d in (2,3,4):
        for comb in itertools.combinations_with_replacement(names,d):
            if len(terms)>=180:break
            terms.append('*'.join(comb))
    for n in names:terms.extend([f'sin({n})',f'cos({n})',f'tanh({n})',f'log({n})',f'exp({n})',f'sqrt({n})',f'1/({n})',f'sin({n}**2)',f'cos({n}**2)'])
    for a,b in itertools.combinations(names,2):terms.extend([f'{a}/{b}',f'{b}/{a}',f'sin({a}*{b})',f'cos({a}*{b})',f'1/(1+({a}-{b})**2)',f'{a}**2*sin({b})',f'{b}**2*sin({a})'])
    return list(dict.fromkeys(terms))[:400]

def sparse_candidates(X,y,names,units=None,target_units=None,thresholds=(1e-8,1e-5,1e-3,.01,.05)):
    """STLSQ-inspired normalized sparse regression; supplied units constrain terms.
    All coefficients dimensionless in constrained mode; no inference of coefficient units.
    """
    X=np.asarray(X,float);y=np.asarray(y,float)
    if X.ndim!=2 or y.shape!=(len(X),) or X.shape[1]!=len(names) or not np.isfinite(X).all() or not np.isfinite(y).all():raise ValueError('Dados inválidos.')
    terms=[];cols=[]
    for t in library_terms(names):
        if units is not None:
            try:
                if dimensions(t,names,units)!=target_units:continue
            except ValueError:continue
        v=evaluate(t,names,X)
        if np.isfinite(v).all() and np.max(np.abs(v))>0:terms.append(t);cols.append(v)
    if not cols:return []
    A=np.column_stack(cols);scale=np.max(np.abs(A),axis=0);B=A/scale;ys=max(np.max(np.abs(y)),1e-300);z=y/ys
    # Bound rank and prevent underdetermined full-library regression via correlation screening.
    cap=max(1,min(len(terms),len(X)//2,64)); norm=np.linalg.norm(B,axis=0);score=np.abs(B.T@z)/norm
    active=np.argsort(-score,kind='stable')[:cap];out=[]
    for threshold in thresholds:
        ids=active.copy()
        for _ in range(12):
            if not len(ids):break
            c=np.linalg.lstsq(B[:,ids],z,rcond=1e-12)[0];keep=np.abs(c)>=threshold
            if keep.all():
                coef=c*ys/scale[ids]
                if np.isfinite(coef).all():out.append('+'.join(f'({v:.17g})*({terms[j]})' for j,v in zip(ids,coef)))
                break
            ids=ids[keep]
    if (units is None or target_units==dimensions('1',names,units)):out.append('0')
    return list(dict.fromkeys(out))

def discover_sparse(X,y,names,seed=42,atol=1e-6,rtol=1e-5,units=None,target_units=None):
    names_ok(names);X=np.asarray(X,float);y=np.asarray(y,float)
    if X.ndim!=2 or y.ndim!=1 or X.shape!=(len(y),len(names)) or len(y)>MAX_ROWS or not np.isfinite(X).all() or not np.isfinite(y).all():raise ValueError('Dados inválidos.')
    if (units is None)!=(target_units is None):raise ValueError('Informe dimensões de entrada e saída juntas.')
    if units is not None:
        from .composition import DIMENSIONS
        if not isinstance(target_units,list) or len(target_units)!=7:raise ValueError('Saída exige 7 dimensões.')
        target_units=dimensions('out',['out'],{'out':target_units})
        dimensions('1',names,units)
    (tr,sel,te),n=split(X,y,seed);return _select(tr,sel,te,names,atol,rtol,units,target_units,n,seed)

def _select(tr,sel,te,names,atol,rtol,units,target_units,n,seed):
    def score(e,d):
        X,y=d;p=evaluate(e,names,X);m=metrics(p,y,atol,rtol)
        _,idx=np.unique(X,axis=0,return_inverse=True);ok=within(p,y,atol,rtol);good=np.ones(idx.max()+1,bool);np.logical_and.at(good,idx,ok);m['acerto_linhas']=m['acerto'];m['acerto']=float(good.mean());m['distintos']=len(good);return m
    cand=[]
    for e in sparse_candidates(*tr,names,units,target_units):
        try:
            if units is not None and dimensions(e,names,units)!=target_units:continue
            t,s=score(e,tr),score(e,sel);c=sum(1 for _ in ast.walk(ast.parse(e,mode='eval')));cand.append((e,t,s,c))
        except ValueError:continue
    if not cand:raise ValueError('Nenhuma candidata esparsa dentro do orçamento/restrições.')
    front=pareto([(1-v[2]['acerto'],v[3]) for v in cand]);e,t,s,c=min(cand,key=lambda v:(-v[2]['acerto'],-v[1]['acerto'],v[3],v[2]['mae'] if v[2]['mae'] is not None else math.inf));h=score(e,te)
    status='validada_empiricamente' if min(t['acerto'],s['acerto'],h['acerto'])>=.95 and h['distintos']>=3 and not any(m['invalidos'] for m in (t,s,h)) else 'candidata'
    return {'expressao':e,'familia':'biblioteca esparsa V2.3','variaveis':names,'treino':t,'selecao':s,'teste':h,'estado':status,'distintos':n,'semente':seed,'candidatas':len(cand),'pareto':[{'expressao':cand[i][0],'selecao':cand[i][2],'complexidade':cand[i][3]} for i in front],'tolerancias':{'abs':atol,'rel':rtol},'aviso':'Validação empírica; não prova ou garantia de extrapolação. Coeficientes adimensionais no modo dimensional.'}

def challenge(expr,names,X,y,atol=1e-6,rtol=1e-5):
    p=evaluate(expr,names,X);m=metrics(p,y,atol,rtol);y=np.asarray(y,float);bad=np.flatnonzero(~within(p,y,atol,rtol))
    return {'metricas':m,'contraexemplos':[{'entrada':list(map(float,X[i])),'esperado':float(y[i]),'obtido':float(p[i]) if np.isfinite(p[i]) else None} for i in bad[:20]],'total_contraexemplos':len(bad),'aviso':'Conjunto externo fornecido; não usado no ajuste.'}

def dynamics(t,X,dX,names,atol=1e-6,rtol=1e-5):
    """Measured derivatives required. Chronological blocks, no numerical differentiation leakage."""
    names_ok(names);t=np.asarray(t,float);X=np.asarray(X,float);dX=np.asarray(dX,float)
    if t.ndim!=1 or not 30<=len(t)<=MAX_ROWS or X.shape!=(len(t),len(names)) or dX.shape!=X.shape or not all(np.isfinite(a).all() for a in (t,X,dX)) or not np.all(np.diff(t)>0):raise ValueError('Tempo estritamente crescente, estados e derivadas medidas exigidos (30+).')
    a=int(.6*len(t));b=int(.8*len(t));out={}
    for i,n in enumerate(names):
        out[n]=_select((X[:a],dX[:a,i]),(X[a:b],dX[a:b,i]),(X[b:],dX[b:,i]),names,atol,rtol,None,None,len(np.unique(X,axis=0)),None)
    return {'equacoes':out,'blocos':[a,b-a,len(t)-b],'aviso':'Derivadas fornecidas, teste temporal; não certifica estabilidade ou integração de trajetórias.'}
