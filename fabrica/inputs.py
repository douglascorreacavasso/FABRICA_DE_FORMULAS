"""Extração local de características mensuráveis, sem interpretação semântica fictícia."""
import csv,io,json,wave,re,hashlib
import numpy as np

def csv_data(text,target=None):
    reader=csv.DictReader(io.StringIO(text)); cols=reader.fieldnames or []
    if len(cols)<2 or len(set(cols))!=len(cols) or any(not c for c in cols): raise ValueError('CSV precisa de cabeçalho único e ao menos duas colunas.')
    target=target or cols[-1]
    if target not in cols: raise ValueError('Coluna alvo ausente.')
    names=[c for c in cols if c!=target]; X=[]; y=[]
    for i,r in enumerate(reader,1):
        if i>20000:raise ValueError('Limite de 20 mil linhas.')
        if None in r or any(v is None for v in r.values()):raise ValueError(f'Linha {i} incompleta.')
        X.append([float(r[n]) for n in names]); y.append(float(r[target]))
    return X,y,names

def features(name,data):
    if len(data)>20_000_000:raise ValueError('Limite de 20 MB por entrada.')
    ext=name.lower().rsplit('.',1)[-1]; result={}
    if ext in ('txt','md'):
        s=data.decode('utf-8-sig'); words=re.findall(r'\w+',s.lower()); result={'caracteres':len(s),'palavras':len(words),'palavras_distintas':len(set(words)),'linhas':len(s.splitlines())}
    elif ext in ('png','jpg','jpeg','webp','bmp'):
        from PIL import Image
        with Image.open(io.BytesIO(data)) as im:
            if im.width*im.height>20_000_000:raise ValueError('Imagem muito grande.')
            a=np.asarray(im.convert('RGB'),float); result={'largura':im.width,'altura':im.height,'pixels':im.width*im.height,'media_r':float(a[:,:,0].mean()),'media_g':float(a[:,:,1].mean()),'media_b':float(a[:,:,2].mean()),'contraste':float(a.std())}
    elif ext=='wav':
        with wave.open(io.BytesIO(data)) as w:
            n=w.getnframes(); hz=w.getframerate(); ch=w.getnchannels(); width=w.getsampwidth(); raw=w.readframes(n)
        if width not in (1,2,4) or not hz or not ch: raise ValueError('WAV PCM de 8, 16 ou 32 bits exigido.')
        a=np.frombuffer(raw,dtype={1:'u1',2:'<i2',4:'<i4'}[width]).astype(float); a=(a-128)/128 if width==1 else a/(2**(8*width-1)); result={'duracao':n/hz,'taxa_hz':hz,'canais':ch,'rms':float(np.sqrt(np.mean(a*a))) if a.size else 0}
    elif ext=='json':
        g=json.loads(data); nodes=g.get('nodes',[]); edges=g.get('edges',[])
        if not isinstance(nodes,list) or not isinstance(edges,list):raise ValueError('Grafo JSON exige listas nodes e edges.')
        ids=[str(n['id']) if isinstance(n,dict) else str(n) for n in nodes]; ns=set(ids)
        if len(ns)!=len(ids):raise ValueError('Nós duplicados.')
        pairs=[]
        for e in edges:
            a,b=str(e['source']),str(e['target'])
            if a not in ns or b not in ns:raise ValueError('Aresta aponta para nó ausente.')
            pairs.append((a,b))
        result={'nos':len(ns),'arestas':len(pairs),'arestas_distintas':len(set(pairs)),'grau_saida_medio':len(pairs)/len(ns) if ns else 0}
    elif ext in ('mp4','avi','mov','mkv'):
        import cv2,tempfile,os
        fd,p=tempfile.mkstemp(suffix='.'+ext); cap=None
        try:
            with os.fdopen(fd,'wb') as f:f.write(data)
            cap=cv2.VideoCapture(p)
            if not cap.isOpened():raise ValueError('Vídeo não decodificável.')
            fps=cap.get(cv2.CAP_PROP_FPS); count=cap.get(cv2.CAP_PROP_FRAME_COUNT); vals=[]
            for i in range(20):
                if count>0:cap.set(cv2.CAP_PROP_POS_FRAMES,int(i*max(0,count-1)/19))
                ok,frame=cap.read()
                if not ok:break
                vals.append(float(cv2.resize(frame,(64,64)).mean()))
            if not vals:raise ValueError('Nenhum quadro decodificado.')
            result={'fps':float(fps) if np.isfinite(fps) else 0,'quadros_amostrados':len(vals),'brilho_medio':float(np.mean(vals)),'variacao_brilho':float(np.std(vals))}
        finally:
            if cap is not None:cap.release()
            os.unlink(p)
    else:raise ValueError('Formato não suportado.')
    return {'arquivo':name,'sha256':hashlib.sha256(data).hexdigest(),'tipo':ext,'caracteristicas':result,'aviso':'Características observadas; não geram fórmula sem uma variável alvo e amostras comparáveis.'}
