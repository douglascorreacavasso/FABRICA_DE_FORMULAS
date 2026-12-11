'use strict';
const assert=require('node:assert/strict');const nav=require('../fabrica/navigation.js');const dl=require('../index.js');
let seed=0x241242;const rand=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n};
const cases=[['Windows NT 10.0','Win32',0,'windows'],['X11; Linux x86_64','Linux x86_64',0,'linux'],['Macintosh; Intel Mac OS X','MacIntel',0,'mac'],['iPhone','iPhone',5,'other'],['Android 15; Linux','Linux',5,'other'],['Macintosh','MacIntel',5,'other'],['CrOS x86_64','Linux',0,'other'],['','',0,'other']];
const work=nav.work;const cmds=[...work,'guide','lesson','return','unknown'];let state={view:'lab',last:'lab'};
let count=0;const cycles=Number(process.argv[2]||100000);
for(let i=0;i<cycles;i++){
 const c=cases[rand(cases.length)];assert.equal(dl.detect(c[0]+` rv:${rand(200)}`,c[1],c[2]),c[3]);count++;
 const owner=`autor-${rand(1000000)}`, repo=`projeto_${rand(1000000)}`;assert.equal(dl.repoFor('',owner+'.github.io','/'+repo+'/index.html'),owner+'/'+repo);count++;
 assert.equal(dl.repoFor('evil/..','evil.test','/x'),'');count++;
 const os=c[3];assert.equal(dl.download(os,owner+'/'+repo,null),'instalacao.html#plataformas');count++;
 const action=cmds[rand(cmds.length)],before=state;state=nav.transition(state,action);assert.equal(state.last,work.includes(action)?action:before.last);count++;
 assert.equal(state.view,action==='return'?before.last:work.includes(action)||['guide','lesson'].includes(action)?action:before.view);count++;
 assert.ok(work.includes(state.last));count++;
 assert.equal(nav.transition({view:'guide',last:work[rand(work.length)]},'lesson').view,'lesson');count++;
}
console.log(JSON.stringify({cycles,checks:count,failures:0,seed:0x241242,coverage:['seleção SO desktop/mobile','URL GitHub Pages','rejeição de repositório inválido','link de instalação','estado navegação','retorno','preservação da área','modos opcionais']}));
