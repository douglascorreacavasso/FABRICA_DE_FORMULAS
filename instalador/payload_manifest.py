from pathlib import Path
import hashlib,json
root=Path('dist/FabricaDeFormulas')
assert root.is_dir()
files={}
for f in sorted(root.rglob('*')):
 if f.is_file():
  h=hashlib.sha256()
  with f.open('rb') as r:
   for block in iter(lambda:r.read(1024*1024),b''): h.update(block)
  files[f.relative_to(root).as_posix()]={'size':f.stat().st_size,'sha256':h.hexdigest()}
assert 'FabricaDeFormulas.exe' in files
release=Path('release');release.mkdir(exist_ok=True)
(release/'PAYLOAD-MANIFEST.json').write_text(json.dumps({'version':'2.4.5','files':files},indent=2),encoding='utf-8')
