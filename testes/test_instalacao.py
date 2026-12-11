import tempfile,unittest
from pathlib import Path
from instalador.transaction import swap
class Instalacao(unittest.TestCase):
    def test_transacao(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);src=p/'origem com espaços';dest=p/'instalação';data=p/'dados';src.mkdir();dest.mkdir();data.mkdir();(src/'versao').write_text('nova');(dest/'versao').write_text('antiga');(data/'memoria').write_text('preservar')
            def fail(f):
                if f==dest:raise RuntimeError('falha simulada após instalar')
            with self.assertRaises(RuntimeError):swap(src,dest,fail)
            self.assertEqual((dest/'versao').read_text(encoding='utf-8'),'antiga');self.assertEqual((data/'memoria').read_text(encoding='utf-8'),'preservar');self.assertFalse(list(p.glob('instalação.*')))
            swap(src,dest,lambda f:self.assertEqual((f/'versao').read_text(encoding='utf-8'),'nova'))
            self.assertEqual((dest/'versao').read_text(encoding='utf-8'),'nova');self.assertEqual((data/'memoria').read_text(encoding='utf-8'),'preservar');self.assertFalse(list(p.glob('instalação.*')))
    def test_falha_primeira_instalacao(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);src=p/'src';src.mkdir();dest=p/'app';(src/'a').write_text('a')
            def fail(f):raise ValueError('verificação falhou')
            with self.assertRaises(ValueError):swap(src,dest,fail)
            self.assertFalse(dest.exists());self.assertEqual(list(p.iterdir()),[src])
