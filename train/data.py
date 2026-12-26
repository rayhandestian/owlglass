import glob,numpy as np,torch,hashlib,json,os,io,random
from PIL import Image,ImageDraw,ImageFont
import colorsys
from urllib.parse import urlparse
DATA=os.environ.get('OWL_DATA',os.path.join(os.path.dirname(os.path.abspath(__file__)),'data'))
def site(u):
    p=(urlparse(u).netloc or u).split(':')[0].split('.'); return '.'.join(p[-3:] if len(p)>2 and p[-2] in('co','com','ac','org','go','or','gov','net') and len(p[-1])==2 else p[-2:])
def part(u): h=int(hashlib.md5(site(u).encode()).hexdigest(),16)%100; return 'val' if h<8 else 'test' if h<18 else 'train'
def is_test(u): return part(u)=='test'
PK=os.path.join(DATA,'pack')
class Screen:
    def __init__(s,mm,n,i): s.n,s.i,s.d=n,i,i['dpr']; s.a=mm[i['pos']:i['pos']+i['h']*i['w']*5].reshape(i['h'],i['w'],5)
def load(which='train',limit=None,dpr=None):
    I=json.load(open(PK+'.json')); mm=np.memmap(PK+'.bin',np.uint8,'r'); R=[Screen(mm,n,i) for n,i in I.items() if part(i['url'])==which and (dpr is None or i['dpr'] in dpr)]
    return R[:limit]
FONTS=[f for f in glob.glob('/usr/share/fonts/truetype/**/*.ttf',recursive=True) if any(k in f for k in('Bold','Black','Anton','Bebas','Press','Bungee','Oswald','Archivo','Montserrat','Poppins','Roboto'))]
WORDS='night server world play now join us survival legends network new season the last city live online free music festival games best 2026 store sale open studio club radio north star economy pixel'.split()
def banner(r,photo,w,h):
    """Artwork: a dark strip or tile with bright lettering, as on game sites, forums and shops."""
    k=r.random(); g=lambda lo,hi:np.array(colorsys.hsv_to_rgb(r.random(),r.random()**.6,r.uniform(lo,hi)))*255
    if k<.35 and photo is not None: b=np.asarray(Image.fromarray(photo).resize((w,h),Image.BILINEAR)).astype(np.float32)*r.uniform(.25,.75)
    else:
        a,c=(np.full(3,r.uniform(0,45)) if r.random()<.4 else g(.02,.45)),(g(.02,.6) if k<.6 else None); t=np.linspace(0,1,w)[None,:,None]*np.cos(q:=r.uniform(0,1.57))+np.linspace(0,1,h)[:,None,None]*np.sin(q); b=np.broadcast_to(a if c is None else a*(1-t/1.42)+c*t/1.42,(h,w,3)).astype(np.float32)
    im=Image.fromarray(b.clip(0,255).astype(np.uint8)); D=ImageDraw.Draw(im)
    if r.random()<.3:                                                  # a slanted patch of another colour
        x=r.uniform(.2,.9)*w; e=r.uniform(-.8,.8)*h; f=tuple(int(v) for v in g(.1,1)); D.polygon([(x,0),(x+r.uniform(.05,.5)*w,0),(x+r.uniform(.05,.5)*w+e,h),(x+e,h)],fill=f)
    for _ in range(r.integers(0,4)):
        s=max(8,int(h*r.uniform(.14,.7))); t=' '.join(r.choice(WORDS,r.integers(1,4))); t=t.upper() if r.random()<.6 else t; f=tuple(int(v) for v in (g(.75,1) if r.random()<.5 else np.full(3,r.uniform(200,255))))
        try: D.text((r.uniform(-.05,.8)*w,r.uniform(-.05,.8)*h),t,font=ImageFont.truetype(FONTS[r.integers(len(FONTS))],s),fill=f,stroke_width=int(s*.08) if r.random()<.35 else 0,stroke_fill=tuple(int(v) for v in g(0,.3)))
        except Exception: pass
    return np.asarray(im)
BANNER=float(os.environ.get('BANNER','0'))
class Sampler:
    def __init__(s,R,size=448,seed=0,aug=True):
        s.n,s.r,s.aug=size,np.random.default_rng(seed),aug; s.G={}
        for q in R: s.G.setdefault(q.d,[]).append(q)
        s.ds=sorted(s.G); s.P={}
        for d,L in s.G.items(): k=np.array([q.i['keep'] for q in L]); p=.4+np.minimum(1,4*k*(1-k)+.5*(k>.02)); p=p*np.array([float(os.environ.get('SCAN','1')) if q.n.startswith('scan') else 1. for q in L]); s.P[d]=p/p.sum()
        w=np.array([len(s.G[d]) for d in s.ds],float); w=w/w.sum(); s.pd=w; s.photos={d:[] for d in s.ds}
        for d in s.ds:
            for q in s.G[d]:
                for im in q.i['imgs']:
                    x0,y0,x1,y1=[int(round(v*d)) for v in(im['x'],im['y'],im['x']+im['w'],im['y']+im['h'])]; x0,y0=max(x0,0)+2,max(y0,0)+2; x1,y1=min(x1,q.i['w'])-2,min(y1,q.i['h'])-2
                    if x1-x0<120*d or y1-y0<90*d or (q.a[y0:y1:9,x0:x1:9,3]==1).mean()<.97: continue
                    s.photos[d].append((q,x0,y0,x1,y1))
    def one(s,dd):
        r=s.r; q=s.G[dd][r.choice(len(s.G[dd]),p=s.P[dd])]; d=q.d; x,y,w=q.a[...,:3],q.a[...,3],q.a[...,4]; H,W=y.shape; n=s.n; h=min(n,H); v=min(n,W)
        i=r.integers(0,H-h+1); j=r.integers(0,W-v+1); x,y,w=x[i:i+h,j:j+v],y[i:i+h,j:j+v],w[i:i+h,j:j+v]
        if h<n or v<n: p=((0,n-h),(0,n-v)); x=np.pad(x,(*p,(0,0)),mode='edge'); y=np.pad(y,p,constant_values=2); w=np.pad(w,p)
        if r.random()<.5: x,y,w=x[:,::-1],y[:,::-1],w[:,::-1]
        t=x
        if s.aug and s.photos[d] and r.random()<.22:    # a photograph where there was none, or a page on top of a photograph
            x,y,w=x.copy(),y.copy(),w.copy(); q,a,b,c,e=s.photos[d][r.integers(len(s.photos[d]))]; ph=q.a[b:e,a:c,:3]
            if r.random()<.5 and min(ph.shape[:2])>40:
                k=r.uniform(.5,1.6); ph=np.array(Image.fromarray(ph).resize((max(24,int(ph.shape[1]*k)),max(24,int(ph.shape[0]*k))),Image.BILINEAR if k>1 else Image.BOX))
            hh,ww=min(ph.shape[0],n),min(ph.shape[1],n); i,j=r.integers(0,n-hh+1),r.integers(0,n-ww+1); x[i:i+hh,j:j+ww]=ph[:hh,:ww]; y[i:i+hh,j:j+ww]=1; w[i:i+hh,j:j+ww]=255
        if s.aug and r.random()<BANNER:                 # banners and tiles, one or a column of them
            x,y,w=x.copy(),y.copy(),w.copy(); hh=int(r.uniform(40,120)*d); ww=int(min(n,hh*(1 if r.random()<.3 else r.uniform(3,9)))); j=int(r.integers(-ww//3,max(1,n-ww//2))); i=int(r.integers(-hh//2,n)); gap=int(r.uniform(2,90)*d)
            for _ in range(r.integers(1,5)):
                ph=None
                if s.photos[d]: q,a,b,c,e=s.photos[d][r.integers(len(s.photos[d]))]; ph=np.ascontiguousarray(q.a[b:e,a:c,:3])
                z=banner(r,ph,ww,hh); y0,y1,x0,x1=max(i,0),min(i+hh,n),max(j,0),min(j+ww,n)
                if y1>y0 and x1>x0: x[y0:y1,x0:x1]=z[y0-i:y1-i,x0-j:x1-j]; y[y0:y1,x0:x1]=1; w[y0:y1,x0:x1]=255
                i+=hh+gap
        t=x
        if s.aug:
            if r.random()<.12:                      # a page that went through a lossy picture or a video call
                b=io.BytesIO(); Image.fromarray(np.ascontiguousarray(x)).save(b,'JPEG',quality=int(r.integers(35,95))); x=np.array(Image.open(b)); t=x
            if r.random()<.06:                      # paper: a tint and grain
                tint=1-r.random(3)*np.array([.06,.1,.22]); x=np.clip(x*tint+r.normal(0,r.uniform(0,4),x.shape[:2]+(1,)),0,255).astype(np.uint8); t=x
            if r.random()<.1: x=np.clip((x.astype(np.float32)/255)**r.uniform(.8,1.25)*255,0,255).astype(np.uint8)
        return x,y,w,d
    def batch(s,b):
        dd=s.r.choice(s.ds,p=s.pd); q=[s.one(dd) for _ in range(b)]
        return (torch.from_numpy(np.stack([a[0] for a in q]).copy()).permute(0,3,1,2).float()/255,torch.from_numpy(np.stack([a[1] for a in q]).copy()),torch.from_numpy(np.stack([a[2] for a in q]).copy()).float()/255,float(dd))
