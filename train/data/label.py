"""raw screens -> one array per screen: rgb + label (0 darken, 1 leave, 2 do not care) + weight
python label.py"""
import json,glob,os,sys,numpy as np,torch
from PIL import Image
from scipy import ndimage as nd
from transformers import CLIPModel,CLIPProcessor
torch.set_num_threads(1)
P=dict(photo=['a photograph','a photo of a person','a photo of food','a photo of a landscape','a photo of a product on a white background','a photo of an animal','a photo of a building','an oil painting','a movie poster','a book cover','a screenshot of a 3D video game','a 3D render','digital art','a news photo','a satellite photo'],
 illus=['a cartoon','a flat vector illustration','a comic strip','an anime drawing','a colorful sticker','an app icon'],
 graphic=['a company logo','a black and white icon','a chart with axes','a line graph','a diagram with boxes and arrows','a screenshot of text','a screenshot of a website','a screenshot of source code','a mathematical formula','a table of numbers','a scanned page of text','a line drawing on white paper','a map','an empty white image','a barcode'])
names=[(k,t) for k,v in P.items() for t in v]
def lstar(rgb):
    c=rgb.astype(np.float32)/255; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); Y=c@np.array([.2126,.7152,.0722],np.float32)
    return np.where(Y>.008856,116*np.cbrt(Y)-16,903.3*Y)
class Clip:
    def __init__(s):
        s.m=CLIPModel.from_pretrained('openai/clip-vit-base-patch32').eval(); s.pr=CLIPProcessor.from_pretrained('openai/clip-vit-base-patch32')
        with torch.no_grad(): T=s.m.get_text_features(**s.pr(text=[t for _,t in names],return_tensors='pt',padding=True)); T=getattr(T,'pooler_output',T); s.T=T/T.norm(dim=-1,keepdim=True)
    def __call__(s,ims):
        V=[]
        with torch.no_grad():
            for i in range(0,len(ims),32): v=s.m.get_image_features(**s.pr(images=ims[i:i+32],return_tensors='pt')); v=getattr(v,'pooler_output',v); V.append(v/v.norm(dim=-1,keepdim=True))
            return (100*torch.cat(V)@s.T.T).softmax(-1).numpy()
def label(a,cov,bg,imgs,d,clip):
    """a: the screen, cov: where pictures are, bg: lightness of the ground, imgs: rectangles in CSS px. Returns label, weight."""
    H,W=a.shape[:2]
    lab=np.full((H,W),255,np.uint8); wt=np.ones((H,W),np.float32); boxes=[]
    for im in imgs:
        if im['kind']=='svg': continue
        x0,y0=max(0,round(im['x']*d)),max(0,round(im['y']*d)); x1,y1=min(W,round((im['x']+im['w'])*d)),min(H,round((im['y']+im['h'])*d))
        if x1-x0<4 or y1-y0<4: continue
        c=cov[y0:y1,x0:x1]
        if c.mean()<.05: continue
        boxes.append((im,x0,y0,x1,y1))
    big=[q for q in boxes if q[3]-q[1]>=26*d and q[4]-q[2]>=26*d]
    kinds={}
    if big:
        ims=[Image.fromarray(a[q[2]:q[4],q[1]:q[3]].astype(np.uint8)) for q in big]
        S=clip(ims)
        for q,s in zip(big,S):
            g={k:float(sum(s[i] for i,(kk,_) in enumerate(names) if kk==k)) for k in P}; kinds[id(q[0])]=(max(g,key=g.get),g,names[int(s.argmax())][1])
    for im,x0,y0,x1,y1 in boxes:
        c=cov[y0:y1,x0:x1]; L=lab[y0:y1,x0:x1]; Wt=wt[y0:y1,x0:x1]
        if id(im) not in kinds: L[c]=254; continue           # a small icon counts as text
        k,g,_=kinds[id(im)]; im['class'],im['p']=k,g
        if im['kind']=='iframe': L[c]=2; continue
        A=a[y0:y1,x0:x1]; ring=np.zeros_like(c); r=max(2,round(2*d)); ring[:r]=ring[-r:]=ring[:,:r]=ring[:,-r:]=1
        ring=ring&c if (ring&c).sum()>20 else c
        col=A[ring]; q=(col//6)@np.array([10000,100,1]); u,ct=np.unique(q,return_counts=True); mode=np.median(col[q==u[ct.argmax()]],0); frac=(np.abs(col-mode).max(-1)<=8).mean()
        Lm=float(lstar(mode[None].astype(np.uint8))[0])
        conf=max(g.values())
        if k=='graphic':
            if frac<.35: L[c]=1; Wt[c]=.2                       # a picture CLIP calls a graphic but without a plain ground
            else: L[c]=1 if Lm<62 else 0; Wt[c]=1 if conf>.6 else .4
        else:
            L[c]=1; Wt[c]=(1 if conf>.55 else .5)*(.6 if k=='illus' else 1)
            if frac>.4 and Lm>86:                             # plain light ground around the subject: that part is paper
                near=(np.abs(A-mode).max(-1)<=7)&c; lb,nn=nd.label(near); ids=np.unique(lb[ring&near]); fl=np.isin(lb,ids[ids>0])
                if fl.mean()>.08:
                    L[fl]=0; e=nd.binary_dilation(fl,iterations=round(4*d))&~fl&c; Wt[e]*=.35
                    if k=='illus': Wt[c]*=.7
    # the rest of the page goes by the lightness of the ground under it
    hole=(lab==254)|(cov&(lab==255)); rest=(lab==255)|(lab==254); lab[lab==254]=255
    if hole.any() and not hole.all():
        idx=nd.distance_transform_edt(hole,return_distances=False,return_indices=True); bg=bg[tuple(idx)]
    dk=bg<62; dk=nd.binary_opening(np.pad(dk,8,mode='edge'),np.ones((round(5*d),)*2))[8:-8,8:-8]
    lab[rest]=dk[rest]; amb=rest&(bg>54)&(bg<70); wt[amb]=.15
    stray=cov&rest; wt[stray]*=.3
    return lab,wt
def main(out='lab'):
    os.makedirs(out,exist_ok=True); clip=Clip()
    done=json.load(open('pack.json')) if os.path.exists('pack.json') else {}
    for f in sorted(glob.glob('raw/*.json')):
        n=os.path.basename(f)[:-5]
        if n in done: continue
        if os.path.exists(f'{out}/{n}.npz'): continue
        try:
            J=json.load(open(f)); a,w,b=(np.array(Image.open(f'raw/{n}.{t}.png')).astype(np.int16) for t in 'awb')
            lab,wt=label(a,np.abs(w-b).max(-1)>38,lstar(w.astype(np.uint8)),J['imgs'],J['dpr'],clip)
        except Exception as e: print('!',n,repr(e)); continue
        np.savez(f'{out}/{n}.npz',x=a.astype(np.uint8),y=lab,w=(wt*255).astype(np.uint8),dpr=J['dpr'],url=J['url'])
        J['imgs']=[i for i in J['imgs'] if 'class' in i]; json.dump(J,open(f'{out}/{n}.json','w'))
if __name__=='__main__': main()
