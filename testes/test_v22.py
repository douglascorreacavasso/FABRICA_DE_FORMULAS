import unittest,numpy as np
from fabrica.engine import discover,evaluate,compile_expr,metrics
from fabrica.composition import compose,dimensions
class TestV22(unittest.TestCase):
    def test_composition(self):
        e=compose('x**2+z',['x','z'],{'x':'x+1','z':'z*2'});np.testing.assert_allclose(evaluate(e,['x','z'],[[2,3]]),[15])
    def test_compose_simultaneous(self):
        self.assertEqual(evaluate(compose('x-z',['x','z'],{'x':'z','z':'x'}),['x','z'],[[2,7]])[0],5)
    def test_compose_security(self):
        with self.assertRaises(ValueError):compose('x',['x'],{'x':'__import__("os")'})
    def test_dimensions(self):
        u={'x':[0,1,0,0,0,0,0],'t':[0,0,1,0,0,0,0]};r=dimensions('x/t**2',['x','t'],u);self.assertEqual((r['L'],r['T']),('1','-2'))
        with self.assertRaises(ValueError):dimensions('x+t',['x','t'],u)
        with self.assertRaises(ValueError):dimensions('sin(x)',['x','t'],u)
    def test_root_dimension(self):
        self.assertEqual(dimensions('sqrt(x)',['x'],{'x':[0,1,0,0,0,0,0]})['L'],'1/2')
    def test_keyword(self):
        for n in ('for','None','True'):
            with self.assertRaises(ValueError):compile_expr('1',[n])
    def test_metric_validation(self):
        with self.assertRaises(ValueError):metrics([1],[1],atol=-1)
    def test_distinct_conflicts(self):
        x=np.arange(20,dtype=float);X=np.repeat(x,20)[:,None];y=np.repeat(2*x,20);y[::20]+=10
        h=discover(X,y,['x'],quick=True);self.assertEqual(h['estado'],'candidata');self.assertLess(h['teste']['acerto'],.95)
    def test_research_families(self):
        X=np.random.default_rng(2).uniform(.3,4,(100,2));x,z=X.T
        for A,y,n in [(X,3*np.sin(x+z)+1,['x','z']),(X,2*np.sin(x)*np.cos(z)-3,['x','z']),(X,2*x/z+1,['x','z']),(X,3*np.sqrt(x*x+z*z)+2,['x','z']),(X[:,:1],3*np.sin(1.73*x+.2)+2,['x']),(X[:,:1],2*np.exp(.37*x)-1,['x']),(X[:,:1],x**4+2,['x'])]:
            h=discover(A,y,n);self.assertEqual(h['estado'],'validada_empiricamente',h);np.testing.assert_allclose(evaluate(h['expressao'],n,A),y,atol=1e-6,rtol=1e-5)
    def test_names_immutable(self):
        names=['x'];f=compile_expr('x',names);names[0]='y';self.assertEqual(f([[2]])[0],2)
if __name__=='__main__':unittest.main()
