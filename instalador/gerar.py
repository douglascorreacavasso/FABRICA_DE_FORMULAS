"""Generate self-contained online installers. Go Windows bootstrap cross-build is not the installed app."""
from pathlib import Path
import base64, hashlib, io, os, shutil, subprocess, tarfile, tempfile, zipfile
ROOT=Path(__file__).resolve().parents[1]
FILES=['desktop.py','VERSION','requirements.txt','requirements-linux.txt','requirements-macos.txt','requirements-windows.txt','index.html','index.js','instalacao.html','instalador/versao.txt','instalador/transaction.py','instalador/recovery.py','instalador/release_gate.py','instalador/pack_posix.py','instalador/posix-prebuilt.sh','instalador/bootstrap/process.ps1','instalador/bootstrap/runtimes.json','relatorios/RELATORIO_CICLOS.json','.github/workflows/windows.yml']
FILES += [str(p.relative_to(ROOT)) for d in ('fabrica','assets','testes') for p in sorted((ROOT/d).glob('*')) if p.is_file() and p.suffix not in ('.pyc',)]
FILES=sorted(set(FILES))

def main():
    b=io.BytesIO()
    with tarfile.open(fileobj=b,mode='w:gz') as t:
        for f in FILES: t.add(ROOT/f,arcname=f,recursive=False)
    archive=b.getvalue(); digest=hashlib.sha256(archive).hexdigest()
    template=(ROOT/'instalador/bootstrap/unix.sh').read_text(encoding='utf-8').replace('__FF_SHA256__',digest)
    for name in ('Instalar-Linux.sh','Instalar-macOS.command'):
        p=ROOT/name; p.write_text(template+base64.encodebytes(archive).decode(),encoding='utf-8');p.chmod(0o755)
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        shutil.copy2(ROOT/'instalador/bootstrap/main.go',folder/'main.go')
        # build icon resource if available; included as reproducible COFF object, source retained
        res=ROOT/'instalador/bootstrap/icone_windows_amd64.syso'
        if res.exists(): shutil.copy2(res,folder/res.name)
        with zipfile.ZipFile(folder/'payload.zip','w',zipfile.ZIP_DEFLATED) as z:
            for f in FILES:z.write(ROOT/f,f)
            for name in ('install-windows.ps1','desinstalar-windows.ps1'):
                z.write(ROOT/'instalador/bootstrap'/name,name)
        env={**os.environ,'CGO_ENABLED':'0','GOOS':'windows','GOARCH':'amd64','GO111MODULE':'off'}
        subprocess.run(['go','build','-trimpath','-ldflags=-s -w','-o',str(ROOT/'Instalar-Windows-x64.exe'),'.'],cwd=folder,env=env,check=True)
        # same Go implementation, compiled for local OS, exercises actual extraction
        env={**os.environ,'CGO_ENABLED':'0','GOOS':'linux','GOARCH':'amd64','GO111MODULE':'off'}
        if os.uname().sysname=='Linux':
            # .syso is named for Windows; excluded by GOOS filename convention
            subprocess.run(['go','build','-trimpath','-o',str(folder/'test-bootstrap'),'.'],cwd=folder,env=env,check=True)
            subprocess.run([str(folder/'test-bootstrap'),'--verify-payload'],check=True)
    names=('Instalar-Windows-x64.exe','Instalar-Linux.sh','Instalar-macOS.command')
    (ROOT/'SHA256SUMS.txt').write_text(''.join(f'{hashlib.sha256((ROOT/n).read_bytes()).hexdigest()}  {n}\n' for n in names),encoding='ascii')
if __name__=='__main__':main()
