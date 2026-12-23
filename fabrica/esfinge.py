"""Adaptação do ESFINGE do MOTRIZ (mesmo autor), versão 0.1.0.
Origem pinada: b7d5206a0f1d61c960220101b72b2efe4ba90fc2, motor.py.
A função original permanece disponível; a extensão compara expressões congeladas
da própria Fábrica, incluindo famílias omitidas pelo motor original.
"""
import numpy as np
from . import engine as p_formula
FAMILIAS = {"reta": ["1", "x"], "parabola": ["1", "x", "x**2"], "cubica": ["1", "x", "x**2", "x**3"], "seno": ["1", "sin(x)"], "raiz": ["1", "sqrt(x)"], "exponencial": ["1", "exp(x)"], "inverso": ["1", "1/(x+1)"]}
def calcular(e, p):
    for k in ("x", "y", "candidatos"):
        if not isinstance(e.get(k), list) or not e[k]: raise ValueError(f"'{k}' precisa ser uma lista de números")
    if any(len(e[k])>1000 for k in ("x","y","candidatos")): raise ValueError("máximo 1000 pontos por lista")
    if len(e["x"]) != len(e["y"]): raise ValueError("x e y precisam ter o mesmo tamanho")
    X = np.array(e["x"], float)[:, None]; y = np.array(e["y"], float); C = np.array(e["candidatos"], float)[:, None]; vivas = []
    if X.ndim!=2 or X.shape[1]!=1 or y.ndim!=1 or C.ndim!=2 or C.shape[1]!=1 or not all(np.isfinite(a).all() for a in (X,y,C)): raise ValueError("pontos finitos exigidos")
    for nome, termos in FAMILIAS.items():
        f = p_formula._fit(termos, ["x"], X, y)
        if not f: continue
        m = p_formula.metrics(p_formula.evaluate(f, ["x"], X), y)
        if m["mae"] is not None: vivas.append((m["mae"], len(termos), nome, f))
    if not vivas: raise ValueError("nenhuma fórmula coube: faltam pontos")
    escala = max(float(np.std(y)), 1e-9); vivas.sort(key=lambda t: (round(t[0] / escala, 6), t[1])); corte = max(vivas[0][0] * 4, escala * 0.25)
    rivais = [v for v in vivas if v[0] <= corte]; certas = vivas[0][0] / escala < 1e-6
    P = np.array([p_formula.evaluate(v[3], ["x"], C) for v in rivais]); ok = np.isfinite(P).all(0)
    d = np.where(ok, P.max(0) - P.min(0), -1.0) if len(rivais) > 1 else np.zeros(len(C))
    return {"melhor": vivas[0][2], "formula": vivas[0][3], "rivais": [v[2] for v in rivais], "encaixe_exato": bool(certas),
            "proximo_teste": float(C[int(np.argmax(d)), 0]) if len(rivais) > 1 and ok.any() else None, "discordancia": round(float(d.max()), 6)}

def executar(entrada, parametros=None):
    if not isinstance(entrada, dict): return {"erro": "entrada precisa ser um objeto"}
    try: return calcular(entrada, parametros or {})
    except Exception as x: return {"erro": f"{type(x).__name__}: {x}"}


def propor_teste(rivais, nomes, dominio, pontos, atol=1e-6, rtol=1e-5):
    """ESFINGE: máxima divergência entre previsões finitas, fora do domínio.
    Não executa medição; só aceita pontos possíveis expressamente fornecidos.
    """
    origem="MOTRIZ/ESFINGE 0.1.0 (divergência de rivais congelados)"
    def out(estado, **kw): return {"estado":estado,"origem":origem,**kw}
    if len(nomes)!=1: return out("nao_aplicavel_multivariada")
    if pontos is None: return out("aguardando_pontos_permitidos")
    raw=np.asarray(pontos,dtype=object)
    import numbers
    if raw.ndim!=1 or any(isinstance(v,(bool,np.bool_)) or not isinstance(v,numbers.Real) for v in raw):
        raise ValueError("Pontos possíveis precisam ser números reais, não texto ou booleano.")
    C=np.asarray(pontos,float)
    if C.ndim!=1 or len(C)>1000 or not len(C) or not np.isfinite(C).all():
        raise ValueError("Forneça 1 a 1000 pontos possíveis, finitos e unidimensionais.")
    lo,hi=dominio[nomes[0]]
    C=np.unique(C[(C<lo)|(C>hi)])
    if not len(C): return out("nenhum_ponto_fora_do_dominio")
    if len(rivais)<2:return out("sem_rivais")
    C=C[:,None]
    with np.errstate(all="ignore"):
        P=np.array([p_formula.evaluate(r["expressao"],nomes,C) for r in rivais])
        ok=np.isfinite(P).all(axis=0)
        # Same max-minus-min function as the actual ESFINGE motor; use
        # tolerance to distinguish numerical wiggle from useful disagreement.
        D=P.max(0)-P.min(0)
        tolerance=atol+rtol*np.max(np.abs(P),axis=0)
        ok &= np.isfinite(D)&np.isfinite(tolerance)&(D>tolerance)
    if not ok.any():return out("divergencia_insuficiente")
    ix=int(np.argmax(np.where(ok,D,-1.0)))
    return out("medicao_recomendada",proximo_teste=float(C[ix,0]),
               discordancia=float(D[ix]),previsoes=[{"familia":r["familia"],
               "expressao":r["expressao"],"previsao":float(P[k,ix])} for k,r in enumerate(rivais)],
               aviso="Ponto teórico fornecido pelo usuário; requer medida independente.")

def desempatar(resultado,pontos,valores):
    """Ordena rivais congelados por medições novas, SEM declarar prova.
    Pontos usados no desempate não servem para homologar a fórmula escolhida.
    """
    nomes=resultado["variaveis"];lo,hi=resultado["dominio_observado"][nomes[0]]
    X=np.asarray(pontos,float);y=np.asarray(valores,float)
    if len(nomes)!=1 or X.ndim!=1 or y.ndim!=1 or X.shape!=y.shape or not len(X) or len(X)>1000 or not np.isfinite(X).all() or not np.isfinite(y).all() or ((X>=lo)&(X<=hi)).any() or len(np.unique(X))!=len(X):
        raise ValueError("Desempate exige pontos novos, externos, distintos e finitos.")
    tol=resultado["tolerancias"]
    ranked=[]
    for r in resultado["selecao_diagnostico"]["rivais"]:
        p=p_formula.evaluate(r["expressao"],nomes,X[:,None])
        m=p_formula.metrics(p,y,tol["abs"],tol["rel"])
        if m["mae"] is not None:ranked.append({**r,"medicao":m})
    ranked.sort(key=lambda r:(-r["medicao"]["acerto"],r["medicao"]["mae"],r["complexidade"]))
    if not ranked:return {"estado":"candidata","motivo":"sem previsão finita"}
    return {"estado":"candidata","preferida":ranked[0],"alternativas":ranked[1:],
            "pontos_desempate":X.tolist(),"aviso":"Desempate é seleção, exija outra prova independente."}

def provar_extrapolacao(resultado,expressao,pontos,valores,*,pontos_desempate=()):
    """Prova local externa sem refit; critérios conservadores e dados separados."""
    nomes=resultado["variaveis"]
    if len(nomes)!=1:raise ValueError("A prova ESFINGE atual é univariada.")
    loos,his=resultado["dominio_observado"][nomes[0]]
    X=np.asarray(pontos,float);y=np.asarray(valores,float)
    if X.ndim!=1 or X.shape!=y.shape or not 3<=len(X)<=1000 or len(np.unique(X))!=len(X) or not np.isfinite(X).all() or not np.isfinite(y).all() or ((X>=loos)&(X<=his)).any() or np.isin(X,pontos_desempate).any():
        raise ValueError("Exija 3 a 1000 medições externas, distintas e separadas do desempate.")
    if expressao not in [a["expressao"] for a in resultado["selecao_diagnostico"]["rivais"]]:
        raise ValueError("Expressão não congelada.")
    tol=resultado["tolerancias"]
    m=p_formula.metrics(p_formula.evaluate(expressao,nomes,X[:,None]),y,tol["abs"],tol["rel"])
    return {"estado":"validada_empiricamente_no_intervalo_testado" if m["acerto"]>=.95 and not m["invalidos"] else "candidata",
            "metricas":m,"intervalo_provado":[float(X.min()),float(X.max())],"aviso":"Validação apenas nestas medições, sem garantia universal."}
