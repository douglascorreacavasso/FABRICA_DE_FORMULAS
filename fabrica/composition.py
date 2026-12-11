"""Busca composicional limitada, unidades e composição segura de expressões."""
import ast,itertools,math
from fractions import Fraction
import numpy as np

def composed_candidates(names,X,y,fit,evaluate):
    """Seleção gulosa de componentes pelo erro de treino; nenhuma leitura do teste."""
    base=[]
    for n in names:
        base.extend([n,f'{n}**2',f'{n}**3',f'{n}**4',f'sin({n})',f'cos({n})',f'log({n})',f'exp({n})',f'sqrt({n})',f'abs({n})',f'tanh({n})',f'1/{n}'])
    for a,b in itertools.combinations(names,2):
        base.extend([f'{a}*{b}',f'{a}/{b}',f'{b}/{a}',f'sin({a}+{b})',f'cos({a}-{b})',f'exp({a}+{b})',f'log({a}+{b})',f'sqrt({a}**2+{b}**2)',f'1/({a}+{b})',f'sin({a})*cos({b})',f'sin({b})*cos({a})',f'{a}*sin({b})',f'{b}*sin({a})'])
    target_scale=max(float(np.max(np.abs(y))),1e-300); yy=y/target_scale
    terms=[]; cols=[]
    for t in base:
        v=evaluate(t,names,X)
        if not np.isfinite(v).all():continue
        m=float(np.max(np.abs(v)))
        if not m:continue
        z=v/m; z=z-z.mean(); norm=np.linalg.norm(z)
        if norm<1e-13:continue
        terms.append(t); cols.append(z/norm)
    if cols:
        B=np.column_stack(cols); residual=yy-yy.mean(); chosen=[]
        for _ in range(min(5,len(terms),(len(X)//2)-1)):
            scores=np.abs(B.T@residual); scores[chosen]=-1
            j=int(np.argmax(scores))
            if scores[j]<1e-12:break
            chosen.append(j); A=np.column_stack([np.ones(len(X)),B[:,chosen]])
            coef=np.linalg.lstsq(A,yy,rcond=None)[0]; residual=yy-A@coef
            yield 'composição esparsa',fit(['1']+[terms[k] for k in chosen],names,X,y)
            if np.max(np.abs(residual))<1e-12:break
    # Busca de frequência contínua por grade + refinamento local; orçamento limitado.
    if len(names)==1 and len(X)>=16:
        n=names[0]; v=X[:,0]; span=float(np.ptp(v));
        if not math.isfinite(span) or span<=0:return
        lo=.1/span; hi=12*math.pi/span
        def error(w):
            A=np.column_stack([np.ones(len(v)),np.sin(w*v),np.cos(w*v)])
            c=np.linalg.lstsq(A,yy,rcond=None)[0]
            return float(np.mean((A@c-yy)**2))
        grid=np.linspace(lo,hi,40); errors=[error(w) for w in grid]; k=int(np.argmin(errors)); center=grid[k]; step=grid[1]-grid[0]
        from scipy.optimize import minimize_scalar
        r=minimize_scalar(error,bounds=(max(lo,center-step),min(hi,center+step)),method='bounded',options={'xatol':1e-13,'maxiter':80})
        if r.success:
            w=float(r.x);yield 'periódica ajustável',fit(['1',f'sin({w:.17g}*{n})',f'cos({w:.17g}*{n})'],names,X,y)
        # Exponencial de taxa ajustável, grade de taxas com limite de expoente.
        m=max(float(np.max(np.abs(v))),1e-300)
        if math.isfinite(m) and m>1e-200:
            def err_exp(rate):
                A=np.column_stack([np.ones(len(v)),np.exp(rate*v)])
                c=np.linalg.lstsq(A,yy,rcond=None)[0];return float(np.mean((A@c-yy)**2))
            grid=np.linspace(-12/m,12/m,35); k=int(np.argmin([err_exp(r) for r in grid]));step=grid[1]-grid[0];center=grid[k]
            r=minimize_scalar(err_exp,bounds=(max(grid[0],center-step),min(grid[-1],center+step)),method='bounded',options={'xatol':1e-13,'maxiter':80})
            if r.success:yield 'exponencial ajustável',fit(['1',f'exp({float(r.x):.17g}*{n})'],names,X,y)

def compose(outer,names,replacements):
    from .engine import compile_expr,names_ok
    compile_expr(outer,names)
    if not isinstance(replacements,dict) or not replacements or not set(replacements)<=set(names):raise ValueError('Substituições inválidas.')
    # Replacements are expressions in the original variables; simultaneous, not recursive.
    trees={}
    for n,e in replacements.items():compile_expr(e,names);trees[n]=ast.parse(e,mode='eval').body
    class Replace(ast.NodeTransformer):
        def visit_Name(self,node):return trees.get(node.id,node)
    expression=ast.unparse(Replace().visit(ast.parse(outer,mode='eval')))
    compile_expr(expression,names)
    return expression

DIMENSIONS=('M','L','T','I','K','N','J')
ZERO=(Fraction(0),)*7

def dimensions(expr,names,units):
    """Dimensões SI: expoentes racionais; constantes literais são adimensionais."""
    from .engine import compile_expr
    compile_expr(expr,names)
    if not isinstance(units,dict) or set(units)!=set(names):raise ValueError('Informe dimensões para todas as variáveis.')
    def parse(u):
        if not isinstance(u,list) or len(u)!=7:raise ValueError('Cada dimensão exige 7 expoentes SI.')
        if any(type(v) not in (int,str) or len(str(v))>16 for v in u):raise ValueError('Expoente dimensional inválido.')
        try:d=tuple(Fraction(v) for v in u)
        except (ValueError,ZeroDivisionError):raise ValueError('Expoente dimensional inválido.')
        if any(abs(v)>100 or v.denominator>1000 for v in d):raise ValueError('Expoente dimensional excessivo.')
        return d
    env={n:parse(u) for n,u in units.items()}
    def walk(n):
        if isinstance(n,ast.Constant):return ZERO
        if isinstance(n,ast.Name):return ZERO if n.id=='pi' else env[n.id]
        if isinstance(n,ast.UnaryOp):return walk(n.operand)
        if isinstance(n,ast.Call):
            d=walk(n.args[0]); f=n.func.id
            if f=='abs':return d
            if f=='sqrt':return tuple(v/2 for v in d)
            if d!=ZERO:raise ValueError(f'{f} exige argumento adimensional.')
            return ZERO
        a,b=walk(n.left),walk(n.right)
        if isinstance(n.op,(ast.Add,ast.Sub)):
            if a!=b:raise ValueError('Soma/subtração com dimensões incompatíveis.')
            return a
        if isinstance(n.op,ast.Mult):return tuple(x+y for x,y in zip(a,b))
        if isinstance(n.op,ast.Div):return tuple(x-y for x,y in zip(a,b))
        if b!=ZERO:raise ValueError('Expoente deve ser adimensional.')
        if a==ZERO:return ZERO
        p=n.right;sign=1
        if isinstance(p,ast.UnaryOp):sign=-1 if isinstance(p.op,ast.USub) else 1;p=p.operand
        if not isinstance(p,ast.Constant):raise ValueError('Base dimensional exige expoente literal constante.')
        exponent=sign*Fraction(str(p.value))
        if abs(exponent)>100 or exponent.denominator>1000:raise ValueError('Expoente dimensional excessivo.')
        return tuple(x*exponent for x in a)
    out=walk(ast.parse(expr,mode='eval').body)
    return {k:str(v) for k,v in zip(DIMENSIONS,out)}
