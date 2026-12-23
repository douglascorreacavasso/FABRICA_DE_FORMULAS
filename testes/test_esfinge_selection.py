"""Regressão do seletor de fórmulas, sem dados privados ou rede."""
import math
import unittest
import numpy as np
from fabrica.engine import discover,evaluate,split
from fabrica.esfinge import calcular,propor_teste,desempatar,provar_extrapolacao

class SelectionTests(unittest.TestCase):
    def make(self,x,y,**kwargs):
        return discover(np.array(x)[:,None],np.array(y),["x"],**kwargs)

    def test_linear(self):
        x=np.linspace(-2,5,30); r=self.make(x,3*x+1)
        self.assertEqual(r["familia"],"linear")
        self.assertEqual(r["teste"]["acerto"],1.0)

    def test_quadratic(self):
        x=np.linspace(.1,.97,30);r=self.make(x,4.9*x*x,atol=.01,rtol=.01,probe_points=[1.5,2,3])
        self.assertEqual(r["familia"],"quadrática")
        self.assertLess(r["teste"]["mae"],1e-10)
        self.assertEqual(r["estado_extrapolacao"],"candidata")
        self.assertAlmostEqual(evaluate(r["expressao"],["x"],[[3]])[0],44.1,places=7)

    def test_euler_synthetic(self):
        # Discrete simulation T+dt. This is not the continuous 4.9*t^2 law.
        x=np.array([round((.1+k*.03)*60)/60 for k in range(30)])
        g=9.80665;dt=1/60;h=dt/4;t=x+dt
        y=np.round(.5*g*t*(t+h),5)
        r=self.make(x,y,atol=.01*np.ptp(y),rtol=.01,probe_points=[1.45,1.9,2.9])
        self.assertEqual(r["familia"],"quadrática")
        self.assertLess(r["teste"]["mae"],1e-5)
        self.assertEqual(r["esfinge"]["estado"],"medicao_recomendada")
        self.assertEqual(r["esfinge"]["proximo_teste"],2.9)

    def test_cubic(self):
        x=np.arange(1,31,dtype=float)
        r=self.make(x,np.round(.023*x**3+.03,5),atol=.01,rtol=.01)
        self.assertEqual(r["familia"],"cúbica")
        self.assertLess(r["teste"]["mae"],1e-7)

    def test_sine(self):
        x=np.linspace(-5,5,60); r=self.make(x,np.sin(x))
        self.assertEqual(r["familia"],"seno")
        self.assertLess(r["teste"]["mae"],1e-10)

    def test_cosine(self):
        x=np.linspace(-3,5,50); r=self.make(x,2+3*np.cos(x))
        self.assertEqual(r["familia"],"cosseno")
        self.assertLess(r["teste"]["mae"],1e-10)

    def test_multi(self):
        x=np.array([(a,b) for a in range(6) for b in range(6)])
        r=discover(x,3*x[:,0]-2*x[:,1]+1,["x","y"])
        self.assertEqual(r["esfinge"]["estado"],"nao_aplicavel_multivariada")
        self.assertEqual(r["teste"]["acerto"],1.0)

    def test_no_holdout_leak(self):
        x=np.linspace(.1,1,30);y=4.9*x*x
        (_,_,h),_=split(x[:,None],y,42)
        altered=y.copy(); altered[np.isin(x,h[0][:,0])]+=100
        a=self.make(x,y,atol=.01,rtol=.01)
        b=self.make(x,altered,atol=.01,rtol=.01)
        self.assertEqual(a["expressao"],b["expressao"])
        self.assertEqual(a["selecao_diagnostico"],b["selecao_diagnostico"])
        self.assertEqual(b["estado"],"candidata")

    def test_duplicate_inputs_no_leak(self):
        x=np.repeat(np.arange(20.),3); y=2*x+3
        groups,n=split(x[:,None],y,seed=42)
        sets=[set(t[0][:,0]) for t in groups]
        self.assertEqual(n,20)
        self.assertFalse(any(sets[i]&sets[j] for i,j in ((0,1),(0,2),(1,2))))
        self.assertEqual(self.make(x,y)["teste"]["acerto"],1.0)

    def test_probe_actual_esfinge_contract(self):
        a=calcular({"x":list(range(8)),"y":[1,3,9,19,33,51,73,99],"candidatos":[1.5,3.5,12]}, {})
        self.assertEqual(a["melhor"],"parabola")
        self.assertTrue(a["encaixe_exato"])
        b=calcular({"x":[0,.2,.4,.6,.8,1],"y":[0,.19867,.38942,.56464,.71736,.84147],"candidatos":[.5,.9,3.]},{})
        self.assertEqual(b["melhor"],"seno")
        self.assertEqual(b["proximo_teste"],3.)

    def test_probe_frozen_rivals(self):
        rivals=[{"familia":"q","expressao":"x*x"},{"familia":"c","expressao":"cos(x)"}]
        r=propor_teste(rivals,["x"],{"x":[0.,1.]},[.5,2.,3.,4.])
        self.assertEqual(r["proximo_teste"],4.)
        self.assertEqual(r["estado"],"medicao_recomendada")
        self.assertEqual(propor_teste(rivals,["x"],{"x":[0.,1.]},[.5])["estado"],"nenhum_ponto_fora_do_dominio")
        self.assertEqual(propor_teste(rivals,["x"],{"x":[0.,1.]},None)["estado"],"aguardando_pontos_permitidos")

    def test_probe_no_divergence(self):
        r=[{"familia":"a","expressao":"x*x"},{"familia":"b","expressao":"x**2"}]
        self.assertEqual(propor_teste(r,["x"],{"x":[0,1]},[2,3])["estado"],"divergencia_insuficiente")

    def test_probe_invalid(self):
        rivals=[{"familia":"q","expressao":"x*x"},{"familia":"c","expressao":"cos(x)"}]
        for p in ([float("nan")],[],[[2]],list(range(1001))):
            with self.subTest(p=type(p)):
                with self.assertRaises(ValueError):propor_teste(rivals,["x"],{"x":[0,1]},p)

    def test_fresh_probe_independent(self):
        x=np.linspace(.1,.97,30);r=self.make(x,4.9*x*x,atol=.01,rtol=.01,probe_points=[1.5,2,3])
        d=desempatar(r,[3],[4.9*9])
        self.assertEqual(d["estado"],"candidata")
        e=d["preferida"]["expressao"]
        p=provar_extrapolacao(r,e,[1.2,1.8,2.4],[4.9*v*v for v in (1.2,1.8,2.4)],pontos_desempate=d["pontos_desempate"])
        self.assertEqual(p["estado"],"validada_empiricamente_no_intervalo_testado")
        with self.assertRaises(ValueError):provar_extrapolacao(r,e,[1.2,1.8,3.],[4.9*v*v for v in (1.2,1.8,3.)],pontos_desempate=d["pontos_desempate"])
        with self.assertRaises(ValueError):desempatar(r,[.5],[1.])

    def test_bad_external_proof(self):
        x=np.linspace(.1,1,30);r=self.make(x,4.9*x*x)
        p=provar_extrapolacao(r,r["expressao"],[2,3,4],[0,0,0])
        self.assertEqual(p["estado"],"candidata")

    def test_input_invalid(self):
        with self.assertRaises(ValueError):self.make([1,2],[2,3])
        with self.assertRaises(ValueError):self.make(range(20),[float("nan")]*20)

if __name__=="__main__":unittest.main()
