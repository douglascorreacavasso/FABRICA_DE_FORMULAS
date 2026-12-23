import argparse,base64,json,webbrowser,threading,logging
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from .engine import discover,evaluate
from .composition import compose,dimensions
from .inputs import csv_data,features
from .storage import save,listing,ROOT,concepts
from .runtime import LocalServer,host_allowed,origin_allowed,body_length
from .research23 import discover_sparse,equivalence,challenge,dynamics
from .storage import DB
from .uso_do_grafo import UsoDoGrafo

# Aprendizado de uso ao lado do banco de fórmulas; o banco de fórmulas não muda.
USO=UsoDoGrafo(Path(DB).with_name('grafo-aprendizado.sqlite'),'Fábrica de Fórmulas')
METODOS=('discover','compose','dimensions','equivalence','challenge','dynamics','features')

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # PyInstaller windowed executables have no stderr.
        logging.getLogger(__name__).info(format, *args)
    def reply(self,status,payload,content='application/json; charset=utf-8'):
        raw=payload if isinstance(payload,bytes) else json.dumps(payload,ensure_ascii=False,allow_nan=False).encode()
        self.send_response(status); self.send_header('Content-Type',content); self.send_header('Content-Length',str(len(raw))); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'"); self.end_headers();self.wfile.write(raw)
    def valid_host(self):
        port=self.server.server_address[1]
        return host_allowed(self.headers.get('Host'),port)
    def do_GET(self):
        if not self.valid_host():return self.reply(403,{'erro':'Host não permitido'})
        if self.path=='/':self.reply(200,(Path(__file__).parent/'index.html').read_bytes(),'text/html; charset=utf-8')
        elif self.path in ('/guide.css','/guide.js','/navigation.js'):
            self.reply(200,(Path(__file__).parent/self.path[1:]).read_bytes(),'text/css; charset=utf-8' if self.path.endswith('.css') else 'application/javascript; charset=utf-8')
        elif self.path in ('/icone.png','/favicon.ico'):
            name='icone.png' if self.path=='/icone.png' else 'icone.ico'; self.reply(200,(Path(__file__).parent/name).read_bytes(),'image/png' if name.endswith('png') else 'image/x-icon')
        elif self.path=='/api/library':self.reply(200,listing())
        elif self.path=='/api/concepts':self.reply(200,concepts())
        elif self.path=='/api/learning':self.reply(200,{'sugestoes':USO.sugerir('dados'),'eventos':USO.exportar_mnemos()})
        elif self.path=='/api/audit':
            p=ROOT/'relatorios'/'RELATORIO_CICLOS.json'; p=p if p.exists() else ROOT/'RELATORIO_CICLOS.json';self.reply(200,json.loads(p.read_text(encoding='utf-8')) if p.exists() else {})
        else:self.reply(404,{'erro':'Rota inexistente'})
    def do_POST(self):
        if not self.valid_host():return self.reply(403,{'erro':'Host não permitido'})
        try:
            port=self.server.server_address[1]; allowed={f'http://127.0.0.1:{port}',f'http://localhost:{port}'}
            if not origin_allowed(self.headers.get('Origin'),port): return self.reply(403,{'erro':'Origem não permitida'})
            if self.headers.get_content_type()!='application/json':return self.reply(415,{'erro':'JSON exigido'})
            try: length=body_length(self.headers.get('Content-Length'))
            except ValueError: return self.reply(413,{'erro':'Tamanho inválido'})
            raw=self.rfile.read(length)
            if len(raw)!=length: return self.reply(400,{'erro':'Envio incompleto'})
            d=json.loads(raw)
            if not isinstance(d,dict): return self.reply(400,{'erro':'Objeto JSON exigido'})
            if self.path=='/api/discover':
                X,y,n=csv_data(d['csv'],d.get('target') or None)
                if d.get('strategy')=='sparse':
                    if any(k in d for k in ('probe_points','atol','rtol')): raise ValueError('ESFINGE e tolerâncias opcionais exigem busca clássica ou com composição.')
                    h=discover_sparse(X,y,n,seed=int(d.get('seed',42)),units=d.get('units'),target_units=d.get('target_units'))
                else:h=discover(X,y,n,seed=int(d.get('seed',42)),advanced=d.get('advanced',True) is True,atol=d.get('atol',1e-6),rtol=d.get('rtol',1e-5),probe_points=d.get('probe_points'))
                if d.get('persist', True) is not False: h['id']=save(h)
                USO.passo('descobrir:'+('esparsa' if d.get('strategy')=='sparse' else 'busca'),h.get('estado')=='validada_empiricamente',origem='dados',destino=str(h.get('estado') or 'sem_estado'))
                self.reply(200,h)
            elif self.path=='/api/evaluate':
                import numpy as np
                p=evaluate(d['expr'],d['names'],d['rows']);self.reply(200,{'resultados':[float(v) if np.isfinite(v) else None for v in p]})
            elif self.path=='/api/compose':self.reply(200,{'expressao':compose(d['expr'],d['names'],d['replacements'])})
            elif self.path=='/api/dimensions':self.reply(200,{'dimensoes':dimensions(d['expr'],d['names'],d['units']),'aviso':'Constantes literais são adimensionais; verifica consistência dimensional, não prova física.'})
            elif self.path=='/api/equivalence':self.reply(200,equivalence(d['a'],d['b'],d['names']))
            elif self.path=='/api/challenge':self.reply(200,challenge(d['expr'],d['names'],d['rows'],d['expected']))
            elif self.path=='/api/dynamics':self.reply(200,dynamics(d['t'],d['X'],d['dX'],d['names']))
            elif self.path=='/api/features':self.reply(200,features(d['name'],base64.b64decode(d['data'],validate=True)))
            else:self.reply(404,{'erro':'Rota inexistente'})
        except (BrokenPipeError,ConnectionResetError,TimeoutError): return
        except Exception as e:
            if self.path[5:] in METODOS:USO.passo(self.path[5:],False,origem='dados',destino='recusado')
            self.reply(400,{'erro':str(e)[:500] or type(e).__name__})

def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);p.add_argument('--no-browser',action='store_true');a=p.parse_args(); s=LocalServer(('127.0.0.1',a.port),Handler);url=f'http://127.0.0.1:{s.server_address[1]}';print(url,flush=True)
    if not a.no_browser:threading.Timer(.5,lambda:webbrowser.open(url)).start()
    try:s.serve_forever()
    except KeyboardInterrupt:pass
    finally:s.server_close()
if __name__=='__main__':main()

