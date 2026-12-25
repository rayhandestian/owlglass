"""New rule for everything that is not a picture: each pixel goes by the big area it lies in.
A button, a letter or an icon (smaller than about 60 px) follows the ground around it, whatever its own colour."""
import json,os,numpy as np,cv2
from PIL import Image
from scipy import ndimage as nd
def _open(m,h,w): return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((h,w),np.uint8),borderType=cv2.BORDER_REPLICATE)>0
def regions(D,pic,d):
    """D: dark ground (bool), pic: pictures (bool). A dark area has to be large to stay dark: a panel, or a bar across the page.
    A light one goes dark as soon as it is thicker than the stroke of a letter."""
    r=lambda v:max(1,round(v*d)); dk=_open(D&~pic,r(60),r(60))|_open(D&~pic,r(24),r(300)); lt=_open(~D&~pic,r(36),r(36))|_open(~D&~pic,r(24),r(72))
    if not dk.any() and not lt.any(): return D
    known=dk|lt; i=nd.distance_transform_edt(~known,return_distances=False,return_indices=True); near=dk[tuple(i)]
    n,c=cv2.connectedComponents((~known).astype(np.uint8),connectivity=8)      # a button between two areas goes with one of them, not with both
    k=np.bincount(c.ravel(),minlength=n); s=np.bincount(c.ravel(),weights=near.ravel(),minlength=n); most=(s/np.maximum(k,1)>.5)[c]; return np.where(known|((k>200*200*d*d)[c]),near,most)
def lightness(rgb):
    c=rgb.astype(np.float32)/255; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); Y=c@np.array([.2126,.7152,.0722],np.float32); return np.where(Y>.008856,116*np.cbrt(Y)-16,903.3*Y)
if __name__=='__main__':
    I=json.load(open('pack.json')); mm=np.memmap('pack.bin',np.uint8,'r+'); ch=0; done=0
    for n,i in I.items():
        if i.get('rule')==4: continue
        A=mm[i['pos']:i['pos']+i['h']*i['w']*5].reshape(i['h'],i['w'],5); y=np.array(A[...,3]); w=np.array(A[...,4]); d=i['dpr']; pic=np.zeros(y.shape,bool); z=y
        if os.path.exists(f'raw/{n}.w.png'):
            a,b=(np.asarray(Image.open(f'raw/{n}.{t}.png')) for t in 'wb'); cov=np.abs(a.astype(np.int16)-b).max(-1)>38; J=f'lab/{n}.json'; hole=cov.copy()
            for q in (json.load(open(J))['imgs'] if os.path.exists(J) else []):
                x0,y0,x1,y1=[int(round(v*d)) for v in(q['x'],q['y'],q['x']+q['w'],q['y']+q['h'])]; pic[max(0,y0):max(0,y1),max(0,x0):max(0,x1)]=1
            pic=(pic&cov)|(y==2); L=lightness(a); hole&=~pic
            if hole.any() and not cov.all(): L=L[tuple(nd.distance_transform_edt(cov,return_distances=False,return_indices=True))]
            D=_open(L<62,round(5*d),round(5*d)); z=np.where(pic,y,regions(D,pic,d)).astype(np.uint8); w[~pic&(w>30)&(w<45)]=150          # grounds of middling lightness count too
        if n[:4]!='scan': e=cv2.dilate(((z==1)!=cv2.erode((z==1).astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)).astype(np.uint8),np.ones((2*round(14*d)+1,)*2,np.uint8))>0; w=np.where(e&~pic,w,(w/2.5).astype(np.uint8))   # borders between light and dark ground weigh more. A scan has none
        ch+=(z!=y).mean(); A[...,3]=z; A[...,4]=w; i['rule']=4; i['keep']=float((z==1).mean()); done+=1
    json.dump(I,open('pack.json','w')); print(done,'screens, changed on average',ch/max(done,1))
