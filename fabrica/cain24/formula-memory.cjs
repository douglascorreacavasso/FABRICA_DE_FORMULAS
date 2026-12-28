"use strict";
const Lab=require("./R17/motores/laboratory"),Grafo=require("./R17/motores/grafo_aprendizado");
const {ReceiverNeural}=require("./receiver-neural-v2.cjs"),{createHash}=require("crypto");
const canonical=x=>Array.isArray(x)?"["+x.map(canonical).join(",")+"]":x!==null&&typeof x==="object"?"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}":JSON.stringify(x);
const digest=x=>createHash("sha256").update(canonical(x)).digest("hex"),must=(x,m)=>{if(!x)throw Error(m)};
let raw="";process.stdin.setEncoding("utf8");process.stdin.on("data",x=>{raw+=x;if(raw.length>4000000)process.exit(2)});
process.stdin.on("end",()=>{try{
 const p=JSON.parse(raw),key="grafo-aprendizado:cain24-formulas",ids=new Set(p.added);must(p.rows.length<=100&&new Set(p.rows.map(r=>r.receipt)).size===p.rows.length,"rows");
 let graph=p.state.graph||null;const storage={getItem:k=>k===key?graph:null,setItem:(k,v)=>{if(k===key)graph=v}};
 const g=new Grafo("cain24-formulas",{tarefa:"pure-arithmetic",armazenamento:storage,maxEventos:1000});
 const prior=g.sugerir("arithmetic",16);
 const map=new Map(p.rows.map(r=>{const d={...r};delete d.receipt;must(digest(d)===r.receipt,"receipt hash");must(r.features.length===8&&r.features.every(x=>Number.isInteger(x)&&x>=0&&x<=1000),"features");return[r.receipt,r]}));
 const verify=e=>{const r=map.get(e.receipt);return !!r&&r.cycle===e.cycle&&r.label===e.y&&canonical(r.features.map(x=>x/1000))===canonical(e.x)};
 const n=new ReceiverNeural(Lab,{receiver:"formulas",project:p.project,features:["value1","value2","value3","value4","target","shape","duplicates","excluded_count"],verify,saved:p.state.neural||null});
 for(const r of p.rows){if(!ids.has(r.receipt))continue;
  g.registrar("arithmetic","shape_"+r.shape,"exact-variant",r.label===1,1,{engine:"24.0.1"},r.receipt);
  n.observe({receiver:n.receiver,project:n.project,schema:n.schema,cycle:r.cycle,x:r.features.map(x=>x/1000),y:r.label,receipt:r.receipt});
 }
 const train=n.train();
 console.log(JSON.stringify({state:{graph,neural:n.export()},stats:g.estatisticas(),ranking_previous:prior,neural:{...train,samples:n.receipts.length,cycles:new Set(n.w.functionalReplay.map(r=>r.cycle)).size,productionScoring:false}}));
}catch(e){console.error(String(e.message));process.exitCode=1}});

