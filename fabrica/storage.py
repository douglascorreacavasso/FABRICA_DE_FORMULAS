import sqlite3,json,hashlib,datetime,ast,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def data_dir():
    if os.environ.get('FABRICA_DATA_DIR'):
        return Path(os.environ['FABRICA_DATA_DIR']).expanduser().resolve()
    if getattr(sys, 'frozen', False) and sys.platform == 'win32':
        return Path(os.environ.get('LOCALAPPDATA', str(Path.home() / 'AppData' / 'Local'))) / 'FabricaDeFormulas' / 'dados'
    return ROOT / 'dados'
DB=data_dir()/'formulas.sqlite3' 

def connect(path=DB):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True); c=sqlite3.connect(path,timeout=10); c.execute('PRAGMA journal_mode=WAL'); c.execute('CREATE TABLE IF NOT EXISTS formulas (id TEXT PRIMARY KEY, criado TEXT NOT NULL, payload TEXT NOT NULL)'); c.execute('CREATE TABLE IF NOT EXISTS concepts (id TEXT PRIMARY KEY, expression TEXT NOT NULL)'); c.execute('CREATE TABLE IF NOT EXISTS formula_concepts (formula_id TEXT, concept_id TEXT, PRIMARY KEY(formula_id,concept_id))'); c.commit(); return c

def save(result,path=DB):
    data=json.dumps(result,ensure_ascii=False,sort_keys=True,allow_nan=False); ident=hashlib.sha256(data.encode()).hexdigest(); c=connect(path)
    try:
        with c:
            c.execute('INSERT OR IGNORE INTO formulas VALUES (?,?,?)',(ident,datetime.datetime.now(datetime.timezone.utc).isoformat(),data))
            if result.get('estado')=='validada_empiricamente' and 'variaveis' in result:
                from .engine import compile_expr
                compile_expr(result['expressao'],result['variaveis'])
                for node in ast.walk(ast.parse(result['expressao'],mode='eval')):
                    if isinstance(node,(ast.BinOp,ast.Call)):
                        expr=ast.unparse(node); key=hashlib.sha256(expr.encode()).hexdigest()
                        c.execute('INSERT OR IGNORE INTO concepts VALUES (?,?)',(key,expr))
                        c.execute('INSERT OR IGNORE INTO formula_concepts VALUES (?,?)',(ident,key))
    finally:c.close()
    return ident

def listing(path=DB):
    c=connect(path)
    try:return [{'id':i,'criado':d,**json.loads(p)} for i,d,p in c.execute('SELECT id,criado,payload FROM formulas ORDER BY criado DESC LIMIT 200')]
    finally:c.close()


def concepts(path=DB):
    c=connect(path)
    try:return [{'id':i,'expressao':e,'referencias':n} for i,e,n in c.execute('SELECT c.id,c.expression,COUNT(f.formula_id) FROM concepts c JOIN formula_concepts f ON c.id=f.concept_id GROUP BY c.id ORDER BY COUNT(f.formula_id) DESC,c.id LIMIT 200')]
    finally:c.close()
