"""Pages with very large type, thick icons and dark boxes, labelled by the same means as real pages"""
import random,glob,os,sys,io,json,colorsys,numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
N=int(sys.argv[1]); MIX=[[2.5,2.5,2,.6,1,2,1.5]] if len(sys.argv)<4 else [json.loads(sys.argv[3])]; r=random.Random(int(sys.argv[2])); GT=open('gt.js').read()
F=[]
for d in sorted(glob.glob('fonts/node_modules/@fontsource/*')):
    n=os.path.basename(d); L=[f for f in glob.glob(d+'/files/*-normal.woff2') if '-latin-' in f and 'ext' not in f] or glob.glob(d+'/files/*-normal.woff2')
    for f in L: F.append((n,f))
fam={}
for n,f in F: fam.setdefault(n,[]).append(f)
W="night light owl glass paper morning river sale new world 2026 50% how to build your first home simple fast free open the of and with from under city summer music design future science weather start here welcome back travel food people data love time work more less one two zero % & ? !".split()
def words(a,b): return ' '.join(r.choice(W) for _ in range(r.randint(a,b)))
def col(l0,l1,s=1): h,l,q=r.random(),r.uniform(l0,l1),r.random()**2*s; return '#%02x%02x%02x'%tuple(round(255*v) for v in colorsys.hls_to_rgb(h,l,q))
def light(): return r.choice(['#fff','#fff','#fff','#fafafa','#f4f4f4',col(.86,.98,.9)])
def dark(): return r.choice(['#000','#000','#111','#1a1a1a','#222',col(.03,.22),col(.1,.35)])
def big(on): 
    c=(dark() if r.random()<.8 else col(.25,.5)) if on=='l' else r.choice(['#fff','#fff',col(.8,.97)]); s=int(40*(260/40)**r.random()); t=words(1,4 if s<120 else 2); t=t.upper() if r.random()<.4 else t.capitalize()
    return f'<div style="font:{r.choice([400,700,900])} {s}px/1.05 \'{r.choice(list(fam))}\';letter-spacing:{r.choice([0,0,0,-.03,.08,.15])}em;color:{c};margin:{r.randint(4,40)}px 0">{t}</div>'
def small(on): return f'<p style="font:{r.randint(12,22)}px/1.5 \'{r.choice(["inter","roboto","merriweather","poppins"])}\';color:{"#222" if on=="l" else "#ddd"};width:{r.randint(240,700)}px">{words(20,70)}</p>'
def btn(on): 
    d=r.random()<.75; b=dark() if d else light(); k=r.randint(2,9); return f'<span style="display:inline-block;margin:8px;background:{b};color:{"#fff" if d else "#111"};font:600 {r.randint(13,24)}px inter;padding:{r.randint(6,24)}px {r.randint(12,60)}px;border-radius:{r.choice([0,4,8,99])}px">{words(1,3)}</span>'
def box(on): b=dark() if r.random()<.7 else light(); return f'<div style="background:{b};width:{r.randint(80,900)}px;height:{r.randint(50,300)}px;border-radius:{r.choice([0,0,12,30])}px;margin:10px 0"></div>'
def icon(on):
    c=dark() if on=='l' else '#fff'; s=r.randint(24,240); w=r.randint(2,5); P=r.choice(['M4 12h16M12 4v16','M4 6h16M4 12h16M4 18h16','M5 5l14 14M19 5L5 19','M12 3a9 9 0 100 18 9 9 0 000-18z','M4 12l5 5L20 6','M3 11l9-8 9 8v10H3z','M12 2l3 7h7l-6 4 2 8-6-5-6 5 2-8-6-4h7z']); fl=r.random()<.4
    return f'<svg width={s} height={s} viewBox="0 0 24 24" fill="{c if fl else "none"}" stroke="{c}" stroke-width="{w}" style="margin:8px"><path d="{P}"/></svg>'
def mid(): return col(.42,.72,.8)
def bar(on):  # a bar across the page, with links and perhaps a button of the other lightness
    b=r.choice([dark(),dark(),mid(),col(.2,.42)]); L=sum(int(b[i:i+2],16) for i in(1,3,5))/3 if len(b)==7 else 0; c='#fff' if L<140 else '#111'; h=r.randint(26,90); it=''.join(f'<span style="margin-right:{r.randint(12,34)}px">{r.choice(W)}</span>' for _ in range(r.randint(2,8)))
    p=f'<span style="background:{"#fff" if c=="#fff" else "#111"};color:{b};border-radius:{r.choice([0,4,6,99])}px;padding:{max(2,(h-34)//2)}px {r.randint(10,24)}px">{r.choice(W)}</span>' if r.random()<.6 else ''
    if r.random()<.45: it+=f'<span style="display:inline-block;vertical-align:top;height:{h}px;line-height:{h}px;margin-right:16px;padding:0 {r.randint(12,30)}px;background:{mid()};color:#fff">{r.choice(W)}</span>'
    if r.random()<.45: q=max(18,h-r.randint(8,26)); p+=f'<span style="display:inline-block;box-sizing:border-box;vertical-align:top;margin:{(h-q)//2}px 12px;height:{q}px;line-height:{q}px;width:{r.randint(120,340)}px;padding:0 12px;background:#fff;color:#777;border-radius:{r.choice([0,4,6,99])}px">Search</span>'
    return f'<div style="background:{b};color:{c};height:{h}px;margin:0 -90px;padding:0 {r.randint(95,190)}px;font:{r.choice([400,600])} {min(h-10,r.randint(12,19))}px/{h}px inter;white-space:nowrap;overflow:hidden">{it}{p}</div>'
def chart(on):
    w=r.randint(10,56); c=[r.choice([dark(),col(.25,.5),mid()]) for _ in range(r.choice([1,1,3]))]; g=r.choice([0,2,r.randint(4,40)])
    if r.random()<.25: return '<div style="margin:16px 0">'+''.join(f'<div style="background:{r.choice(c)};height:{w}px;width:{r.randint(20,700)}px;margin-bottom:{g}px"></div>' for _ in range(r.randint(3,7)))+'</div>'
    return f'<div style="display:inline-flex;align-items:flex-end;gap:{g}px;margin:16px 20px;border-bottom:1px solid #888">'+''.join(f'<div style="background:{r.choice(c)};width:{w}px;height:{r.randint(12,260)}px"></div>' for _ in range(r.randint(3,12)))+'</div>'
def page():
    o=''
    while len(o)<4200:
        k=r.random(); on='l' if k<.72 else 'd'; g=light() if k<.58 else mid() if k<.72 else dark(); on='d' if k>.58 and k<.72 and sum(int(g[i:i+2],16) for i in(1,3,5))<390 else on; o+=f'<section style="overflow:hidden;background:{g};padding:{r.randint(10,60)}px {r.randint(10,90)}px;text-align:{r.choice(["left","left","center"])}">'+''.join(r.choices([big,small,btn,box,icon,bar,chart],*MIX)[0](on) for _ in range(r.randint(2,6)))+'</section>'
    return o
from crawl_take import take
with sync_playwright() as p:
    b=p.chromium.launch(); css=''.join(f"@font-face{{font-family:'{n}';src:url(http://f.local/{f});font-weight:{os.path.basename(f).split('-')[-2]}}}" for n,L in fam.items() for f in L if os.path.basename(f).split('-')[-2] in('400','700','900'))
    for i in range(N):
        d=r.choice([1,1,1,2]); c=b.new_context(viewport={'width':r.choice([1280,1440,900,390]),'height':r.choice([800,900])},device_scale_factor=d); c.add_init_script(GT); g=c.new_page()
        g.route('http://f.local/**',lambda q:q.fulfill(path=q.request.url[15:],headers={'access-control-allow-origin':'*'})); g.route('http://p.local/',lambda q:q.fulfill(body=f'<!doctype html><meta charset=utf8><style>{css}body{{margin:0}}</style>{page()}',content_type='text/html'))
        try: g.goto('http://p.local/'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(250); take(g,f'syn_{sys.argv[2]}_{i}',f'syn://{i}.syn/',dict(w=g.viewport_size['width'],h=g.viewport_size['height'],dpr=d))
        except Exception as e: print('!',i,str(e)[:120])
        c.close()
    b.close()
