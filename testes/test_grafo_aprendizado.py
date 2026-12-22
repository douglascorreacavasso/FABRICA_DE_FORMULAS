import json, tempfile, threading, unittest, urllib.error, urllib.request
from pathlib import Path
from unittest.mock import patch
from fabrica import server
from fabrica.runtime import LocalServer
from fabrica.uso_do_grafo import UsoDoGrafo


class GrafoTest(unittest.TestCase):
    def test_descoberta_ensina_sugere_e_exporta(self):
        with tempfile.TemporaryDirectory() as d, patch.object(server, 'USO', UsoDoGrafo(Path(d) / 'g.sqlite', 'Fábrica de Fórmulas')):
            s = LocalServer(('127.0.0.1', 0), server.Handler)
            threading.Thread(target=s.serve_forever, daemon=True).start()

            def api(rota, corpo=None):
                r = urllib.request.Request(f'http://127.0.0.1:{s.server_address[1]}{rota}', None if corpo is None else json.dumps(corpo).encode(), {'Content-Type': 'application/json'})
                try: return json.load(urllib.request.urlopen(r))
                except urllib.error.HTTPError as e: return json.load(e)
            try:
                csv = 'segredo,y\n' + '\n'.join(f'{i},{2*i+1}' for i in range(40))
                h = api('/api/discover', {'csv': csv, 'persist': False, 'advanced': False})
                self.assertIn('estado', h)
                self.assertIn('erro', api('/api/discover', {'csv': ''}))
                r = api('/api/learning')
                self.assertEqual([e['y'] for e in r['eventos']], [h['estado'] == 'validada_empiricamente', False])
                self.assertEqual({'project','task','schema_id','x','y','event_id','source'}-set(r['eventos'][0]), set())
                self.assertNotIn('segredo', json.dumps(r))
                self.assertTrue(r['sugestoes'])
            finally:
                s.shutdown(); s.server_close()


if __name__ == '__main__': unittest.main()
