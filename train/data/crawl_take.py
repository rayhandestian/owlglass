import io,json,random,numpy as np
from PIL import Image
rng=random.Random(9)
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
