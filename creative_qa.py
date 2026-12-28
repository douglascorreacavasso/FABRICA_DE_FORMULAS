"""Isolated CAIN integration acceptance, runnable from the frozen app."""
import json,os,sys,tempfile,time,traceback
from pathlib import Path

def run(factory,report_path):
    out=Path(report_path)
    try:
        with tempfile.TemporaryDirectory(prefix="cain-factory-qa-") as d:
            base=Path(d)
            if factory=="formulas":
                os.environ["FABRICA_DATA_DIR"]=str(base/"native")
                from fabrica.server import Handler,LocalServer
                import threading,urllib.request
                s=LocalServer(("127.0.0.1",0),Handler)
                worker=threading.Thread(target=s.serve_forever,daemon=True);worker.start()
                try:
                    u="http://127.0.0.1:"+str(s.server_address[1])
                    assert b"cainExplore" in urllib.request.urlopen(u,timeout=15).read()
                    payload={"project":"frozen-proof","data":{"values":[3,3,8,8],"target":24}}
                    req=urllib.request.Request(u+"/api/cain-explore",json.dumps(payload).encode(),{"Content-Type":"application/json","Origin":u})
                    r=json.load(urllib.request.urlopen(req,timeout=45))
                    # Same native HTTP endpoint; independently validate civil exact arithmetic.
                    assert r.get("r24",{}).get("status")=="not_needed"
                    assert not (base/"native"/"cain_r24").exists()
                    def call(values,target,manual=False):
                        q={"project":"r24-frozen-proof","data":{"values":values,"target":target,"r24_variations":manual}}
                        req=urllib.request.Request(u+"/api/cain-explore",json.dumps(q).encode(),{"Content-Type":"application/json","Origin":u})
                        return json.load(urllib.request.urlopen(req,timeout=60))
                    good=call([1,2,3,4],24,True); g=good["r24"]
                    assert good["r24_trigger"]=="manual" and g["status"]=="candidato_verificado" and g["new_receipts"]==5
                    assert g["neural"]["status"]=="cold_start" and g["neural"]["samples"]==5
                    again=call([1,2,3,4],24,True)
                    assert again["r24"]["new_receipts"]==0 and again["r24"]["graph"]==g["graph"]
                    bad=call([1,1,1,1],99999)
                    assert bad["r24_trigger"]=="r19_abstention" and bad["status"]=="abstencao"
                    assert bad["r24"]["negative_shapes"]==5 and bad["r24"]["neural"]["samples"]==10
                    assert not any(v["native_graph_changed"] or v["automatic_promotion"] for v in [good,again,bad])
                    r24_proof={"baseline":r["r24"]["status"],"manual":good["r24_trigger"],"good":g["status"],"negative":bad["status"],"samples":bad["r24"]["neural"]["samples"],"cold_start":g["neural"]["status"],"deduplicated":again["r24"]["new_receipts"]==0,"candidate_count":len(g["candidates"]),"native_graph_unchanged":True,"no_promotion":True}
                finally:s.shutdown();s.server_close()
            else:
                os.environ["LOCALAPPDATA"]=str(base/"local");os.environ["FABRICA_DADOS"]=str(base/"native")
                import tkinter as tk
                old=tk.Toplevel
                class Hidden(old):
                    def __init__(self,*a,**kw):super().__init__(*a,**kw);self.withdraw()
                tk.Toplevel=Hidden
                if factory=="regras":
                    from interface import App
                    from fabrica import Banco
                    root=tk.Tk();root.withdraw();app=App(root,Banco(base/"rules.sqlite"));app.show("analise")
                elif factory=="receitas":
                    from desktop import App
                    root=tk.Tk();root.withdraw();app=App(root)
                    if not hasattr(app,"cain_btn"):app.show_oficina()
                else:
                    from interface import App
                    app=root=App(base/"meta.sqlite");root.withdraw()
                try:
                    root.update_idletasks();app.cain_btn.invoke()
                    w=next(v for v in root.winfo_children() if isinstance(v,Hidden))
                    c=w.cain_controls;c["project"].insert(0,"frozen-proof");c["fill"]();c["run"].invoke()
                    deadline=time.monotonic()+45
                    while "disabled" in c["run"].state() and time.monotonic()<deadline:
                        root.update();time.sleep(.02)
                    r=json.loads(c["output"].get("1.0","end"))
                finally:root.destroy();tk.Toplevel=old
            assert r["status"]=="candidato_verificado" and not r["automatic_promotion"]
            out.write_text(json.dumps({"ok":True,"frozen":bool(getattr(sys,"frozen",False)),"report":r,**({"r24_proof":r24_proof} if factory=="formulas" else {})},ensure_ascii=False,indent=2),encoding="utf8")
        return 0
    except Exception:
        out.write_text(json.dumps({"ok":False,"traceback":traceback.format_exc()},ensure_ascii=False,indent=2),encoding="utf8");return 1
