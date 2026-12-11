"""Install an already built desktop bundle with staged verification and rollback."""
import argparse, os, shutil, subprocess, tempfile, uuid
from pathlib import Path

def swap(src,base,verify):
    src=Path(src);base=Path(base)
    if not src.is_dir() or src.is_symlink() or base.is_symlink():raise ValueError('Diretório de instalação inválido')
    if base.exists() and not base.is_dir():raise ValueError('Destino não é diretório')
    base.parent.mkdir(parents=True,exist_ok=True)
    token=uuid.uuid4().hex;stage=base.with_name(base.name+'.new-'+token);old=base.with_name(base.name+'.backup-'+token)
    moved=False;installed=False
    try:
        shutil.copytree(src,stage,symlinks=True)
        verify(stage)
        if base.exists():base.rename(old);moved=True
        stage.rename(base);installed=True
        verify(base)
    except BaseException:
        if installed and base.exists():shutil.rmtree(base)
        if moved:old.rename(base)
        raise
    finally:
        if stage.exists():shutil.rmtree(stage)
    if old.exists():
        # An inability to remove a backup must not invalidate the working installation.
        try:shutil.rmtree(old)
        except OSError:print('Backup anterior preservado:',old)

def smoke(folder,relative):
    if Path(relative).is_absolute() or '..' in Path(relative).parts:raise ValueError('Executável inválido')
    with tempfile.TemporaryDirectory() as tmp:
        proof=Path(tmp)/'proof.txt';exe=folder/relative
        try: subprocess.run([str(exe),'--smoke-test','--smoke-output',str(proof)],check=True,timeout=180)
        except subprocess.CalledProcessError as exc:
            if proof.is_file():raise RuntimeError(proof.read_text(encoding='utf-8')) from exc
            raise
        if not proof.is_file() or not proof.read_text(encoding='utf-8').startswith('OK:'):raise RuntimeError('Comprovante de execução inválido')

def main():
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('destination');p.add_argument('relative_exe');a=p.parse_args()
    swap(a.source,a.destination,lambda f:smoke(f,a.relative_exe))
if __name__=='__main__':main()
