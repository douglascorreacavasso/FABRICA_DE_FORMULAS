import numpy as np

def detrend(x):
    x = np.asarray(x, dtype=float)
    if len(x) < 2: return x-x.mean() if len(x) else x
    t = np.arange(len(x), dtype=float); t -= t.mean()
    return x-x.mean()-t*(t @ x)/(t @ t)

def valid_corr(a,b):
    a,b = np.asarray(a,dtype=float),np.asarray(b,dtype=float)
    if a.shape != b.shape or a.size < 2 or not np.isfinite(a).all() or not np.isfinite(b).all(): return 0.0
    a=a-a.mean(); b=b-b.mean(); den=np.linalg.norm(a)*np.linalg.norm(b)
    return float(np.clip(a @ b / den,-1,1)) if den else 0.0

def period_candidates(x,max_period=32):
    raise NotImplementedError('Comparador MCR original ausente; não simular resultados históricos.')
