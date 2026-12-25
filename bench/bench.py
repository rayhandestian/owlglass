"""Every way of making a page dark, on the same screens of sites that were kept out of training.
python bench.py shard nshards OUT"""
import sys,json,io,os,time,random,re,glob,numpy as np
sys.path[:0]=['../train','../train/data']
from PIL import Image
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from data import is_test
sh,ns,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; os.makedirs(out,exist_ok=True)
GT=open('../train/data/gt.js').read(); DR=open('node_modules/darkreader/darkreader.js').read()
urls=json.load(open('urls.json'))
def shot(pg): return Image.open(io.BytesIO(pg.screenshot(timeout=20000))).convert('RGB')
INV='html{background:#fff!important;filter:invert(1) hue-rotate(180deg)!important}'
RE='img,video,canvas,picture>img,iframe,object,embed,image,[style*="background-image"],[data-gtx]{filter:invert(1) hue-rotate(180deg)!important}'
def css(pg,t): pg.evaluate("t=>{let s=document.getElementById('__m');if(!s){s=document.createElement('style');s.id='__m';document.documentElement.append(s)}s.textContent=t}",t)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--disable-web-security','--disable-features=IsolateOrigins,site-per-process'])
    for i,(n,u) in enumerate(urls):
        if i%ns!=sh or glob.glob(f'{out}/{n}_*.json'): continue
        try:
            c=b.new_context(viewport={'width':1280,'height':800},locale='en-US',bypass_csp=True,color_scheme='light'); c.add_init_script(GT); pg=c.new_page(); pg.set_default_timeout(15000); cd=c.new_cdp_session(pg)
            pg.goto(u,wait_until='domcontentloaded',timeout=25000); pg.wait_for_timeout(2500)
            pg.evaluate('(async()=>{for(let y=0;y<4000;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,90))}scrollTo(0,0)})()'); pg.wait_for_timeout(700); pg.evaluate('window.__gt.freeze()')
            H=pg.evaluate('document.documentElement.scrollHeight'); ys=[0]+([int(random.Random(n).uniform(1,min(4,H/800-1))*800)] if H>1700 else [])
            for k,y in enumerate(ys):
                pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(800); pg.evaluate('window.__gt.clean()'); pg.wait_for_timeout(150); S={}
                S['a']=shot(pg); im=pg.evaluate('window.__gt.list()')
                for t,col in (('w','#fff'),('b','#000')): pg.evaluate(f'window.__gt.flood("{col}")'); pg.wait_for_timeout(120); S[t]=shot(pg)
                pg.evaluate('window.__gt.flood(null)'); pg.wait_for_timeout(120)
                css(pg,INV); pg.wait_for_timeout(120); S['invert']=shot(pg); css(pg,INV+RE); pg.wait_for_timeout(120); S['reinvert']=shot(pg); css(pg,''); pg.wait_for_timeout(80)
                cd.send('Emulation.setAutoDarkModeOverride',{'enabled':True}); pg.wait_for_timeout(500); S['auto']=shot(pg); cd.send('Emulation.setAutoDarkModeOverride',{}); pg.wait_for_timeout(300)
                pg.evaluate(DR+';window.DarkReader=DarkReader;DarkReader.setFetchMethod(window.fetch);DarkReader.enable({})'); pg.wait_for_timeout(2500); S['darkreader']=shot(pg); pg.evaluate('DarkReader.disable()'); pg.wait_for_timeout(300)
                S['a2']=shot(pg); mv=float((np.abs(np.asarray(S['a']).astype(int)-np.asarray(S['a2']))>8).any(-1).mean())
                for t,im_ in S.items():
                    if t!='a2': im_.save(f'{out}/{n}_{k}.{t}.png',compress_level=3)
                json.dump(dict(url=u,imgs=im,moved=mv,dpr=1),open(f'{out}/{n}_{k}.json','w')); print(i,n,k,round(mv,4),flush=True)
        except Exception as e: print('!',n,str(e).split('\n')[0][:100],flush=True)
        try: c.close()
        except Exception: pass
