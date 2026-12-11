"""One repeatable cycle = JS routing/state checks + Python launcher/HTTP policies and arithmetic.
Periodic API and persistence checks add real integration coverage. Not native OS tests."""
import json, random, time, sys, tempfile, subprocess, os, threading
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from fabrica.runtime import runtime_version_ok,host_allowed,origin_allowed,body_length,LocalServer,check_assets
from fabrica.engine import evaluate
from fabrica.storage import save,listing
from fabrica.server import Handler
N=int(sys.argv[1]) if len(sys.argv)>1 else 100000
seed=2422026;r=random.Random(seed); counts={}; start=time.monotonic(); cycle=0

def check(name,result):
    counts[name]=counts.get(name,0)+1
    if not result:raise AssertionError(f'ciclo {cycle}: {name}')

def call(url,path,data=None,headers=None):
    req=Request(url+path,None if data is None else json.dumps(data).encode(),headers or {'Content-Type':'application/json'})
    with urlopen(req,timeout=10) as reply:return json.load(reply)

try:
    with tempfile.TemporaryDirectory() as tmp:
        server=LocalServer(('127.0.0.1',0),Handler); thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start(); port=server.server_address[1];url=f'http://127.0.0.1:{port}'
        try:
            for cycle in range(1,N+1):
                parts=[r.randrange(1,1000000) for _ in range(4)]; v='.'.join(map(str,parts)); invalid=r.choice(['0.0.0.0',v+'x',v+'\n','',None,'-1.2.3.4','9'*10+'.1.2.3']);check('pré-requisito WebView2',runtime_version_ok(v) and not runtime_version_ok(invalid))
                p=r.randrange(1024,65536);check('Host local',host_allowed(f'127.0.0.1:{p}',p) and not host_allowed(f'evil-{cycle}.local:{p}',p))
                check('origem local',origin_allowed(f'http://localhost:{p}',p) and not origin_allowed(f'https://localhost:{p}',p))
                n=r.randrange(1,28000001);check('limites HTTP',body_length(str(n))==n)
                bad=r.choice(['-1','0','28000001',str(n)+'x',None,'1e2',' '+str(n),'9'*10]);
                try:body_length(bad);accepted=True
                except ValueError:accepted=False
                check('rejeição de tamanho',not accepted)
                a,b,x=[r.randint(-1000,1000) for _ in range(3)];out=evaluate(f'({a})*x+({b})',['x'],[[x]])
                check('motor de cálculo',float(out[0])==a*x+b)
                if cycle%1000==0 or cycle==1:
                    check_assets(ROOT);check('arquivos essenciais',True)
                    check('API real',call(url,'/api/evaluate',{'expr':f'({a})*x+({b})','names':['x'],'rows':[[x]]})['resultados']==[float(a*x+b)])
                    try:call(url,'/api/evaluate',{'expr':'x','names':['x'],'rows':[[1]]},{'Content-Type':'application/json','Origin':'https://invalid.example'});blocked=False
                    except HTTPError as e:blocked=e.code==403
                    check('API bloqueio origem',blocked)
                    path=Path(tmp)/'test.sqlite3'; result={'estado':'candidata','expressao':f'{a}*x+{b}','numero':cycle};ident=save(result,path=path);check('persistência SQLite',any(row['id']==ident for row in listing(path=path)))
                if cycle%10000==0:print(f'{cycle}/{N}',flush=True)
        finally:server.shutdown();server.server_close();thread.join(timeout=5)
    js=json.loads(subprocess.check_output(['node',str(ROOT/'ferramentas/ataque_distribuicao.js'),str(N)],text=True))
    report={'cycles':N,'seed_python':seed,'python_checks':counts,'javascript':js,'checks':sum(counts.values())+js['checks'],'failures':0,'seconds':round(time.monotonic()-start,3),'limitations':'Verificadores programáticos: políticas do inicializador, API, armazenamento, motor, roteamento de downloads e estado de tela. Não são ciclos de instalação nativa Windows/macOS/Linux nem agentes LLM.'}
except Exception as exc:
    report={'cycles_completed_before_failure':max(0,cycle-1),'python_checks':counts,'failures':1,'error':repr(exc)};print(report,flush=True);(ROOT/'relatorios/ATAQUE_DISTRIBUICAO_FALHA.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));raise
(ROOT/'relatorios/ATAQUE_DISTRIBUICAO_100K.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)
