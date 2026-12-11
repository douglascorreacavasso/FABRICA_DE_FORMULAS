import unittest,io,tempfile,wave,json
from pathlib import Path
import numpy as np
from PIL import Image
from fabrica.engine import discover,evaluate,metrics
from fabrica.inputs import features,csv_data
from fabrica.storage import save,listing
class TestV2(unittest.TestCase):
    def test_familias(self):
        x=np.linspace(.3,4,40); X=x[:,None]
        for y in (x*x+3*x-2, np.sin(2*x)+1, 7/(x+2), 3*np.log(x), 2*np.exp(x), np.sqrt(x)+1):
            h=discover(X,y,['x']);self.assertEqual(h['estado'],'validada_empiricamente',h);np.testing.assert_allclose(evaluate(h['expressao'],['x'],X),y,atol=1e-6,rtol=1e-5)
    def test_cross(self):
        rng=np.random.default_rng(91);X=rng.normal(size=(80,2)); y=3*X[:,0]*X[:,1]+X[:,1]**2; h=discover(X,y,['x','z']); self.assertEqual(h['estado'],'validada_empiricamente');np.testing.assert_allclose(evaluate(h['expressao'],['x','z'],X),y,atol=1e-6)
    def test_random_noise(self):
        rng=np.random.default_rng(4); x=rng.normal(size=(50,1)); y=rng.normal(size=50);self.assertEqual(discover(x,y,['x'])['estado'],'candidata')
    def test_image(self):
        f=io.BytesIO();Image.new('RGB',(7,9),(10,20,30)).save(f,format='PNG');d=features('a.png',f.getvalue())['caracteristicas'];self.assertEqual((d['pixels'],d['media_g']),(63,20))
    def test_audio(self):
        f=io.BytesIO();w=wave.open(f,'wb');w.setparams((1,2,8000,0,'NONE','not compressed'));w.writeframes(np.zeros(8000,dtype='<i2').tobytes());w.close();self.assertEqual(features('a.wav',f.getvalue())['caracteristicas']['duracao'],1)
    def test_graph(self):
        d=features('a.json',json.dumps({'nodes':['a','b'],'edges':[{'source':'a','target':'b'}]}).encode())['caracteristicas'];self.assertEqual(d['grau_saida_medio'],.5)
        with self.assertRaises(ValueError):features('a.json',b'{"nodes":["a"],"edges":[{"source":"a","target":"b"}]}')
    def test_video(self):
        import cv2
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.avi';v=cv2.VideoWriter(str(p),cv2.VideoWriter_fourcc(*'MJPG'),10,(32,32));self.assertTrue(v.isOpened());
            for i in range(10):v.write(np.full((32,32,3),i*20,np.uint8))
            v.release();r=features('a.avi',p.read_bytes())['caracteristicas'];self.assertGreater(r['quadros_amostrados'],0)
    def test_csv(self):
        with self.assertRaises(ValueError):csv_data('a,a\n1,2')
        with self.assertRaises(ValueError):csv_data('a,b\n1,2,3')
    def test_db(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'db';r={'expressao':'x'};self.assertEqual(save(r,p),save(r,p));self.assertEqual(len(listing(p)),1)
if __name__=='__main__':unittest.main()
