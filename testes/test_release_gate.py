import tempfile,unittest,json,subprocess,os,platform,shutil
from pathlib import Path
from instalador.release_gate import collect,proof,REQUIRED
from instalador.pack_posix import pack
C='a'*40; V='2.4.4'
class Gate(unittest.TestCase):
 def fixture(self,root):
  for runner,name in REQUIRED.items():
   d=root/runner;d.mkdir();(d/name).write_bytes(('fixture-'+runner).encode());proof(d,runner,C,V)
 def test_all_required(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);s=p/'src';s.mkdir();self.fixture(s);d=p/'out';collect(s,d,C,V);m=json.loads((d/'release-manifest.json').read_text(encoding='utf-8'));self.assertEqual(len(m['platforms']),4)
 def test_missing_runner(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);s=p/'src';s.mkdir();self.fixture(s);(s/'macos-15'/'proof.json').unlink()
   with self.assertRaises(FileNotFoundError):collect(s,p/'out',C,V)
   self.assertFalse((p/'out').exists())
 def test_corrupted_or_old_commit(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);s=p/'src';s.mkdir();self.fixture(s);d=s/'windows-2022';(d/REQUIRED['windows-2022']).write_bytes(b'corrupt')
   with self.assertRaises(ValueError):collect(s,p/'out',C,V)
   proof(d,'windows-2022','b'*40,V)
   with self.assertRaises(ValueError):collect(s,p/'out',C,V)
 def test_no_control_characters(self):
  root=Path(__file__).resolve().parents[1]
  for name in ('index.html','instalacao.html'):
   text=(root/name).read_text(encoding='utf-8');self.assertFalse(any(ord(c)<32 and c not in '\r\n\t' for c in text));self.assertNotIn('href="Instalar-',text)
 @unittest.skipUnless(platform.system()=='Linux' and platform.machine()=='x86_64','fixture Linux x64')
 def test_real_shell_install_update_and_rollback(self):
  with tempfile.TemporaryDirectory(prefix='ff teste ç ') as t:
   p=Path(t);app=p/'FabricaDeFormulas';app.mkdir();exe=app/'FabricaDeFormulas';dest=p/'dados'/'FabricaDeFormulas'/'app';env={**os.environ,'HOME':str(p/'home'),'XDG_DATA_HOME':str(p/'dados'),'DISPLAY':':fixture'};dest.parent.mkdir(parents=True)
   def make(version,fail=False):
    exe.write_text('#!/bin/bash\n'+('case "$0" in */app/*) exit 17;; esac\n' if fail else '')+'printf "OK: fixture\\n" > "$3"\n',encoding='utf-8');exe.chmod(0o755);(app/'version').write_text(version);return pack(app,p/'setup.sh','Linux','x86_64')
   def install(setup,ok=True,mode='--no-launch'):
    r=subprocess.run(['bash',str(setup),mode],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=30);self.assertEqual(r.returncode==0,ok,r.stdout.decode(errors='replace'))
   # Teste negativo: o pacote sem plugin deve ser recusado antes de criar destino.
   setup=make('missing-plugin');install(setup,False);self.assertFalse(dest.exists())
   # Biblioteca ELF mínima, apenas fixture do preflight ldd, não representa Qt real.
   compiler=shutil.which('cc')
   if not compiler:self.skipTest('compilador ausente para fixture ELF')
   plugin=app/'_internal'/'PyQt6'/'Qt6'/'plugins'/'platforms'/'libqxcb.so'
   plugin.parent.mkdir(parents=True)
   subprocess.run([compiler,'-shared','-fPIC','-x','c','-','-o',str(plugin)],input=b'#include <stdio.h>\nvoid fixture(void){puts("fixture");}\n',check=True)
   setup=make('one');install(setup,mode='--verify-payload');install(setup);self.assertEqual((dest/'version').read_text(),'one')
   memory=dest.parent/'dados'/'db';memory.parent.mkdir();memory.write_text('preserve')
   setup=make('two',True);install(setup,False);self.assertEqual((dest/'version').read_text(),'one');self.assertEqual(memory.read_text(),'preserve')
   setup=make('three');install(setup);self.assertEqual((dest/'version').read_text(),'three');self.assertEqual(memory.read_text(),'preserve')
   raw=setup.read_bytes();setup.write_bytes(raw[:-15]+b'AAAAAAAAAAAAAA\n');install(setup,False);self.assertEqual((dest/'version').read_text(),'three')
