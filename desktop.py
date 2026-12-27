"""Entrada desktop Windows e verificação headless do pacote instalado."""
# Janela do Windows • infraestrutura Codex, 27/12/2026
"""Moldura Windows para a janela principal. Mantém cliente, eventos e menu do sistema."""
def janela_desktop(app):
    import sys
    if sys.platform != "win32":
        return app
    if hasattr(app, "winfo_id"):
        def attach():
            import ctypes as c
            root = c.windll.user32.GetAncestor(app.winfo_id(), 2)
            if root:
                _moldura_windows(root, app)
        app.bind("<Map>", lambda e: attach() if e.widget is app else None, add="+")
        app.after(60, attach)
    elif hasattr(app.events, "before_show"):
        def attach():
            if hasattr(app.native, "Handle"):
                _moldura_windows(int(app.native.Handle.ToInt64()), app)
        app.events.before_show += attach
    return app


def _moldura_windows(hwnd, owner):
    import ctypes as c
    from ctypes import wintypes as w
    import logging
    if getattr(owner, "_desktop_frame_hwnd", None) == hwnd:
        return
    u, g, cc = (c.WinDLL(x) for x in ("user32", "gdi32", "comctl32"))
    ptr, num, uint, rect = c.c_void_p, c.c_ssize_t, c.c_size_t, w.RECT
    callback = c.WINFUNCTYPE(num, ptr, w.UINT, uint, num, uint, uint)
    def api(lib, name, out, *types):
        fn = getattr(lib, name)
        fn.restype, fn.argtypes = out, types
        return fn
    forward = api(cc, "DefSubclassProc", num, ptr, w.UINT, uint, num)
    install = api(cc, "SetWindowSubclass", w.BOOL, ptr, callback, uint, uint)
    remove = api(cc, "RemoveWindowSubclass", w.BOOL, ptr, callback, uint)
    region = api(u, "SetWindowRgn", c.c_int, ptr, ptr, w.BOOL)
    rounded = api(g, "CreateRoundRectRgn", ptr, *([c.c_int] * 6))
    box = api(g, "CreateRectRgn", ptr, *([c.c_int] * 4))
    union = api(g, "CombineRgn", c.c_int, ptr, ptr, ptr, c.c_int)
    delete = api(g, "DeleteObject", w.BOOL, ptr)
    zoom = api(u, "IsZoomed", w.BOOL, ptr)
    iconic = api(u, "IsIconic", w.BOOL, ptr)
    bounds = api(u, "GetWindowRect", w.BOOL, ptr, c.POINTER(rect))
    dc_for = api(u, "GetWindowDC", ptr, ptr)
    release = api(u, "ReleaseDC", c.c_int, ptr, ptr)
    paint = api(u, "FillRect", c.c_int, ptr, c.POINTER(rect), ptr)
    brush = api(g, "CreateSolidBrush", ptr, w.DWORD)
    font = api(g, "GetStockObject", ptr, c.c_int)
    select = api(g, "SelectObject", ptr, ptr, ptr)
    text = api(u, "DrawTextW", c.c_int, ptr, w.LPCWSTR, c.c_int, c.POINTER(rect), w.UINT)
    color = api(g, "SetTextColor", w.DWORD, ptr, w.DWORD)
    mode = api(g, "SetBkMode", c.c_int, ptr, c.c_int)
    title = api(u, "GetWindowTextW", c.c_int, ptr, w.LPWSTR, c.c_int)
    post = api(u, "PostMessageW", w.BOOL, ptr, w.UINT, uint, num)
    style = api(u, "GetWindowLongW", w.LONG, ptr, c.c_int)
    position = api(u, "SetWindowPos", w.BOOL, ptr, ptr, *([c.c_int] * 5))
    dpi = api(u, "GetDpiForWindow", w.UINT, ptr) if hasattr(u, "GetDpiForWindow") else lambda h: 96
    adjust = api(u, "AdjustWindowRectExForDpi", w.BOOL, c.POINTER(rect), w.DWORD, w.BOOL, w.DWORD, w.UINT) if hasattr(u, "AdjustWindowRectExForDpi") else None
    classic = api(u, "AdjustWindowRectEx", w.BOOL, c.POINTER(rect), w.DWORD, w.BOOL, w.DWORD)
    last = None

    def frame(h, msg, wp, lp, ident, data):
        nonlocal last
        try:
            if msg == 0x82:  # WM_NCDESTROY
                remove(h, proc, ident)
            elif msg in (0x83, 5, 0x85, 0x86, 0x84, 0xa1, 0xae, 0xaf):
                flags = style(h, -16)
                if flags & 0xc00000 != 0xc00000 or iconic(h) or u.GetMenu(w.HWND(h)):
                    return forward(h, msg, wp, lp)
                scale = (dpi(h) or 96) / 96
                full = bool(zoom(h))
                edge = round((8 if full else 3) * scale)
                bar, button, radius = round(27*scale), round(42*scale), round(14*scale)
                # Preserve native client margins. WinForms uses these to recover RestoreBounds.
                if not full:
                    margins = rect()
                    args = (c.byref(margins), flags, False, style(h, -20))
                    valid = adjust(*args, dpi(h) or 96) if adjust else classic(*args)
                    if valid and margins.right > 0 and -margins.top > margins.right:
                        edge = margins.right
                        bar = -margins.top - edge
                if msg == 0x83 and lp:  # WM_NCCALCSIZE
                    r = c.cast(lp, c.POINTER(rect)).contents
                    r.left += edge
                    r.right -= edge
                    r.top += edge + bar
                    r.bottom -= edge
                    return 0
                r = rect()
                bounds(h, c.byref(r))
                width, height = r.right-r.left, r.bottom-r.top
                if msg == 5 and width > 60 and height > 60:
                    key = (width, height, full, radius)
                    if last != key:
                        last = key
                        if full:
                            region(h, None, True)
                        else:
                            top = rounded(0, 0, width+1, height+1, radius*2, radius*2)
                            bottom = box(0, radius, width, height)
                            if top and bottom and union(top, top, bottom, 2) and region(h, top, True):
                                top = None  # Windows owns the region after success.
                            if top:
                                delete(top)
                            if bottom:
                                delete(bottom)
                elif msg in (0x85, 0x86, 0xae, 0xaf):
                    dc = dc_for(h)
                    if dc:
                        bg = brush(0x261a10)
                        old = select(dc, font(17))
                        try:
                            for band in ((0,0,width,edge+bar),(0,edge+bar,edge,height),
                                         (width-edge,edge+bar,width,height),(edge,height-edge,width-edge,height)):
                                paint(dc, c.byref(rect(*band)), bg)
                            mode(dc, 1)
                            color(dc, 0xefe5da)
                            caption = c.create_unicode_buffer(300)
                            title(h, caption, len(caption))
                            right = width-edge
                            text(dc, caption.value, -1, c.byref(rect(radius,edge,right-3*button,edge+bar)), 0x8824)
                            for i, label in enumerate(("×", "❐" if full else "□", "–")):
                                x = right-(i+1)*button
                                text(dc, label, -1, c.byref(rect(x,edge,x+button,edge+bar)), 0x25)
                        finally:
                            select(dc, old)
                            delete(bg)
                            release(h, dc)
                    return 1 if msg == 0x86 else 0
                elif msg == 0x84:  # WM_NCHITTEST
                    x, y = c.c_short(lp).value-r.left, c.c_short(lp >> 16).value-r.top
                    if not full and flags & 0x40000:
                        side = -1 if x < edge else 1 if x >= width-edge else 0
                        if y < edge:
                            return 13 if side < 0 else 14 if side > 0 else 12
                        if y >= height-edge:
                            return 16 if side < 0 else 17 if side > 0 else 15
                        if side:
                            return 10 if side < 0 else 11
                    if y < edge + bar:
                        slot = (width-edge-1-x) // button
                        if slot == 0:
                            return 20
                        if slot == 1 and flags & 0x10000:
                            return 9
                        if slot == 2 and flags & 0x20000:
                            return 8
                        return 2
                    return 1
                elif msg == 0xa1 and wp in (8,9,20):
                    post(h, 0x112, {8:0xf020, 9:0xf120 if full else 0xf030, 20:0xf060}[wp], 0)
                    return 0
        except Exception:
            logging.exception("Falha na moldura da janela")
        return forward(h, msg, wp, lp)

    proc = callback(frame)
    if install(hwnd, proc, 311, 0):
        owner._desktop_frame_ref = proc
        owner._desktop_frame_hwnd = hwnd
        position(hwnd, None, 0, 0, 0, 0, 0x37)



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
