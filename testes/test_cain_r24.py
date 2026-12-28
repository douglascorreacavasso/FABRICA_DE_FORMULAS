import hashlib,json,sqlite3,tempfile,threading,unittest,urllib.request,os
from contextlib import closing
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch
from fabrica import arithmetic_r24 as A
from fabrica.creative_core import execute

def exact_dp(values):
    """Independent subset DP oracle; no syntax planner or selection."""
    out={1<<i:{Fraction(v)} for i,v in enumerate(values)}
    for mask in range(1,16):
        if mask in out:continue
        vals=set();left=(mask-1)&mask
        while left:
            right=mask^left
            if right and left<right:
                for x in out[left]:
                    for y in out[right]:
                        vals.update((x+y,x-y,y-x,x*y))
                        if y:vals.add(x/y)
                        if x:vals.add(y/x)
            left=(left-1)&mask
        out[mask]=vals
    return out[15]
class TestR24(unittest.TestCase):
    def test_manifest_plans(self):
        m=json.loads((A.ENGINE/"MANIFEST.json").read_text())
        self.assertEqual(len(m),33)
        for k,v in m.items():self.assertEqual(hashlib.sha256((A.ENGINE/k).read_bytes()).hexdigest(),v)
        self.assertEqual(set(A.generate_shapes()[0]),set(range(5)))
    def test_native_manual_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            r=execute("formulas","case",{"values":[1,2,3,4],"target":24},p)
            self.assertEqual(r["r24"]["status"],"not_needed")
            self.assertFalse((p/"cain_r24").exists())
            r=execute("formulas","case",{"values":[1,2,3,4],"target":24,"r24_variations":True},p)
            a=r["r24"];self.assertEqual(r["r24_trigger"],"manual")
            self.assertEqual(a["status"],"candidato_verificado")
            prior={A.checked(x["expression"],[1,2,3,4],24) for x in r["candidates"] if x["verified"]}
            keys={A.checked(x["expression"],[1,2,3,4],24) for x in a["candidates"]}
            self.assertTrue(keys);self.assertFalse(keys&prior);self.assertEqual(len(keys),len(a["candidates"]))
            self.assertFalse(a["automatic_promotion"]);self.assertEqual(a["neural"]["samples"],5)
            self.assertEqual(a["neural"]["status"],"cold_start")
            n=execute("formulas","case",{"values":[1,1,1,1],"target":99999},p)
            self.assertEqual(n["r24_trigger"],"r19_abstention")
            self.assertEqual(n["status"],"abstencao")
            self.assertEqual(n["r24"]["negative_shapes"],5)
            self.assertEqual(n["r24"]["neural"]["samples"],10)
    def test_duplicate_restart_and_isolation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);host=p/"native.sqlite";host.write_bytes(b"preserve")
            a=A.explore(p,"A",[1,2,3,4],24,[])
            b=A.explore(p,"A",[1,2,3,4],24,[])
            c=A.explore(p,"B",[1,1,1,1],99999,[])
            self.assertEqual(a["new_receipts"],5);self.assertEqual(b["new_receipts"],0)
            self.assertEqual(a["graph"],b["graph"]);self.assertEqual(c["neural"]["samples"],5)
            self.assertTrue(b["ranking_previous"]);self.assertEqual(host.read_bytes(),b"preserve")
    def test_no_reorder_no_bad(self):
        vals=[1,2,3,4]
        self.assertEqual(A.checked("((1+2)+3)*4",vals,24),A.checked("4*(3+(2+1))",vals,24))
        with self.assertRaises(ValueError):A.checked("24",vals,24)
        with self.assertRaises(ValueError):A.checked("2**3*3",vals,24)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            r=A.explore(p,"A",[3,3,8,8],24,["8/(3-8/3)"])
            self.assertEqual(r["status"],"abstencao")
            with patch.object(A,"generate_shapes",side_effect=RuntimeError("unavailable")):
                off=A.explore(p,"B",vals,24,[])
                self.assertEqual(off["status"],"cain_unavailable")
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);A.explore(p,"A",[1,2,3,4],24,[])
            dbpath=next(p.rglob("experiencia.sqlite"))
            with closing(sqlite3.connect(dbpath)) as db,db:
                raw,key=db.execute("SELECT record,digest FROM receipts LIMIT 1").fetchone()
                r=json.loads(raw);r["label"]=1-r["label"]
                db.execute("UPDATE receipts SET record=? WHERE digest=?",(json.dumps(r),key))
            with self.assertRaises(ValueError):A.explore(p,"A",[1,1,1,1],99999,[])
    def test_fixed_holdout_against_dp(self):
        fixtures=[([2,3,4,5],26),([2,7,8,9],100),([1,3,5,7],24),([2,2,6,8],24),([3,3,8,8],24),([1,1,1,1],99999),([2,4,8,16],17),([9,9,9,9],101)]
        results=[]
        with tempfile.TemporaryDirectory() as d:
            for i,(v,t) in enumerate(fixtures):
                dp=t in exact_dp(v)
                normal=execute("formulas",f"holdout{i}",{"values":v,"target":t},Path(d))
                r24=A.explore(Path(d),f"blind{i}",v,t,[])
                resolved=r24["status"]=="candidato_verificado"
                self.assertEqual(resolved,dp)
                self.assertEqual(normal["status"]=="candidato_verificado",dp)
                results.append([v,t,dp,normal.get("r24_trigger")=="r19_abstention",resolved,r24["arithmetic_evaluations"]])
        print("PURE-ARITHMETIC-HOLDOUT",json.dumps(results,separators=(",",":")))
    def test_http_real(self):
        with tempfile.TemporaryDirectory() as d:
            os.environ["FABRICA_DATA_DIR"]=str(Path(d)/"native")
            from fabrica.server import Handler,LocalServer
            s=LocalServer(("127.0.0.1",0),Handler);w=threading.Thread(target=s.serve_forever,daemon=True);w.start()
            try:
                url=f"http://127.0.0.1:{s.server_address[1]}"
                self.assertIn(b"cainVariations",urllib.request.urlopen(url,timeout=10).read())
                payload={"project":"http-proof","data":{"values":[1,2,3,4],"target":24,"r24_variations":True}}
                r=urllib.request.Request(url+"/api/cain-explore",json.dumps(payload).encode(),{"Content-Type":"application/json","Origin":url})
                a=json.load(urllib.request.urlopen(r,timeout=45))
                self.assertEqual(a["r24"]["status"],"candidato_verificado")
                self.assertFalse(a["native_graph_changed"])
            finally:s.shutdown();s.server_close()
if __name__=="__main__":unittest.main(verbosity=2)

