"""New rule for everything that is not a picture: each pixel goes by the big area it lies in.
A button, a letter or an icon (smaller than about 60 px) follows the ground around it, whatever its own colour."""
import json,os,numpy as np,cv2
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
def _open(m,h,w): return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((h,w),np.uint8),borderType=cv2.BORDER_REPLICATE)>0
def _fits(m,h,w): return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((h,w),np.uint8),borderType=cv2.BORDER_CONSTANT,borderValue=0)>0      # wholly on the screen
def regions(D,pic,d,L=None):
    """D: dark ground (bool), pic: pictures (bool), L: lightness of the ground. A dark area has to be large to stay dark: a panel, or a bar across the page.
    A bright one goes dark as soon as it is thicker than the stroke of a letter, unless it is an island in a dark area: a search box, a button.
    Colours of middling lightness, such as an orange button, count only when they are large, and otherwise follow what is around them."""
    r=lambda v:max(1,round(v*d)); dk=_open(D&~pic,r(60),r(60))|_open(D&~pic,r(24),r(300)); lit=~D&~pic; br=lit if L is None else lit&(L>78); mid=lit&~br; big=_fits(mid,r(90),r(90))|_fits(mid,r(40),r(300)); lt=_open(br,r(36),r(36))|_open(br,r(24),r(72))
    lt|=big; m=r(8); H,W=D.shape; side=lambda A:A.size==0 or A.mean()>.8          # the edge of the screen counts as more of the same
    for what,opposite in ((lt,False),(_open(mid&~big,r(16),r(16)),True)):            # bright things need dark all around, colours only on two opposite sides
        n,c,st,_=cv2.connectedComponentsWithStats(what.astype(np.uint8),connectivity=8)
        for q in range(1,n):
            x,y,w,h=st[q,:4]
            if min(w,h)>=r(70) or max(w,h)>r(600): continue
            near=[D[y:y+h,max(0,x-m):x],D[y:y+h,x+w:x+w+m],D[max(0,y-m):y,x:x+w],D[y+h:y+h+m,x:x+w]]; g=[side(A) for A in near]; some=[A.size>0 for A in near]
            if (all(g) and any(some)) if not opposite else ((g[0] and g[1] and any(some[:2])) or (g[2] and g[3] and any(some[2:]))): me=c[y:y+h,x:x+w]==q; lt[y:y+h,x:x+w][me]=False; dk[y:y+h,x:x+w][me]=True
    if not dk.any() and not lt.any(): return D
    known=dk|lt; i=nd.distance_transform_edt(~known,return_distances=False,return_indices=True); near=dk[tuple(i)]
    n,c=cv2.connectedComponents((~known).astype(np.uint8),connectivity=8)      # a button between two areas goes with one of them, not with both
    k=np.bincount(c.ravel(),minlength=n); s_=np.bincount(c.ravel(),weights=near.ravel(),minlength=n); most=(s_/np.maximum(k,1)>.5)[c]; return np.where(known|((k>200*200*d*d)[c]),near,most)
def lightness(rgb):
    c=rgb.astype(np.float32)/255; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); Y=c@np.array([.2126,.7152,.0722],np.float32); return np.where(Y>.008856,116*np.cbrt(Y)-16,903.3*Y)
def one(q):
    n,i=q; mm=np.memmap('pack.bin',np.uint8,'r+')
    A=mm[i['pos']:i['pos']+i['h']*i['w']*5].reshape(i['h'],i['w'],5); y=np.array(A[...,3]); w=np.array(A[...,4]); d=i['dpr']; pic=np.zeros(y.shape,bool); z=y
    if os.path.exists(f'raw/{n}.w.png'):
        a,b=(np.asarray(Image.open(f'raw/{n}.{t}.png')) for t in 'wb'); cov=np.abs(a.astype(np.int16)-b).max(-1)>38; J=f'lab/{n}.json'; hole=cov.copy()
        for q in (json.load(open(J))['imgs'] if os.path.exists(J) else []):
            x0,y0,x1,y1=[int(round(v*d)) for v in(q['x'],q['y'],q['x']+q['w'],q['y']+q['h'])]; pic[max(0,y0):max(0,y1),max(0,x0):max(0,x1)]=1
        pic=(pic&cov)|(y==2); L=lightness(a); hole&=~pic
        if hole.any() and not cov.all(): L=L[tuple(nd.distance_transform_edt(cov,return_distances=False,return_indices=True))]
        D=_open(L<62,round(5*d),round(5*d)); z=np.where(pic,y,regions(D,pic,d,L)).astype(np.uint8); w[~pic&(w>30)&(w<45)]=150          # grounds of middling lightness count too
    if n[:4]!='scan': e=cv2.dilate(((z==1)!=cv2.erode((z==1).astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)).astype(np.uint8),np.ones((2*round(14*d)+1,)*2,np.uint8))>0; w=np.where(e&~pic,w,(w/2.5).astype(np.uint8))   # borders between light and dark ground weigh more. A scan has none
    A[...,3]=z; A[...,4]=w; open('relabel.log','a').write(f'{n} {(z==1).mean():.6f}\n'); return n,(z!=y).mean()
def finish(I):
    """relabel.log says what is done, so that a run that was cut short can go on: no screen may be weighed twice"""
    for l in (open('relabel.log') if os.path.exists('relabel.log') else []): n,k=l.split(); I[n]['rule'],I[n]['keep']=5,float(k)
    json.dump(I,open('pack.json','w'))
if __name__=='__main__':
    I=json.load(open('pack.json')); finish(I); T=[(n,i) for n,i in I.items() if i.get('rule')!=5]
    with Pool(os.cpu_count()) as p: R=list(p.imap_unordered(one,T,4))
    finish(I); os.remove('relabel.log'); print(len(R),'screens, changed on average',np.mean([c for _,c in R]) if R else 0)
