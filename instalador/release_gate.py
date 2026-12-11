"""Create release manifest only from native jobs with matching commit, evidence and files."""
import argparse, hashlib, json, re, shutil
from pathlib import Path
REQUIRED={'windows-2022':'FabricaDeFormulas-Setup-x64.exe','windows-2025':'FabricaDeFormulas-Setup-x64.exe','ubuntu-24.04':'FabricaDeFormulas-Linux-x64.sh','macos-15':'FabricaDeFormulas-macOS-arm64.command','macos-15-intel':'FabricaDeFormulas-macOS-x64.command'}
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def collect(src,dst,commit,version):
    if not re.fullmatch('[a-f0-9]{40}',commit) or not re.fullmatch(r'\d+\.\d+\.\d+',version):raise ValueError('commit ou versão inválida')
    files={}
    for runner,name in REQUIRED.items():
        folder=src/runner; proof=json.loads((folder/'proof.json').read_text(encoding='utf-8'))
        asset=folder/name
        if proof!={'runner':runner,'commit':commit,'version':version,'asset':name,'sha256':digest(asset),'native_install_ui_uninstall':True}:raise ValueError(f'Evidência inválida: {runner}')
        if asset.stat().st_size<1:raise ValueError('Arquivo vazio')
        # Publish Windows build from 2022; 2025 independently verifies native build.
        if name not in files:files[name]=asset
    dst.mkdir(parents=True,exist_ok=True)
    manifest={'version':version,'commit':commit,'status':'native-ci-passed','platforms':{}}
    for name,asset in files.items():
        shutil.copy2(asset,dst/name)
        manifest['platforms'][name]={'sha256':digest(asset),'bytes':asset.stat().st_size}
    (dst/'release-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    (dst/'SHA256SUMS.txt').write_text(''.join(f'{v["sha256"]}  {k}\n' for k,v in manifest['platforms'].items()),encoding='ascii')
def proof(folder,runner,commit,version):
    name=REQUIRED[runner];asset=folder/name
    (folder/'proof.json').write_text(json.dumps({'runner':runner,'commit':commit,'version':version,'asset':name,'sha256':digest(asset),'native_install_ui_uninstall':True}),encoding='utf-8')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['proof','collect']);p.add_argument('--source',type=Path,required=True);p.add_argument('--destination',type=Path);p.add_argument('--runner');p.add_argument('--commit',required=True);p.add_argument('--version',required=True);a=p.parse_args()
    if a.mode=='proof':proof(a.source,a.runner,a.commit,a.version)
    else:collect(a.source,a.destination,a.commit,a.version)
