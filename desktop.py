"""Entrada desktop Windows e verificação headless do pacote instalado."""
# Janela do Windows • infraestrutura Codex, 27/12/2026
def janela_desktop(win):
    """Windows. Reutiliza o cabeçalho do aplicativo, sem título duplicado."""
    import sys
    if sys.platform != 'win32' or not hasattr(win.events, 'before_show'):
        return win

    def comando_janela_v2(action):
        import ctypes as c
        from ctypes import wintypes as w
        u = c.WinDLL('user32')
        h = w.HWND(win.native.Handle.ToInt64())
        if action in ('min', 'max', 'close'):
            cmd = {'min':0xf020,'max':0xf120 if u.IsZoomed(h) else 0xf030,'close':0xf060}
            u.PostMessageW(h, 0x112, cmd[action], 0)
        elif action == 'move':
            u.PostMessageW(h, 0xA1, 2, 0)
        elif win.resizable and not u.IsZoomed(h):
            hit = {'w':10,'e':11,'n':12,'nw':13,'ne':14,'s':15,'sw':16,'se':17}
            if action in hit:
                u.PostMessageW(h, 0xA1, hit[action], 0)

    attached = False
    def attach():
        nonlocal attached
        if attached:
            return
        from System.Drawing import Region
        from System.Drawing.Drawing2D import GraphicsPath
        from System.Windows.Forms import FormWindowState, FormBorderStyle, Screen
        form = win.native
        def resize(*args):
            if form.IsDisposed or form.WindowState == FormWindowState.Minimized:
                return
            w, h = int(form.Width), int(form.Height)
            if min(w, h) < 64:
                return
            if form.WindowState == FormWindowState.Maximized:
                form.Region = None
                return
            r = min(30, round(14 * int(getattr(form, 'DeviceDpi', 96)) / 96))
            shape = GraphicsPath()
            try:
                shape.AddArc(0, 0, 2*r, 2*r, 180, 90)
                shape.AddArc(w-2*r, 0, 2*r, 2*r, 270, 90)
                shape.AddLine(w, r, w, h)
                shape.AddLine(w, h, 0, h)
                shape.CloseFigure()
                form.Region = Region(shape)
            finally:
                shape.Dispose()
        def monitor(*args):
            if form.WindowState == FormWindowState.Normal:
                form.MaximizedBounds = Screen.FromControl(form).WorkingArea
        form.FormBorderStyle = getattr(FormBorderStyle, 'None')
        attached = True
        form.Resize += resize
        form.LocationChanged += monitor
        monitor()
        resize()

    def loaded():
        if not win.evaluate_js(r"""
(() => {
 if (document.getElementById('desktop-controls-v2')) return true;
 const api = window.pywebview?.api;
 if (!api?.comando_janela_v2) return false;
 const send = action => api.comando_janela_v2(action);
 const box = document.createElement('div');
 box.id = 'desktop-controls-v2';
 box.setAttribute('role','group');
 box.setAttribute('aria-label','Janela');
 box.style.cssText='display:flex;align-items:center;gap:4px;position:fixed;right:10px;top:8px;z-index:2147483646;color:#fff;user-select:none';
 const grip=document.createElement('span');
 grip.textContent='⠿';
 grip.title='Arrastar janela';
 grip.style.cssText='cursor:move;font:20px/28px Segoe UI Symbol,sans-serif;padding:0 4px;color:inherit';
 box.append(grip);
 for (const [act,icon,label] of [['min','−','Minimizar'],['max','□','Maximizar ou restaurar'],['close','×','Fechar']]) {
   const b=document.createElement('button');
   b.type='button'; b.title=label; b.setAttribute('aria-label',label);
   b.textContent=icon;
   b.style.cssText='all:initial;box-sizing:border-box;display:grid;place-items:center;width:30px;height:30px;cursor:pointer;font:16px/1 Segoe UI,sans-serif;color:inherit;border:1px solid #8886;border-radius:8px;background:#8882';
   b.onmouseenter=()=>b.style.background=act==='close'?'#c03232':'#8885';
   b.onmouseleave=()=>b.style.background='#8882';
   b.onfocus=()=>b.style.outline='2px solid currentColor';
   b.onblur=()=>b.style.outline='';
   b.onclick=e=>{e.stopPropagation();send(act)};
   box.append(b);
 }
 document.body.append(box);
 let head;
 function sync(){
   const next=document.querySelector('header') || document.querySelector('header,.topbar,.topo,.top,.titulo');
   if(next && next!==head){
     head=next;
     head.style.setProperty('padding-right','148px','important');
     head.style.setProperty('box-sizing','border-box','important');
     if(getComputedStyle(head).display==='flex') head.style.flexWrap='wrap';
   }
   const bounds=head?.getBoundingClientRect();
   box.style.top=(bounds && bounds.top>=-1 && bounds.top<32 ? Math.max(5,bounds.top+(Math.min(62,bounds.height)-30)/2):7)+'px';
   box.style.color=head?getComputedStyle(head).color:'white';
   box.style.background=(!bounds || bounds.bottom<34 || bounds.top>32)?'#202329':'transparent';
   if(box.style.background==='#202329'||box.style.background==='rgb(32, 35, 41)') box.style.color='white';
   box.style.borderRadius='8px';
   box.hidden=!!document.fullscreenElement;
   box.style.display=box.hidden?'none':'flex';
 }
 sync();
 window.addEventListener('resize',sync);
 document.addEventListener('fullscreenchange',sync);
 window.addEventListener('scroll',sync,{passive:true});
 new MutationObserver(()=>{if(!head?.isConnected)sync();if(!box.isConnected)document.body.append(box)}).observe(document.body,{childList:true,subtree:true});
 document.addEventListener('mousedown',e=>{
   if(e.button!==0 || e.target.closest('button,input,textarea,a,select,[role=button],[onclick],[contenteditable],label,canvas,svg,.chip,[data-action]'))return;
   if(e.target===grip || e.target===head || (head?.contains(e.target)&&e.target.matches('h1,h2,.brand,.marca,strong,small'))){
     e.preventDefault();send(e.detail===2?'max':'move');
   }
 });
 for(const [edge,style] of Object.entries({n:'top:0;left:6px;right:6px;height:4px',s:'bottom:0;left:6px;right:6px;height:4px',w:'left:0;top:6px;bottom:6px;width:4px',e:'right:0;top:6px;bottom:6px;width:4px',sw:'left:0;bottom:0',se:'right:0;bottom:0',nw:'left:0;top:0',ne:'right:0;top:0'})){
   const el=document.createElement('div');
   el.style.cssText='position:fixed;z-index:2147483647;cursor:'+edge+'-resize;'+style+(edge.length===2?';width:9px;height:9px':'');
   el.onmousedown=e=>{if(!e.button){e.preventDefault();send(edge)}};
   document.body.append(el);
 }
 return true;
})()

"""):
            return
        from System import Action
        win.native.Invoke(Action(attach))

    win.expose(comando_janela_v2)
    win.events.loaded += loaded
    return win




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
        window = janela_desktop(webview.create_window('Fábrica de Fórmulas — V2.4.4',url,width=1280,height=850,min_size=(420,520)))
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
