/* Release downloads are enabled only by a matching native CI manifest. */
(function(root){'use strict';
const version='2.4.4';
const files=Object.freeze({windows:'FabricaDeFormulas-Setup-x64.exe',linux:'FabricaDeFormulas-Linux-x64.sh',macIntel:'FabricaDeFormulas-macOS-x64.command',macArm:'FabricaDeFormulas-macOS-arm64.command'});
const bootstrap=Object.freeze({});
function detect(ua='',platform='',touch=0){const u=String(ua).toLowerCase(),p=String(platform).toLowerCase();if(/android|iphone|ipad|ipod|mobile|cros/.test(u)||(p.includes('mac')&&touch>1))return 'other';if(/windows|win32|win64|winnt/.test(u+' '+p))return 'windows';if(/macintosh|macintel|mac os|macos/.test(u+' '+p))return 'mac';if(/linux|x11/.test(u+' '+p))return 'linux';return 'other';}
function repoFor(explicit,host,path){if(/^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(explicit||'')&&!explicit.split('/').some(x=>x==='.'||x==='..'))return explicit;if(!/^[a-z0-9-]+\.github\.io$/i.test(host||''))return '';const project=String(path).split('/').filter(Boolean)[0];if(!project||!/^[-\w.]+$/.test(project)||project==='.'||project==='..')return '';return host.split('.')[0]+'/'+project;}
function verified(m){return !!m&&m.version===version&&m.status==='native-ci-passed'&&/^[a-f0-9]{40}$/.test(m.commit||'')&&Object.values(files).every(f=>/^[a-f0-9]{64}$/.test(m.platforms?.[f]?.sha256||'')&&Number.isSafeInteger(m.platforms[f].bytes)&&m.platforms[f].bytes>0);}
function download(os,repo,manifest){if(!Object.hasOwn(files,os)||!repoFor(repo,'','')||!verified(manifest))return 'instalacao.html#plataformas';return 'https://github.com/'+repo+'/releases/download/v'+version+'/'+files[os];}
const api={detect,repoFor,download,files,bootstrap,verified,version};if(typeof module==='object'){module.exports=api;return;}
const nav=root.navigator, loc=root.location, repo=repoFor(root.FABRICA_REPO,loc.hostname,loc.pathname);const os=detect(nav.userAgent,nav.userAgentData?.platform||nav.platform,nav.maxTouchPoints);
const status=document.getElementById('platform-status');const labels={windows:'Windows',linux:'Linux',macIntel:'macOS Intel',macArm:'macOS Apple Silicon',mac:'macOS',other:'computador'};
for(const e of document.querySelectorAll('[data-repo]'))if(repo)e.href='https://github.com/'+repo;
for(const e of document.querySelectorAll('[data-release]'))e.href=repo?'https://github.com/'+repo+'/releases':'instalacao.html#publicacao';
const links=[...document.querySelectorAll('[data-download]')];function update(m){const ready=verified(m)&&!!repo;for(const e of links){const target=e.dataset.download||os;e.href=download(target,repo,m);e.removeAttribute('download');if(Object.hasOwn(files,target)&&ready){e.removeAttribute('aria-disabled');if(!e.dataset.download)e.textContent='Baixar para '+labels[target];}else{if(Object.hasOwn(files,target))e.setAttribute('aria-disabled','true');if(!e.dataset.download)e.textContent=ready?'Escolher plataforma':'Distribuição em homologação';}}
if(status)status.textContent=ready?'Pacotes aprovados pela matriz de CI. Sistema: '+labels[os]+'.':'Downloads bloqueados: ainda não há evidência da matriz nativa para esta versão.';}
update(null);
// GitHub API avoids attempting to fetch release assets across CORS; CI includes manifest as an asset.
(async()=>{if(!repo)return;try{const res=await fetch('https://api.github.com/repos/'+repo+'/releases/tags/v'+version,{headers:{Accept:'application/vnd.github+json'},cache:'no-store'});if(!res.ok)return;const release=await res.json();if(release.draft||release.prerelease||release.tag_name!=='v'+version)return;const items=Object.values(files);const a=release.assets||[];const manifestAsset=a.find(x=>x.name==='release-manifest.json');if(!manifestAsset||!items.every(f=>a.some(x=>x.name===f&&x.size>0)))return;
// Asset metadata has SHA-256 digests on modern GitHub releases. Only accept when all four are present.
const platforms={};for(const f of items){const x=a.find(y=>y.name===f);platforms[f]={sha256:String(x.digest||'').replace(/^sha256:/,''),bytes:x.size};}
// CI publishes an annotated manifest marker in the release notes, bound to the source commit.
const match=String(release.body||'').match(/FF-NATIVE-CI: ([a-f0-9]{40})/);if(!match)return;update({version,commit:match[1],status:'native-ci-passed',platforms});}catch(_){} })();
})(globalThis);
