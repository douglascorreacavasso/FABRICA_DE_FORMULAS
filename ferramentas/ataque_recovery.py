"""100k seeded fault-injection cycles against the actual route selection function."""
import sys,random,json,time,tempfile,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from instalador.recovery import choose, RecoveryError
from instalador.transaction import swap
r=random.Random(2432026);n=int(sys.argv[1]) if len(sys.argv)>1 else 100000
kinds=['timeout','download','python','wheel','import','test','build','ui','disk','rollback']
counts=collections.Counter();start=time.monotonic();checks=0
for i in range(n):
    routes=list(range(r.randrange(1,9)));valid=[r.randrange(4)==0 for _ in routes];trace=[];expected=next((j for j,b in enumerate(valid) if b),None)
    def attempt(j):
        if valid[j]:return j
        kind=r.choice(kinds);counts[kind]+=1;raise RecoveryError(kind)
    try: result=choose(routes,attempt,lambda j,s:trace.append((j,s)))
    except RecoveryError:result=None
    assert result==expected;checks+=1
    attempted=[j for j,s in trace if s=='start'];assert attempted==routes[:expected+1] if expected is not None else attempted==routes;checks+=1
    assert sum(s=='passed' for _,s in trace)==int(expected is not None);checks+=1
    assert len(trace)==2*len(attempted);checks+=1
    counts['successful_routes' if result is not None else 'all_failed']+=1
# real filesystem rollback, accented and spaced paths; tests old/new state and personal data
for i in range(500):
    with tempfile.TemporaryDirectory() as t:
        p=Path(t);src=p/'nova versão';dst=p/'app antigo';d=p/'dados';src.mkdir();dst.mkdir();d.mkdir();(src/'version').write_text('new');(dst/'version').write_text('old');(d/'memoria').write_text('protected')
        phase=i%3
        def verify(f):
            if (phase==0 and f!=dst) or (phase==1 and f==dst):raise RecoveryError('falha injetada')
        try:swap(src,dst,verify)
        except RecoveryError:assert phase!=2
        assert (dst/'version').read_text(encoding='utf-8')==('new' if phase==2 else 'old');checks+=1
        assert (d/'memoria').read_text(encoding='utf-8')=='protected';checks+=1
        assert sorted(x.name for x in p.iterdir())==sorted([src.name,dst.name,d.name]);checks+=1
report={'cycles':n,'checks':checks,'failures':0,'seed':2432026,'fault_counts':dict(counts),'filesystem_transactions':500,'seconds':round(time.monotonic()-start,3),'method':'Simulação de falhas do seletor real + transações de arquivos reais. Não instalações nativas nem agentes LLM.'}
(ROOT/'relatorios/RECOVERY_100K_V243.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
