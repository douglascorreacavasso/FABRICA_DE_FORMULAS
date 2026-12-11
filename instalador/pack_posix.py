"""Package a previously built native app; no Python needed at installation time."""
import argparse, base64, hashlib, platform, tarfile, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def pack(bundle, output, system, arch):
    bundle=Path(bundle).resolve(); output=Path(output)
    expected='FabricaDeFormulas.app' if system=='Darwin' else 'FabricaDeFormulas'
    relative='Contents/MacOS/FabricaDeFormulas' if system=='Darwin' else 'FabricaDeFormulas'
    if bundle.name!=expected or not (bundle/relative).is_file(): raise ValueError('Bundle inválido')
    with tempfile.TemporaryDirectory() as tmp:
        archive=Path(tmp)/'bundle.tar.gz'
        with tarfile.open(archive,'w:gz',dereference=False) as tar:tar.add(bundle,arcname=expected)
        with archive.open('rb') as handle: digest=hashlib.file_digest(handle,'sha256').hexdigest()
        header=(ROOT/'instalador/posix-prebuilt.sh').read_text(encoding='utf-8').replace('__SYSTEM__',system).replace('__ARCH__',arch).replace('__SHA256__',digest)
        output.parent.mkdir(parents=True,exist_ok=True)
        with output.open('wb') as out,archive.open('rb') as inp:
            out.write(header.encode('utf-8'));base64.encode(inp,out)
        output.chmod(0o755)
    return output
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('bundle');p.add_argument('output');a=p.parse_args();pack(a.bundle,a.output,platform.system(),platform.machine())
