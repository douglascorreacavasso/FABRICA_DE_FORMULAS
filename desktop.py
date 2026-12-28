"""Entrada desktop Windows e verificação headless do pacote instalado."""
import argparse, json, logging, os, sys, threading, tempfile, time
from pathlib import Path
from urllib.request import urlopen, Request
from http.server import ThreadingHTTPServer

from fabrica.runtime import APP_ID,MUTEX,LocalServer,check_assets,webview_available

def set_windows_identity():
    if sys.platform == 'win32':
        import ctypes
        fn = ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID
        fn.argtypes = [ctypes.c_wchar_p]
        fn.restype = ctypes.c_long
        hr = fn(APP_ID)
        if hr < 0: raise OSError(f'AppUserModelID: {hr}')

def set_window_icon(window):
    if sys.platform != 'win32': return
    from System.Drawing import Icon
    icon = Path(__file__).resolve().parent / 'fabrica' / 'icone.ico'
    window.native.Icon = Icon(str(icon))
    window.native.ShowIcon = True
    window.native.ShowInTaskbar = True


def main():
    if len(sys.argv)==3 and sys.argv[1]=="--cain-self-test":
        from creative_qa import run as cain_qa
        raise SystemExit(cain_qa("formulas",sys.argv[2]))
    p=argparse.ArgumentParser(); p.add_argument('--smoke-test', action='store_true'); p.add_argument('--smoke-output'); p.add_argument('--ui-smoke-test', action='store_true'); args=p.parse_args()
    if args.smoke_test or args.ui_smoke_test:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            os.environ['FABRICA_DATA_DIR']=tmp
            return run(args)
    return run(args)

def run(args):
    if not os.environ.get('FABRICA_DATA_DIR') and sys.platform == 'win32':
        os.environ['FABRICA_DATA_DIR'] = str(Path(os.environ.get('LOCALAPPDATA',str(Path.home()/'AppData'/'Local')))/'FabricaDeFormulas'/'dados')
    if not os.environ.get('FABRICA_DATA_DIR'):
        base = Path.home() / 'Library' / 'Application Support' if sys.platform == 'darwin' else Path(os.environ.get('XDG_DATA_HOME', str(Path.home()/'.local'/'share')))
        os.environ['FABRICA_DATA_DIR'] = str(base/'FabricaDeFormulas'/'dados')
    from fabrica.storage import data_dir
    data=data_dir(); server=None; worker=None; mutex=None
    try:
        data.mkdir(parents=True,exist_ok=True)
        logging.basicConfig(filename=data/'desktop.log',level=logging.INFO,encoding='utf-8')
        from fabrica.server import Handler
        import numpy, scipy, cv2, PIL
        check_assets(Path(__file__).resolve().parent)
        if sys.platform=='win32' and not args.smoke_test:
            if not webview_available(): raise RuntimeError('Microsoft Edge WebView2 Runtime ausente. Instale pelo site oficial da Microsoft.')
            if not args.ui_smoke_test:
                import ctypes
                from ctypes import wintypes
                kernel=ctypes.WinDLL('kernel32',use_last_error=True)
                kernel.CreateMutexW.argtypes=[ctypes.c_void_p,wintypes.BOOL,wintypes.LPCWSTR]
                kernel.CreateMutexW.restype=wintypes.HANDLE
                kernel.CloseHandle.argtypes=[wintypes.HANDLE]
                mutex=kernel.CreateMutexW(None,False,MUTEX)
                err=ctypes.get_last_error()
                if not mutex: raise OSError(err,'Não foi possível verificar instância única')
                if err==183: raise RuntimeError('A Fábrica de Fórmulas já está aberta. Use a janela existente.')
        try: server=LocalServer(('127.0.0.1',0 if (args.smoke_test or args.ui_smoke_test) else 8765),Handler)
        except OSError as exc: raise RuntimeError('Porta local 8765 indisponível. Feche a outra instância ou o programa que ocupa a porta e tente novamente.') from exc
        worker=threading.Thread(target=server.serve_forever,daemon=True); worker.start()
        url=f'http://127.0.0.1:{server.server_address[1]}'
        if args.smoke_test:
            with urlopen(url+'/',timeout=20) as r: assert 'FÁBRICA DE FÓRMULAS' in r.read().decode()
            with urlopen(url+'/guide.js',timeout=20) as r: assert 'SCENARIOS' in r.read().decode()
            with urlopen(url+'/navigation.js',timeout=20) as r: assert 'transition' in r.read().decode()
            with urlopen(url+'/favicon.ico',timeout=20) as r: assert r.read(4)==b'\x00\x00\x01\x00'
            with urlopen(url+'/api/audit',timeout=20) as r: assert json.load(r)
            payload=json.dumps({'expr':'2*x+1','names':['x'],'rows':[[3]]}).encode()
            with urlopen(Request(url+'/api/evaluate',payload,{'Content-Type':'application/json'}),timeout=20) as r: assert json.load(r)['resultados']==[7.0]
            with urlopen(url+'/api/library',timeout=20) as r: assert json.load(r)==[]
            assert (data/'formulas.sqlite3').is_file()
            if args.smoke_output: Path(args.smoke_output).write_text('OK: interface, icon, audit, math, SQLite',encoding='utf-8')
            return 0
        import webview
        webview.settings['ALLOW_DOWNLOADS']=True
        set_windows_identity()
        window = webview.create_window('Fábrica de Fórmulas — V2.4.4',url,width=1280,height=850,min_size=(420,520))
        native_check = {'icon': False, 'taskbar': False}
        ui_done = threading.Event(); ui_status = {'ok': False}
        def before_show():
            set_window_icon(window)
            if sys.platform == 'win32':
                native_check.update(icon=bool(window.native.Icon.Handle.ToInt64()),taskbar=bool(window.native.ShowInTaskbar and window.native.ShowIcon))
        window.events.before_show += before_show
        def page_js(body):
            # evaluate_js usa eval(), que a CSP do servidor local proíbe; run_js executa o código direto.
            raw = window.run_js("(function(){try{var v=(function(){"+body+"})();return JSON.stringify({ok:true,value:v===undefined?null:v})}catch(e){return JSON.stringify({ok:false,error:String(e)})}})()")
            if not raw: raise RuntimeError('Janela não respondeu ao teste')
            answer = json.loads(raw) if isinstance(raw, str) else raw
            if not answer['ok']: raise RuntimeError('Erro na página: '+answer['error'])
            return answer['value']
        def ui_probe():
            try:
                deadline = time.monotonic() + 90
                while time.monotonic() < deadline:
                    if page_js("return document.querySelectorAll('.scenario-card').length") == 15: break
                    time.sleep(.25)
                else: raise RuntimeError('Guia não carregou')
                if sys.platform == 'win32': assert native_check['icon'] and native_check['taskbar'], native_check
                assert page_js("return !document.getElementById('lab').hidden && document.getElementById('guide').hidden && document.getElementById('lesson').hidden")
                page_js("document.getElementById('lessonmode').click()")
                assert page_js("return !document.getElementById('lesson').hidden")
                page_js("document.getElementById('returnwork').click()")
                assert page_js("return !document.getElementById('lab').hidden")
                page_js("document.getElementById('quickhelp').click()")
                for scenario in ('calc','linear','square','compose','equal','challenge','units','badunits','text','graph','image','audio','video','repeat','dynamic'):
                    page_js("document.querySelector('[data-scenario=\""+scenario+"\"]').click();document.getElementById('wizNext').click();document.getElementById('wizNext').click();document.querySelector('#wizBody button.gold').click()")
                    limit = min(deadline, time.monotonic()+20)
                    while time.monotonic() < limit:
                        status = page_js("return document.querySelector('.outcome')?.className || ''")
                        if status:
                            if 'pass' not in status.split(): raise RuntimeError('Desafio reprovado: '+scenario)
                            break
                        time.sleep(.15)
                    else: raise RuntimeError('Teste guiado sem resposta: '+scenario)
                    page_js("document.getElementById('wizClose').click()")
                page_js("document.getElementById('returnwork').click()")
                assert page_js("return !document.getElementById('lab').hidden")
                if args.smoke_output: Path(args.smoke_output).write_text('OK: janela nativa, navegação opcional e 15 desafios reais', encoding='utf-8')
                ui_status['ok'] = True
            except Exception as exc:
                logging.exception('Falha no teste visual nativo')
                if args.smoke_output: Path(args.smoke_output).write_text(f'ERRO: janela nativa: {exc}', encoding='utf-8')
            finally:
                ui_done.set()
                window.destroy()
        if args.ui_smoke_test: window.events.loaded += ui_probe
        options = {'private_mode': False, 'storage_path': str(data/'webview')}
        if sys.platform == 'win32': options['gui']='edgechromium'
        elif sys.platform.startswith('linux'): options.update(gui='qt', icon=str(Path(__file__).resolve().parent/'fabrica'/'icone.png'))
        webview.start(**options)
        return (0 if ui_done.is_set() and ui_status['ok'] else 1) if args.ui_smoke_test else 0
    except Exception as exc:
        logging.exception('Falha na inicialização')
        if args.smoke_test or args.ui_smoke_test:
            if args.smoke_output: Path(args.smoke_output).write_text(f'ERRO: {exc}',encoding='utf-8')
            return 1
        if sys.platform=='win32':
            import ctypes
            ctypes.windll.user32.MessageBoxW(None, f'Falha ao iniciar: {exc}\nVerifique o Microsoft Edge WebView2 Runtime. Log: {data / "desktop.log"}', 'Fábrica de Fórmulas', 0x10)
        else: print(f"Falha ao iniciar: {exc}. Log: {data / 'desktop.log'}", file=sys.stderr)
        return 1
    finally:
        if server is not None:
            if worker is not None and worker.is_alive(): server.shutdown(); worker.join(timeout=5)
            server.server_close()
        if mutex: kernel.CloseHandle(mutex)
        logging.shutdown()

if __name__=='__main__': sys.exit(main())
