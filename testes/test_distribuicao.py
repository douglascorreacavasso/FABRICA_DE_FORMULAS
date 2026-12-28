import json, os, subprocess, sys, tempfile, threading, unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from PIL import Image
from fabrica.server import Handler
ROOT=Path(__file__).resolve().parents[1]

class Distribuicao(unittest.TestCase):
    def test_icone(self):
        with Image.open(ROOT/'assets/icone.ico') as im:
            self.assertIn((16,16), im.ico.sizes()); self.assertIn((256,256), im.ico.sizes())
        self.assertEqual((ROOT/'assets/icone.ico').read_bytes(),(ROOT/'fabrica/icone.ico').read_bytes())
    def test_relatorio(self):
        self.assertTrue(json.loads((ROOT/'relatorios/RELATORIO_CICLOS.json').read_text(encoding='utf-8')))
    def test_dados_configuraveis(self):
        with tempfile.TemporaryDirectory() as tmp:
            env={**os.environ,'FABRICA_DATA_DIR':tmp}
            subprocess.run([sys.executable,'-c','from fabrica.storage import listing; assert listing()==[]'],cwd=ROOT,env=env,check=True)
            self.assertTrue((Path(tmp)/'formulas.sqlite3').is_file())
    def test_http_distribuicao(self):
        s=ThreadingHTTPServer(('127.0.0.1',0),Handler); t=threading.Thread(target=s.serve_forever,daemon=True);t.start(); url=f'http://127.0.0.1:{s.server_address[1]}'
        try:
            with urlopen(url+'/',timeout=10) as r:self.assertIn('V'+(ROOT/'VERSION').read_text(encoding='utf-8').strip(),r.read().decode())
            with urlopen(url+'/favicon.ico',timeout=10) as r:self.assertEqual(r.read(4),b'\x00\x00\x01\x00')
            with urlopen(url+'/icone.png',timeout=10) as r:self.assertEqual(r.read(8),b'\x89PNG\r\n\x1a\n')
            with urlopen(url+'/api/audit',timeout=10) as r:self.assertTrue(json.load(r))
            with urlopen(url+'/guide.js',timeout=10) as r:self.assertIn('const SCENARIOS',r.read().decode())
            with urlopen(url+'/guide.css',timeout=10) as r:self.assertIn('scenario-grid',r.read().decode())
            data=json.dumps({'expr':'2*x+1','names':['x'],'rows':[[3],[5]]}).encode()
            with urlopen(Request(url+'/api/evaluate',data,{'Content-Type':'application/json'}),timeout=10) as r:self.assertEqual(json.load(r)['resultados'],[7.,11.])
            with self.assertRaises(HTTPError) as e:urlopen(Request(url+'/api/evaluate',data,{'Content-Type':'application/json','Origin':'https://example.org'}),timeout=10)
            self.assertEqual(e.exception.code,403)
        finally:s.shutdown();s.server_close();t.join()
    def test_guia_sem_gravacao(self):
        with tempfile.TemporaryDirectory() as tmp:
            env={**os.environ,'FABRICA_DATA_DIR':tmp}
            code="""import json,threading
from http.server import ThreadingHTTPServer
from urllib.request import urlopen,Request
from fabrica.server import Handler
s=ThreadingHTTPServer(('127.0.0.1',0),Handler);t=threading.Thread(target=s.serve_forever,daemon=True);t.start();u='http://127.0.0.1:'+str(s.server_address[1])
try:
 d={'csv':'x,y\\n'+'\\n'.join(f'{i},{2*i+1}' for i in range(30)),'target':'y','strategy':'advanced','persist':False}
 def call(d):
  return json.load(urlopen(Request(u+'/api/discover',json.dumps(d).encode(),{'Content-Type':'application/json'}),timeout=20))
 assert call(d)['estado']=='validada_empiricamente'
 assert json.load(urlopen(u+'/api/library'))==[]
 d.pop('persist');assert call(d)['id'];assert len(json.load(urlopen(u+'/api/library')))==1
finally:s.shutdown();s.server_close();t.join()
"""
            subprocess.run([sys.executable,'-c',code],cwd=ROOT,env=env,check=True)
    def test_paginas(self):
        for file in ('index.html','instalacao.html'):
            html=(ROOT/file).read_text(encoding='utf-8');self.assertIn('Douglas Corrêa Cavasso',html);self.assertIn('data-release',html);self.assertIn('douglas.cavasso@gmail.com',html)
        self.assertTrue((ROOT/'.github/workflows/windows.yml').exists())
