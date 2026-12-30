import sys,json,os
tpl,data,outdir,preview=sys.argv[1:5]
t=open(tpl).read()
_dd=json.load(open(data))
_op=os.path.join(outdir,'tools','originals-prices.json')
if os.path.exists(_op):
    _o=json.load(open(_op));_dd['OS0']=_o.get('OS',[]);_dd['ORIG0']=_o.get('ORIG',{})
    import hashlib as _h;_dd['OSV']=_h.sha1(json.dumps(_o,sort_keys=True).encode()).hexdigest()[:8]
_tp=os.path.join(outdir,'tools','tour.json')
if os.path.exists(_tp):
    import re as _re,hashlib as _h2
    _t=json.load(open(_tp));_ids={_re.sub(r'[^a-z0-9]+','-',a['k']):a for a in _dd['art']}
    for r in _t['list']:
        if r['new'] and r['id'] not in _ids:
            n=r['new']['n'];w,h=map(int,r['s'].split('x'));q=max(w,h)/min(w,h)
            _dd['art'].append({'k':n.lower().replace(',',''),'n':n,'f':{},'o':True,'os':True,'t':r['new']['t'],'sh':'sq' if q<1.15 else 'rect' if q<1.75 else 'pano','h':None,'img':(r['id'] if os.path.exists(os.path.join(outdir,'art',r['id']+'.webp')) else None),'land':w>h})
            _ids[r['id']]=_dd['art'][-1]
        a=_ids.get(r['id'])
        if a is None:raise SystemExit('tour work not found: '+r['id'])
        a['id']=r['id']
        if r['rename']:a['aka']=a['n'];a['n']=r['rename'];a['k']=a['k']+' '+r['rename'].lower()
    _dd['TOUR0']=[{'id':r['id'],'s':r['s'],'p':r['p'],'d':r['d']} for r in _t['list']];_dd['TOURC']=_t['care']
    _dd['TOURV']=_h2.sha1(json.dumps([r['id'] for r in _t['list']]).encode()).hexdigest()[:8]  # the starred list, not its prices
for _a in _dd['art']:
    _c=(_a.get('f') or {}).get('canvas')
    if _c:
        for _k in list(_c):
            _c[_k].pop('rolled',None)
            if not _c[_k]:del _c[_k]
        if not _c:del _a['f']['canvas']
for _s in _dd['std'].get('canvas',{}).values():_s.pop('rolled',None)
# Prints are priced by size and finish alone, the same for every work, so works the store lists with gaps
# (no canvas, no frames, no Embellished) get the standard set for their shape. 0 = use the standard price.
STDSET={('rect',True):{'canvas':['12x9','18x12','30x20','40x30','48x32','60x40','75x56'],'emb':['40x28','48x32','60x40','67x46','80x60']},
        ('sq',None):{'canvas':['10x10','16x16','20x20','24x24','30x30','32x32','36x36','50x50'],'emb':['36x36','40x40','50x50','55x55','60x60']},
        ('pano',True):{'canvas':['20x10','30x15','40x20','60x30'],'emb':['40x20','60x30','70x35','80x40']}}
def _flip(s):w,h=s.split('x');return h+'x'+w
def _key(s):w,h=map(int,s.split('x'));return f"{min(w,h)}x{max(w,h)}"
_filled=0
try:
    from PIL import Image as _Im
except Exception:_Im=None
for _a in _dd['art']:
    _id=_a.get('id') or __import__('re').sub(r'[^a-z0-9]+','-',_a['k']);_sh=_a.get('sh') or 'rect'
    _land=True
    _ip=os.path.join(outdir,'art',_id+'.webp')
    if _Im and os.path.exists(_ip):
        _w,_h=_Im.open(_ip).size;_land=_w>=_h
    _set=STDSET[(_sh,None)] if _sh=='sq' else STDSET[(_sh,True)]
    for _f in ('canvas','emb'):
        _F=_a['f'].setdefault(_f,{})
        _sizes=_set[_f] if (_sh=='sq' or _land) else [_flip(s) for s in _set[_f]]
        if not _F:
            for _s in _sizes:_F[_s]={}
        for _s,_v in _F.items():
            _std=_dd['std'][_f].get(_key(_s),{})
            for _fr in _std:
                if _fr not in _v and not (_f=='canvas' and _fr=='rolled'):_v[_fr]=0;_filled+=1;_a.setdefault('fl',[]).append(f'{_f}|{_s}|{_fr}')
        for _s in [s for s,v in _F.items() if not v]:del _F[_s]
        if not _F:del _a['f'][_f]
print('standard prices filled',_filled)
_vc={}
for _f in os.listdir(os.path.join(outdir,'views')) if os.path.isdir(os.path.join(outdir,'views')) else []:
    _id,_,_n=_f.rpartition('-');_vc[_id]=max(_vc.get(_id,0),int(_n.split('.')[0])+1)
_dd['VIEWS']=_vc
d=json.dumps(_dd,ensure_ascii=False,separators=(',',':')).replace('</','<'+chr(92)+'/')
body=t.replace('__DATA__',d)
open(preview,'w').write(body.replace('__QR_SRC__','https://cdnjs.cloudflare.com/ajax/libs/qrcode-generator/1.4.4/qrcode.min.js'))
body=body.replace('__QR_SRC__','vendor/qrcode.js')
head='''<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#f6f5f1">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Albert Levi">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="icon" href="icon-192.png">
<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}</style>
</head><body>'''
open(outdir+'/index.html','w').write(head+body+'</body></html>')
json.dump({"name":"Albert Levi · Price Guide","short_name":"Albert Levi","start_url":"./","scope":"./","display":"standalone","background_color":"#ffffff","theme_color":"#f6f5f1","dir":"rtl","lang":"he",
 "icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"any maskable"}]},open(outdir+'/manifest.webmanifest','w'),ensure_ascii=False,indent=1)
import hashlib
ver=hashlib.sha1((head+body).encode()).hexdigest()[:10]
open(outdir+'/sw.js','w').write('''// Offline cache for the price guide. Bump happens automatically: the version is a hash of index.html.
const V='alp-%s';
const CORE=['./','index.html','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png','vendor/qrcode.js','originals.html','logo-mark.webp','logo-wide.webp'].concat(%s);
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V&&k.startsWith('alp-')).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET')return;
  if(u.origin===location.origin){
    // network first for the page (to pick up price updates), cache as fallback offline
    if(e.request.mode==='navigate'){e.respondWith(fetch(e.request.url,{cache:'no-cache'}).then(r=>{const cp=r.clone();caches.open(V).then(c=>c.put(e.request,cp));return r}).catch(()=>caches.match(e.request).then(r=>r||caches.match('index.html'))));return}
    // paintings and room photos are cached the first time they are seen
    e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request).then(n=>{if(n.ok&&/\\/(art|views)\\//.test(u.pathname)){const cp=n.clone();caches.open(V).then(c=>c.put(e.request,cp))}return n})));return}
  if(/fonts\\.(googleapis|gstatic)\\.com$/.test(u.hostname)){
    e.respondWith(caches.open(V+'-fonts').then(c=>c.match(e.request).then(r=>r||fetch(e.request).then(n=>{c.put(e.request,n.clone());return n}))))}
});
'''%(ver,json.dumps(['art-sm/'+f for f in sorted(__import__('os').listdir(outdir+'/art-sm'))])))
print('ok',ver)

# originals form page
import os
arts=json.loads(open(data).read())['art']
orig=[{'id':__import__('re').sub(r'[^a-z0-9]+','-',a['k']),'n':a['n'],'os':a.get('os'),'sh':a.get('sh')} for a in arts if a['o']]
orig.sort(key=lambda a:(a['os'] is False,a['n'].lower()))
ot=open(os.path.join(os.path.dirname(tpl),'tplO.html')).read().replace('__DATA__',json.dumps(orig,ensure_ascii=False).replace('</','<\\/'))
open(outdir+'/originals.html','w').write(head.replace('<link rel="manifest" href="manifest.webmanifest">','')+ot+'</body></html>')
open(os.path.join(os.path.dirname(preview),'originals-preview.html'),'w').write(ot)
print('originals',len(orig))
