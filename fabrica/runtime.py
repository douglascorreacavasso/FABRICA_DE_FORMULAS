"""Shared launcher and HTTP policies; no Windows dependencies for testing."""
import re
from pathlib import Path
from http.server import ThreadingHTTPServer
from threading import BoundedSemaphore

ASSETS=('index.html','guide.css','guide.js','navigation.js','icone.png','icone.ico')
APP_ID='DouglasCorreaCavasso.FabricaDeFormulas'
MUTEX=APP_ID+'.Running'
WEBVIEW_KEY=r'Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}'

def runtime_version_ok(version):
    return isinstance(version,str) and re.fullmatch(r'[0-9]{1,9}(\.[0-9]{1,9}){3}',version) is not None and any(int(x)>0 for x in version.split('.'))

def webview_available():
    import winreg
    for hive in (winreg.HKEY_CURRENT_USER,winreg.HKEY_LOCAL_MACHINE):
        for view in (winreg.KEY_WOW64_32KEY,winreg.KEY_WOW64_64KEY):
            try:
                with winreg.OpenKey(hive,WEBVIEW_KEY,0,winreg.KEY_READ|view) as k:
                    if runtime_version_ok(winreg.QueryValueEx(k,'pv')[0]): return True
            except OSError: pass
    return False

def check_assets(root):
    for name in ASSETS:
        p=Path(root)/'fabrica'/name
        if not p.is_file() or p.stat().st_size==0: raise FileNotFoundError(f'Arquivo obrigatório ausente: {name}')

def host_allowed(host,port):
    return host in (f'127.0.0.1:{port}',f'localhost:{port}')

def origin_allowed(origin,port):
    return origin is None or origin in (f'http://127.0.0.1:{port}',f'http://localhost:{port}')

def body_length(value):
    if not isinstance(value,str) or not re.fullmatch(r'[0-9]{1,8}',value): raise ValueError('Content-Length inválido')
    n=int(value)
    if not 0<n<=28_000_000: raise ValueError('Tamanho inválido')
    return n

class LocalServer(ThreadingHTTPServer):
    """Limit concurrent connections; finite read timeout; never bind externally."""
    daemon_threads=True
    def __init__(self, address, handler):
        if address[0]!='127.0.0.1': raise ValueError('Servidor apenas local')
        self.slots=BoundedSemaphore(8)
        super().__init__(address,handler)
    def get_request(self):
        sock,addr=super().get_request(); sock.settimeout(15); return sock,addr
    def process_request(self,request,client_address):
        if not self.slots.acquire(blocking=False):
            try: request.sendall(b'HTTP/1.0 503 Service Unavailable\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')
            except OSError: pass
            self.shutdown_request(request); return
        try: super().process_request(request,client_address)
        except BaseException: self.slots.release(); raise
    def process_request_thread(self,request,client_address):
        try: super().process_request_thread(request,client_address)
        finally: self.slots.release()
