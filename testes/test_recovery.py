import unittest, tempfile, sys, subprocess, json
from pathlib import Path
from instalador.recovery import choose, RecoveryError, run, check_runtime
from instalador.transaction import swap
ROOT=Path(__file__).resolve().parents[1]
class RecoveryTests(unittest.TestCase):
    def test_fallback(self):
        calls=[]
        def attempt(x):
            if x==1: raise RecoveryError('incompatível')
            return 'ok'
        self.assertEqual(choose([1,2,3],attempt,lambda *x:calls.append(x)),'ok')
        self.assertEqual(calls,[(1,'start'),(1,'failed'),(2,'start'),(2,'passed')])
    def test_all_fail(self):
        def attempt(x): raise OSError(str(x))
        with self.assertRaisesRegex(RecoveryError,'1: 1; 2: 2'): choose([1,2],attempt)
    def test_nonzero(self):
        with self.assertRaisesRegex(RecoveryError,'Código 7'):run([sys.executable,'-c','raise SystemExit(7)'],10)
    def test_timeout(self):
        with self.assertRaisesRegex(RecoveryError,'Tempo limite'):run([sys.executable,'-c','import time;time.sleep(4)'],0.1)
    def test_probe(self):check_runtime()
    def test_unicode_windows_simulation(self):
        # Simulate Windows ANSI fallback regardless of actual host locale.
        from unittest.mock import patch
        original=Path.read_text
        def ansi(self,*args,**kwargs):
            if not args and 'encoding' not in kwargs: kwargs['encoding']='cp1252'
            return original(self,*args,**kwargs)
        from test_distribuicao import Distribuicao
        with patch.object(Path,'read_text',ansi):Distribuicao('test_paginas').test_paginas()
    def test_manifest(self):
        rows=json.loads((ROOT/'instalador/bootstrap/runtimes.json').read_text(encoding='utf-8'))['versions']
        self.assertEqual(len(rows),2)
        for r in rows:
            for osname in ('windows','mac'):
                self.assertTrue(r[osname].startswith('https://www.python.org/ftp/python/'));self.assertRegex(r[osname+'_sha256'],r'^[a-f0-9]{64}$')
    def test_rollback_after_ui_failure(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);src=p/'new';dst=p/'app';data=p/'dados';src.mkdir();dst.mkdir();data.mkdir()
            (src/'v').write_text('new');(dst/'v').write_text('old');(data/'db').write_text('memory')
            def verify(f):
                if f==dst:raise RecoveryError('window failed')
            with self.assertRaises(RecoveryError):swap(src,dst,verify)
            self.assertEqual((dst/'v').read_text(encoding='utf-8'),'old');self.assertEqual((data/'db').read_text(encoding='utf-8'),'memory')
