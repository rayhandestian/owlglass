"""The script on a live page must give what the filter gives on a photograph of the page, at the edges of the window too.
python test/live.py   (from the root of the repository)"""
import io,sys,numpy as np; sys.path.insert(0,'bench')
from PIL import Image; from playwright.sync_api import sync_playwright; import browser
svg=open('owlglass.svg').read(); js=open('extension/owlglass.js').read()
PAGES={}; bad=[]
PAGES['text first']='<!doctype html><meta charset=utf8><style>body{margin:0;font:18px/1.5 sans-serif;color:#222}.n{background:#052962;color:#fff;height:180px;padding:20px}.b{padding:20px 60px;max-width:900px}</style><div class=b><p>'+'Some words of text to fill the line. '*30+'</p></div><div class=n>Navigation on a dark ground</div>'+('<div class=b><h1>Heading</h1><p>'+'Some words of text to fill the line. '*60+'</p></div>')*3+'<div class=n>Footer</div>'
def S(g,**k): return np.array(Image.open(io.BytesIO(g.screenshot(**k))).convert('RGB')).astype(int)
nav='<div class=n>Navigation on a dark ground <span style="float:right;background:#fff;color:#000;padding:8px 14px;border-radius:8px">Sign up</span></div>'
PAGES['dark bar first']=PAGES['text first'].replace('<div class=b>',nav+'<div class=b>',1)
PAGES['narrow root']=PAGES['dark bar first'].replace('<style>','<style>html{max-width:800px;margin:0 auto;background:#fff}')
def test(bn,js,page,name):
    with sync_playwright() as p:
        b=getattr(p,bn).launch(); g=b.new_page(viewport={'width':1100,'height':700}); g.set_content(page); full=S(g,full_page=True).astype(np.uint8); H=full.shape[0]
        h=b.new_page(); ref=browser.run(h,svg.replace('id="owlglass"','id="o"'),full).astype(int); g.bring_to_front(); g.evaluate(js); g.wait_for_timeout(500)
        for y in (0,150,400,H-700):
            g.evaluate(f'scrollTo(0,{y})'); g.wait_for_timeout(400); a=S(g); d=np.abs(a-ref[y:y+700]).max(-1)>24; e=lambda m:round(100*float(m.mean()),2); bad.append(d.mean()>.01); print(bn,'scroll',y,'different %',e(d),'top 60',e(d[:60]),'bottom 60',e(d[-60:]),'left 60',e(d[:,:60]),'right 60',e(d[:,-60:]),'middle',e(d[60:-60,60:-60]))
        b.close()
for n,pg in PAGES.items():
    for bn in ('chromium','firefox','webkit'):
        print('##',n); test(bn,js,pg,n)
print('all well' if not any(bad) else f'{sum(bad)} of {len(bad)} differ in more than 1% of the pixels'); sys.exit(any(bad))
