"""Isolated, bounded build and recovery. Never installs into system Python."""
import argparse, json, os, platform, shutil, subprocess, sys, tempfile, time
from pathlib import Path
try:
    from .transaction import swap, smoke
except ImportError:
    from transaction import swap, smoke
ROOT=Path(__file__).resolve().parents[1]
ASSETS=('index.html','guide.css','guide.js','navigation.js','icone.png','icone.ico')
PROFILES=('normal','clean-cache')
class RecoveryError(RuntimeError): pass

def choose(attempts, action, record=lambda *a:None):
    errors=[]
    for name in attempts:
        record(name,'start')
        try:
            result=action(name)
        except (RuntimeError, OSError, subprocess.SubprocessError) as exc:
            errors.append(f'{name}: {exc}');record(name,'failed')
        else:
            record(name,'passed');return result
    raise RecoveryError('Nenhuma rota validada: '+'; '.join(errors))

def check_runtime():
    if not (3,11)<=sys.version_info[:2]<=(3,14) or sys.maxsize<=2**32:
        raise RecoveryError('Python 64 bits entre 3.11 e 3.14 necessário')
    import ssl, sqlite3, venv, ensurepip

def run(args,timeout=900,env=None):
    print('EXEC:',repr([str(x) for x in args]),flush=True)
    child_env={**os.environ,'PYTHONUTF8':'1','PYTHONIOENCODING':'utf-8','PYTHONNOUSERSITE':'1'}
    for k in list(child_env):
        if k.startswith('PIP_') or k in ('PYTHONPATH','PYTHONHOME'): child_env.pop(k,None)
    child_env['PIP_CONFIG_FILE']=os.devnull
    if env:child_env.update(env)
    try:
        log=os.environ.get('FF_BUILD_LOG')
        if log:
            with open(log,'ab') as stream:
                stream.write(('\nEXEC: '+repr([str(x) for x in args])+'\n').encode('utf-8'));stream.flush()
                subprocess.run([str(x) for x in args],cwd=ROOT,env=child_env,check=True,timeout=timeout,stdout=stream,stderr=subprocess.STDOUT)
        else:subprocess.run([str(x) for x in args],cwd=ROOT,env=child_env,check=True,timeout=timeout)
    except subprocess.TimeoutExpired as e:raise RecoveryError(f'Tempo limite de {timeout}s: {args[0]}') from e
    except subprocess.CalledProcessError as e:raise RecoveryError(f'Código {e.returncode}: {args[0]}') from e

def ui_smoke(folder,relative):
    with tempfile.TemporaryDirectory() as t:
        proof=Path(t)/'ui.txt'
        try:run([folder/relative,'--ui-smoke-test','--smoke-output',proof],120)
        except RecoveryError as exc:
            if proof.exists():raise RecoveryError(proof.read_text(encoding='utf-8')) from exc
            raise
        if not proof.is_file() or not proof.read_text(encoding='utf-8').startswith('OK:'):
            raise RecoveryError('Janela nativa não gerou evidência válida')

def build(profile,work,req,system):
    folder=work/profile;folder.mkdir();venv=folder/'venv'
    run([sys.executable,'-m','venv',venv],180)
    p=venv/('Scripts/python.exe' if system=='Windows' else 'bin/python')
    pip=[p,'-m','pip','--isolated','--disable-pip-version-check']
    # Re-resolve compatible versions from the official registry in a fresh environment.
    # A cache failure cannot taint the second attempt. Native extensions must be wheels.
    opts=['--index-url','https://pypi.org/simple','--only-binary=:all:','--no-binary=proxy-tools','--retries','3','--timeout','45']
    if profile=='clean-cache':opts+=['--no-cache-dir']
    run(pip+['install']+opts+['-r',req],1200)
    run(pip+['check'],60)
    run([p,'-c','import numpy, scipy, PIL, cv2, webview, PyInstaller; import sqlite3'],90)
    run([p,'-m','unittest','discover','-s','testes','-q'],300)
    dist=folder/'dist';args=[p,'-m','PyInstaller','--noconfirm','--clean','--onedir','--name','FabricaDeFormulas','--distpath',dist,'--workpath',folder/'work','--specpath',folder,'--paths',ROOT]
    for a in ASSETS:args+=['--add-data',str(ROOT/'fabrica'/a)+':fabrica']
    args+=['--add-data',str(ROOT/'fabrica/bridge.cjs')+':fabrica','--add-data',str(ROOT/'fabrica/vendor')+':fabrica/vendor','--add-data',str(ROOT/'fabrica/cain24')+':fabrica/cain24']
    args+=['--add-data',str(ROOT/'relatorios/RELATORIO_CICLOS.json')+':relatorios','--collect-all','webview']
    if system=='Windows':args+=['--windowed','--icon',ROOT/'assets/icone.ico','--version-file',ROOT/'instalador/versao.txt']
    elif system=='Darwin':args+=['--windowed','--icon',ROOT/'assets/icone.icns','--osx-bundle-identifier','com.douglascorreacavasso.fabricadeformulas']
    run(args+[ROOT/'desktop.py'],1500)
    relative={'Windows':'FabricaDeFormulas.exe','Darwin':'Contents/MacOS/FabricaDeFormulas','Linux':'FabricaDeFormulas'}[system]
    src=dist/('FabricaDeFormulas.app' if system=='Darwin' else 'FabricaDeFormulas')
    smoke(src,relative)
    ui_smoke(src,relative) # no silent headless downgrade
    run(pip+['freeze'],60)
    return src,relative

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--probe',action='store_true');ap.add_argument('--destination',type=Path);ap.add_argument('--work',type=Path);a=ap.parse_args();check_runtime()
    if a.probe:print(sys.version);return
    system=platform.system();req={'Windows':'requirements-windows.txt','Linux':'requirements-linux.txt','Darwin':'requirements-macos.txt'}[system]
    if not a.destination or not a.work:ap.error('destination e work obrigatórios')
    a.work.mkdir(parents=True,exist_ok=True)
    a.destination.parent.mkdir(parents=True,exist_ok=True)
    if min(shutil.disk_usage(a.work).free,shutil.disk_usage(a.destination.parent).free)<3*1024**3:
        raise RecoveryError('Espaço insuficiente: reserve pelo menos 3 GiB livres no disco de trabalho e no destino')
    with tempfile.TemporaryDirectory(prefix='build-',dir=a.work) as t:
        src,rel=choose(PROFILES,lambda p:build(p,Path(t),req,system),lambda p,s:print(f'ROTA {p}: {s}',flush=True))
        # Verify the installed copy including the native window; restore previous version on failure.
        def verify(folder):smoke(folder,rel);ui_smoke(folder,rel)
        swap(src,a.destination,verify)
    print('OK: instalação e janela verificadas',flush=True)
if __name__=='__main__':main()
