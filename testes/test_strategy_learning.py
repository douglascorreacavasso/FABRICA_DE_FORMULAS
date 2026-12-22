import tempfile
from pathlib import Path
import unittest
import numpy as np
from fabrica import strategy_learning as S
class TestStrategyLearning(unittest.TestCase):
    def test_feedback_roundtrip_and_external_guard(self):
        x=np.arange(30.)[:,None]; h=x+0.25
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'formula.sqlite3';y=x[:,0]*3+4
            spec={'expressao':'3*x+4'}
            self.assertEqual(S.order(p,'linear-fit')[0],'native')
            self.assertTrue(S.feedback(p,'sample-1','linear-fit','linear',spec,['x'],x,h,h[:,0]*3+4)[0])
            self.assertFalse(S.feedback(p,'sample-1','linear-fit','linear',spec,['x'],x,h,h[:,0]*3+4)[0])
            self.assertEqual(S.scores(p,'linear-fit'),{'linear':(1,1)})
            with self.assertRaises(ValueError):S.feedback(p,'leak','linear-fit','linear',spec,['x'],x,x,y)
    def test_valid_route_budget_and_semantics(self):
        x=np.arange(32.)[:,None];y=x[:,0]+3
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'missing.sqlite'
            h=S.run(x,y,['x'],path=p,budget=1)
            self.assertEqual(h['aprendizado_estrategia']['tentadas'],['native'])
            self.assertEqual(h['estado'],'validada_empiricamente')
            self.assertFalse(p.exists())
            with self.assertRaises(ValueError):S.run(x,y,['x'],path=p,budget=3)

    def test_real_http_discovery_explicit_opt_in(self):
        import json, os, subprocess, sys
        from urllib.request import Request,build_opener,ProxyHandler
        with tempfile.TemporaryDirectory() as d:
            env=dict(os.environ,FABRICA_DATA_DIR=d)
            with subprocess.Popen([sys.executable,'-m','fabrica.server','--port','0','--no-browser'],
                                  env=env,stdout=subprocess.PIPE,text=True) as server:
                try:
                    url=server.stdout.readline().strip()
                    self.assertTrue(url.startswith('http://127.0.0.1:'))
                    csv='x,y\n'+'\n'.join(f'{i},{i*2+1}' for i in range(32))
                    def req(**fields):
                        body=json.dumps(dict(csv=csv,target='y',persist=False,**fields)).encode()
                        request=Request(url.rstrip('/')+'/api/discover',data=body,headers={'Content-Type':'application/json'})
                        with build_opener(ProxyHandler({})).open(request,timeout=10) as response:return json.load(response)
                    self.assertNotIn('aprendizado_estrategia',req())
                    active=req(strategy='route-learned',budget=2)
                    self.assertEqual(active['aprendizado_estrategia']['tentadas'],['native'])
                    self.assertEqual(active['teste']['acerto'],1.)
                finally:server.terminate()
