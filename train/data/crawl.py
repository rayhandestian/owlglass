"""Take labelled screens of public pages: python crawl.py shard nshards"""
import sys,json,time,random,io,os,hashlib,re
import numpy as np
from PIL import Image
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
sh,ns=int(sys.argv[1]),int(sys.argv[2])
urls=sorted(set(open(os.environ.get('SITES','sites.txt')).read().split()))
GT=open('gt.js').read()
rng=random.Random(100+sh)
VP=[(1280,800,1)]*6+[(1440,900,1)]*3+[(1536,864,1.25),(390,844,1),(820,1100,1),(1920,1080,1),(1280,800,1.5)]
def shot(pg): return np.array(Image.open(io.BytesIO(pg.screenshot(timeout=15000))).convert('RGB'))
def take(pg,name,url,meta):
    pg.evaluate('window.__gt.freeze()'); H=pg.evaluate('document.documentElement.scrollHeight'); vh=pg.viewport_size['height']
    ys=[0]
    if H>vh*2: ys.append(int(rng.uniform(.6,min(4,H/vh-1))*vh))
    if H>vh*5: ys.append(int(rng.uniform(4,min(12,H/vh-1))*vh))
    n=0
    for i,y in enumerate(ys):
        pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(900); pg.evaluate('window.__gt.clean()'); pg.wait_for_timeout(150)
        a=shot(pg); imgs=pg.evaluate('window.__gt.list()')
        pg.evaluate('window.__gt.flood("#fff")'); pg.wait_for_timeout(120); w=shot(pg)
        pg.evaluate('window.__gt.flood("#000")'); pg.wait_for_timeout(120); b=shot(pg)
        pg.evaluate('window.__gt.flood(null)'); pg.wait_for_timeout(120); a2=shot(pg)
        moved=float((abs(a.astype(int)-a2)>8).any(-1).mean())
        if a.std()<6 or moved>.02: continue
        nm=f'{name}_{i}'
        for t,im in (('a',a),('w',w),('b',b)): Image.fromarray(im).save(f'raw/{nm}.{t}.png',compress_level=3)
        json.dump(dict(url=url,imgs=imgs,moved=moved,**meta),open(f'raw/{nm}.json','w')); n+=1
    return n
with sync_playwright() as p:
    b=p.chromium.launch(); 
    for i,u in enumerate(urls):
        if i%ns!=sh: continue
        host=urlparse(u).netloc; base=re.sub(r'\W+','-',host)+'_'+hashlib.md5(u.encode()).hexdigest()[:4]
        if any(f.startswith(base) for f in os.listdir('raw')): continue
        w,h,d=rng.choice(VP); t0=time.time(); got=0
        try:
            c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=d,locale='en-US',bypass_csp=True,color_scheme=rng.choice(['light']*5+['dark'])); c.add_init_script(GT); pg=c.new_page(); pg.set_default_timeout(12000)
            for k in range(2):
                try: pg.goto(u,wait_until='domcontentloaded',timeout=20000)
                except Exception as e:
                    if k==0: raise
                pg.wait_for_timeout(2500); pg.evaluate('(async()=>{for(let y=0;y<6000;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,90))}scrollTo(0,0)})()'); pg.wait_for_timeout(700)
                got+=take(pg,f'{base}_{k}',pg.url,dict(w=w,h=h,dpr=d))
                if k==0:   # one page deeper: the longest link text on the same site is usually an article
                    L=pg.evaluate("h=>[...document.querySelectorAll('a[href]')].filter(a=>a.host===h&&a.pathname.length>12&&a.innerText.trim().length>18&&!/login|signin|account|privacy|terms|cookie/i.test(a.href)).map(a=>a.href)",urlparse(pg.url).netloc)
                    L=sorted(set(L)); 
                    if not L: break
                    u=rng.choice(L)
        except Exception as e: print('!',u,str(e).split('\n')[0][:120],flush=True)
        try: c.close()
        except Exception: pass
        print(i,base,got,round(time.time()-t0),flush=True)
