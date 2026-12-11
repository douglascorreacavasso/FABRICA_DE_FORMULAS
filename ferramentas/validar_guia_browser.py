import os,sys,subprocess,tempfile,time,json,base64
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
output=root/'relatorios'/'capturas_v242';output.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
 env={**os.environ,'FABRICA_DATA_DIR':tmp}; p=subprocess.Popen([sys.executable,'-m','fabrica.server','--no-browser','--port','18765'],cwd=root,env=env,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
 try:
  assert '18765' in p.stdout.readline()
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']);context=browser.new_context(viewport={'width':1440,'height':960},accept_downloads=True);page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));
   base='http://127.0.0.1:18765'
   def real_api(path,options):
    try:
     body=options.get('body');req=Request(base+path,data=body.encode() if body else None,headers={'Content-Type':'application/json'});r=urlopen(req,timeout=45);return {'status':r.status,'json':json.load(r)}
    except HTTPError as e:return {'status':e.code,'json':json.load(e)}
   page.expose_function('realApi',real_api)
   html=(root/'fabrica/index.html').read_text(encoding='utf-8');css=(root/'fabrica/guide.css').read_text(encoding='utf-8');js=(root/'fabrica/guide.js').read_text(encoding='utf-8');img=base64.b64encode((root/'fabrica/icone.png').read_bytes()).decode();html=html.replace('<script src="/navigation.js"></script>','<script>'+(root/'fabrica/navigation.js').read_text(encoding='utf-8')+'</script>').replace('<link rel="stylesheet" href="/guide.css">','<style>'+css+'</style>').replace('<script src="/guide.js"></script>','<script>'+js+'</script>').replace('src="/icone.png"','src="data:image/png;base64,'+img+'"').replace('<script>\nconst $','<script>\nwindow.fetch=async (path,options={})=>{const r=await realApi(path,options);return {ok:r.status<400,status:r.status,json:async()=>r.json}};Object.defineProperty(window,"localStorage",{configurable:true,value:{getItem:k=>window._testStorage?.[k]??null,setItem:(k,v)=>{(window._testStorage??={})[k]=v}}});\nconst $',1)
   page.set_content(html,wait_until='load'); assert page.locator('.scenario-card').count()==15
   assert page.locator('#lab').is_visible() and not page.locator('#guide').is_visible() and not page.locator('#lesson').is_visible()
   assert page.locator('#quickhelp').is_visible() and page.locator('#lessonmode').is_visible() and not page.locator('#returnwork').is_visible()
   assert page.locator('nav button[data-view="guide"], nav button[data-view="lesson"]').count()==0
   page.screenshot(path=str(output/'inicio.png'),full_page=True)
   # A person can use the actual simulator before opening any learning mode.
   page.locator('nav button[data-view="calc"]').click();page.locator('#expr').fill('3*x+2');page.locator('#rows').fill('[[5]]');page.locator('#evaluate').click();page.wait_for_function("document.querySelector('#calcresult').textContent.includes('17')")
   page.locator('#lessonmode').click();assert page.locator('#lesson').is_visible() and not page.locator('#guide').is_visible();page.locator('#radius').fill('4');assert '50,265' in page.locator('#area').inner_text()
   page.locator('#quickhelp').click();assert page.locator('#guide').is_visible() and not page.locator('#lesson').is_visible()
   page.locator('#returnwork').click();assert page.locator('#calc').is_visible();assert page.locator('#expr').input_value()=='3*x+2';assert '17' in page.locator('#calcresult').inner_text()
   page.locator('nav button[data-view="lab"]').click();original=page.locator('#csv').input_value();page.locator('#csv').fill('x,y\n1,3');page.locator('#target').fill('y');page.locator('#lessonmode').click();page.locator('#returnwork').click();assert page.locator('#csv').input_value()=='x,y\n1,3';assert page.locator('#target').input_value()=='y';page.locator('#csv').fill(original)
   page.locator('#quickhelp').click();assert page.locator('#guide').is_visible();print('OK initial workspace, separate modes and retained input/results',flush=True)
   results=[]
   for id in ['calc','linear','square','compose','equal','challenge','units','badunits','text','graph','image','audio','video','repeat','dynamic']:
    page.locator(f'[data-scenario="{id}"]').click();page.locator('#wizNext').click();page.locator('#wizNext').click();page.get_by_role('button',name='▶ Executar teste agora').click();page.locator('.outcome').wait_for(timeout=30000);status=page.locator('.outcome').inner_text(); print(id,status.splitlines()[0],flush=True);results.append({'id':id,'resultado':status,'passou':page.locator('.outcome.pass').count()==1});
    if id=='linear':
     page.locator('#wizard').scroll_into_view_if_needed();page.screenshot(path=str(output/'guia_resultado.png'))
     page.get_by_role('button',name='Abrir ferramenta com estes dados →').click();assert page.locator('#lab').is_visible();assert page.locator('#csv').input_value().startswith('x,y');page.locator('#quickhelp').click();assert page.locator('#wizard').is_visible()
    page.locator('#wizNext').click();page.get_by_role('button',name='✓ Aprovar' if results[-1]['passou'] else '✕ Reprovar',exact=True).click();page.locator('#testerNotes').fill('Teste automatizado da interface');page.locator('#wizNext').click()
   assert page.locator('#progressText').inner_text()=='15 de 15 avaliados';saved=page.evaluate('window._testStorage');page2=context.new_page();page2.expose_function('realApi',real_api);page2.evaluate('(s)=>window._testStorage=s',saved);page2.set_content(html,wait_until='load');assert page2.locator('#lab').is_visible() and not page2.locator('#guide').is_visible();page2.locator('#quickhelp').click();assert page2.locator('#progressText').inner_text()=='15 de 15 avaliados';page2.close()
   with page.expect_download() as d:page.locator('#guideExport').click()
   f=d.value.path();report=json.loads(f.read_text(encoding='utf-8'));assert report['avaliados']==15;assert all(x['decision']=='aprovado' for x in report['cenarios']); assert all('execution' in x for x in report['cenarios'])
   assert real_api('/api/library',{})['json']==[]
   page.locator('nav button[data-view="lab"]').click();page.locator('#discover').click();page.wait_for_function("document.querySelector('#labstatus').textContent === 'Concluído.'",timeout=30000); assert len(real_api('/api/library',{})['json'])==1;assert page.locator('#formulaSummary').is_visible();assert page.locator('.summary-expression').inner_text();page.evaluate('window.scrollTo(0,0)');page.screenshot(path=str(output/'resultado.png'),full_page=True)
   page.locator('#quickhelp').click();assert page.locator('#guide').is_visible();page.locator('[data-scenario="calc"]').click();page.locator('#wizNext').click();page.get_by_role('button',name='Gerar outra variação do exemplo').click();page.locator('#wizNext').click();page.get_by_role('button',name='▶ Executar teste agora').click();page.locator('.outcome.pass').wait_for();assert '9, 13' in page.locator('.outcome').inner_text();page.locator('#wizClose').click()
   for width,height in [(390,844),(768,1024),(1440,900)]:
    page.set_viewport_size({'width':width,'height':height});page.evaluate('window.scrollTo(0,0)');page.wait_for_timeout(150);assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),f'overflow {width}';
    if width==390:page.screenshot(path=str(output/'guia_celular.png'),full_page=True)
    page.locator('nav button[data-view="lab"]').click();assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),f'workspace overflow {width}';
    if width==390:page.screenshot(path=str(output/'celular.png'),full_page=True)
    page.locator('#quickhelp').click()
   for theme in ['light','neon','dark']:page.locator('#theme').select_option(theme);assert page.locator('html').get_attribute('data-theme')==theme
   assert not errors,errors; browser.close();print('OK browser',flush=True);(root/'relatorios'/'VALIDACAO_GUIA_BROWSER_V242.json').write_text(json.dumps({'cenarios':results,'passaram':sum(r['passou'] for r in results),'total':len(results),'outros':['abertura direta no laboratório','simulador antes de qualquer aula','dois modos separados no topo','retorno à ferramenta com dados e resultado intactos','resumo real de fórmula','progresso restaurado','download JSON','biblioteca sem gravação em teste guiado','descoberta manual salva','variação','responsividade 390/768/1440','3 temas','sem erros JS','transporte de teste via ponte Python para API HTTP real; navegação localhost bloqueada pela política Chromium; armazenamento simulado no harness']},ensure_ascii=False,indent=2))
 finally:p.terminate();p.wait(timeout=10)
