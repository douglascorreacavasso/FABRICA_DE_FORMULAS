"""Teste do manipulador HTTP real sem abrir porta ou banco de dados de usuário."""
import io,json,unittest
from email.message import Message
from types import SimpleNamespace
from unittest.mock import Mock,patch
from pathlib import Path
from fabrica import server

class HandlerHarness:
    def __init__(self,path,payload=None):
        self.path=path; self.server=SimpleNamespace(server_address=("127.0.0.1",8765))
        self.headers=Message();self.headers["Content-Type"]="application/json";self.headers["Origin"]="http://127.0.0.1:8765"
        body=json.dumps(payload or {}).encode()
        self.headers["Content-Length"]=str(len(body));self.rfile=io.BytesIO(body)
        self.reply=Mock()
    def valid_host(self): return True

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.csv="x,y\n"+"\n".join(f"{i/30},{4.9*(i/30)**2}" for i in range(1,31))
        self.payload={"csv":self.csv,"persist":False,"atol":.01,"rtol":.01,"probe_points":[1.4,2,3],"strategy":"advanced"}
    def call(self,payload):
        h=HandlerHarness("/api/discover",payload)
        with patch.object(server,"USO"),patch.object(server,"save") as save:
            server.Handler.do_POST(h);save.assert_not_called()
        return h.reply.call_args.args
    def test_api_forwards_options(self):
        status,r=self.call(self.payload)
        self.assertEqual(status,200);self.assertEqual(r["familia"],"quadrática")
        self.assertEqual(r["estado_extrapolacao"],"candidata")
        self.assertEqual(r["esfinge"]["proximo_teste"],3.)
        self.assertEqual(r["tolerancias"],{"abs":.01,"rel":.01})
        json.dumps(r,allow_nan=False)
    def test_sparse_explicit_error(self):
        status,r=self.call({**self.payload,"strategy":"sparse"})
        self.assertEqual(status,400);self.assertIn("ESFINGE",r["erro"])
    def test_invalid_probe(self):
        for invalid in [[True],["4"],[],[float("nan")]]:
            with self.subTest(invalid=invalid):
                status,_=self.call({**self.payload,"probe_points":invalid});self.assertEqual(status,400)
    def test_original_request(self):
        status,r=self.call({"csv":self.csv,"persist":False})
        self.assertEqual(status,200);self.assertEqual(r["familia"],"quadrática")
        self.assertEqual(r["esfinge"]["estado"],"aguardando_pontos_permitidos")
    def test_ui_controls_served(self):
        h=HandlerHarness("/")
        server.Handler.do_GET(h)
        status,html,_=h.reply.call_args.args
        self.assertEqual(status,200)
        for token in ('id="probePoints"','id="atol"','id="rtol"','proximo_teste','options.probe_points'):
            self.assertIn(token,html.decode())

if __name__=="__main__":unittest.main()
