"""python score.py SHOTS SVG  -> table. The filter runs in Chromium on the untouched screen; the others were photographed on the live page."""
import sys,glob,json,os,numpy as np; sys.path[:0]=['../train/data','../train']
from PIL import Image; from playwright.sync_api import sync_playwright
import label as LB, browser; from relabel import regions,lightness; from scipy import ndimage as nd
D,svg=sys.argv[1],open(sys.argv[2]).read().replace('id="owlglass"','id="o"') if len(sys.argv)>2 else None
def lab(names,cache='labels'):
    os.makedirs(cache,exist_ok=True); clip=None
    for n in names:
        if os.path.exists(f'{cache}/{n}.npz'): continue
        clip=clip or LB.Clip(); J=json.load(open(f'{D}/{n}.json')); a,w,b=(np.array(Image.open(f'{D}/{n}.{t}.png')).astype(np.int16) for t in 'awb'); cov=np.abs(w-b).max(-1)>38
        y,wt=LB.label(a,cov,LB.lstar(w.astype(np.uint8)),J['imgs'],J['dpr'],clip); ph=np.zeros(y.shape,bool); pic=np.zeros(y.shape,bool)
        for i in J['imgs']:
            if 'class' in i: x0,y0=max(0,round(i['x'])),max(0,round(i['y'])); pic[y0:max(0,round(i['y']+i['h'])),x0:max(0,round(i['x']+i['w']))]=1
            if i.get('class')=='photo': x0,y0=max(0,round(i['x'])),max(0,round(i['y'])); ph[y0:round(i['y']+i['h']),x0:round(i['x']+i['w'])]=1
        pic=(pic&cov)|(y==2); L=lightness(w); hole=cov&~pic; L=L[tuple(nd.distance_transform_edt(cov,return_distances=False,return_indices=True))] if hole.any() and not cov.all() else L; y=np.where(pic,y,regions(y==1,pic,1,L)).astype(np.uint8)
        np.savez_compressed(f'{cache}/{n}.npz',y=y,w=wt,ph=ph&cov&(y==1),tx=(np.abs(a-w).max(-1)>40)&~cov)
def tiles(L,k=16): H,W=L.shape[0]//k*k,L.shape[1]//k*k; t=L[:H,:W].reshape(H//k,k,W//k,k).swapaxes(1,2).reshape(H//k,W//k,-1); return np.percentile(t,97,-1)-np.percentile(t,3,-1)
def measure(a,o,Z,base=None):
    y,w,ph=Z['y'],Z['w'],Z['ph']; La,Lo=LB.lstar(a),LB.lstar(o); pap=(y==0)&(w>.5)&(La>70); pic=ph&(w>.5); dk=(y==1)&(La<45); k=16; H,W=y.shape[0]//k*k,y.shape[1]//k*k
    pure=(~Z['ph']&(y!=2))[:H,:W].reshape(H//k,k,W//k,k).all((1,3)); ta=tiles(La); txt=pure&(ta>40)&(Z['tx'][:H,:W].reshape(H//k,k,W//k,k).sum((1,3))>=10); lost=txt&(tiles(Lo)<20)
    return [(pap&(Lo>50)).sum(),pap.sum(),(pic&(np.abs(a.astype(int)-o).max(-1)>20)).sum(),pic.sum(),lost.sum(),txt.sum(),(dk&(Lo>60)).sum(),dk.sum()]
if __name__=='__main__':
    skip=set(open('skip.txt').read().split()) if os.path.exists('skip.txt') else set()
    N=[os.path.basename(f)[:-5] for f in sorted(glob.glob(D+'/*.json'))]; N=[n for n in N if json.load(open(f'{D}/{n}.json'))['moved']<.03 and n not in skip]; lab(N)
    R={}; 
    with sync_playwright() as p:
        b=p.chromium.launch(); g=b.new_page()
        for n in N:
            Z=np.load(f'labels/{n}.npz'); a=np.array(Image.open(f'{D}/{n}.a.png'))
            S={m:np.array(Image.open(f'{D}/{n}.{m}.png')) for m in('invert','reinvert','auto','darkreader')}
            if svg: S['owlglass']=browser.run(g,svg,a); Image.fromarray(S['owlglass']).save(f'{D}/{n}.owl.png',compress_level=3)
            S['nothing']=a
            for m,o in S.items():
                if o.shape!=a.shape: print('size',n,m); continue
                R.setdefault(m,{})[n]=[int(v) for v in measure(a,o,Z)]
        b.close()
    json.dump(R,open('results.json','w'))
    print(len(N),'screens'); print(f'{"":12s} still bright  pictures changed  text lost  turned pale')
    for m,d in R.items(): A=np.array(list(d.values()),float); r=lambda i:100*A[:,i].sum()/A[:,i+1].sum(); mm=lambda i:100*np.nanmean(np.where(A[:,i+1]>2000 if i<4 else A[:,i+1]>20,A[:,i]/np.maximum(A[:,i+1],1),np.nan)); print(f'{m:12s} {r(0):10.2f} {r(2):14.2f} {r(4):12.2f}  {r(6):10.2f}')
