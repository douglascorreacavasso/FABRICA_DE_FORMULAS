import unittest,tempfile
from pathlib import Path
import numpy as np
from fabrica.research23 import equivalence,pareto,discover_sparse,challenge,dynamics
from fabrica.engine import metrics
from fabrica.storage import save,concepts
class TestV23(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(equivalence('(x+1)**2','x*x+2*x+1',['x'])['estado'],'equivalentes_no_anel_polinomial')
        self.assertEqual(equivalence('x/x','1',['x'])['estado'],'indeterminado')
        self.assertEqual(equivalence('0.10000000000000001*x','0.1*x',['x'])['estado'],'polinomios_distintos')
        self.assertEqual(equivalence('1e-99999999','0',['x'])['estado'],'indeterminado')
    def test_overflow(self):self.assertEqual(metrics([1e308],[-1e308],1e308,.1)['acerto'],0)
    def test_pareto(self):self.assertEqual(pareto([(1,3),(2,2),(3,1),(3,4),(1,3)]),[0,1,2,4])
    def test_sparse(self):
        X=np.random.default_rng(2).uniform(-1,1,(200,2));x,z=X.T
        for y in [2*x*x*z+3*z**3-1,2*np.sin(x*z)+3*z,3*np.cos(x*x)+1]:
            r=discover_sparse(X,y,['x','z']);self.assertEqual(r['estado'],'validada_empiricamente');self.assertEqual(challenge(r['expressao'],['x','z'],X,y)['total_contraexemplos'],0)
    def test_units(self):
        X=np.random.default_rng(2).uniform(.2,2,(80,2));r=discover_sparse(X,3*X[:,0]/X[:,1],['x','t'],units={'x':[0,1,0,0,0,0,0],'t':[0,0,1,0,0,0,0]},target_units=[0,1,-1,0,0,0,0]);self.assertEqual(r['estado'],'validada_empiricamente')
    def test_dynamic(self):
        t=np.linspace(0,2,100);x=np.exp(-.4*t);self.assertEqual(dynamics(t,x[:,None],(-.4*x)[:,None],['x'])['equacoes']['x']['estado'],'validada_empiricamente')
        with self.assertRaises(ValueError):dynamics(t[::-1],x[:,None],(-.4*x)[:,None],['x'])
    def test_concepts(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'db';v={'expressao':'x*x+1','variaveis':['x'],'estado':'validada_empiricamente'};self.assertEqual(save(v,db),save(v,db));self.assertEqual(len(concepts(db)),2);self.assertTrue(all(x['referencias']==1 for x in concepts(db)))
    def test_challenge(self):self.assertEqual(challenge('x*x',['x'],[[2],[3]],[4,10])['total_contraexemplos'],1)
if __name__=='__main__':unittest.main()
