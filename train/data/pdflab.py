"""PDF pages -> labelled screens, on the ground of a viewer or bare"""
import glob,json,os,random,numpy as np,pypdfium2 as pdfium,pypdfium2.raw as R
from label import *
def pages(clip,out='lab',per=9,seed=5):
    r=random.Random(seed)
    for f in sorted(glob.glob('pdf/*.pdf')):
        n='pdf-'+os.path.basename(f)[:-4]; doc=pdfium.PdfDocument(f); N=len(doc)
        if glob.glob(f'{out}/{n}_*.npz'): continue
        rich=[]
        for i in range(min(N,40)):
            pg=doc[i]; k=sum(1 for o in pg.get_objects(max_depth=1) if o.type==R.FPDF_PAGEOBJ_IMAGE); rich.append((min(k,3)+r.random(),i))
        for _,i in sorted(rich,reverse=True)[:per]:
            pg=doc[i]; top=sum(1 for o in pg.get_objects(max_depth=1) if o.type==R.FPDF_PAGEOBJ_IMAGE); deep=sum(1 for o in pg.get_objects(max_depth=6) if o.type==R.FPDF_PAGEOBJ_IMAGE)
            if deep!=top: continue      # a picture inside a form object: pdfium gives its box in the form's own coordinates
            hd=r.random()<.35; s=r.choice([1.2,1.5,1.75,2.,2.4])*(1.6 if hd else 1); im=np.array(pg.render(scale=s).to_pil().convert('RGB')); H,W=im.shape[:2]
            boxes=[]
            for o in pg.get_objects(max_depth=1):
                if o.type!=R.FPDF_PAGEOBJ_IMAGE: continue
                try: x0,y0,x1,y1=o.get_bounds() if hasattr(o,'get_bounds') else o.get_pos()
                except Exception: continue
                boxes.append(dict(kind='img',x=x0*s,y=H-y1*s,w=(x1-x0)*s,h=(y1-y0)*s,src=''))
            m=r.choice([0,0,30*(2 if hd else 1)]); g=r.choice([(82,86,89),(40,40,40),(230,230,230)]); 
            if m: q=np.empty((H+2*m,W+2*m*3,3),np.uint8); q[:]=g; q[m:m+H,3*m:3*m+W]=im; im=q
            H2,W2=im.shape[:2]; cov=np.zeros((H2,W2),bool); 
            for b in boxes: b['x']+=3*m; b['y']+=m; cov[max(0,round(b['y'])):max(0,round(b['y']+b['h'])),max(0,round(b['x'])):max(0,round(b['x']+b['w']))]=1
            bg=np.full((H2,W2),100.,np.float32)
            if m: bg[:]=lstar(np.array([[g]],np.uint8))[0,0]; bg[m:m+H,3*m:3*m+W]=100
            D=2 if hd else 1
            for b in boxes:
                for k in 'xywh': b[k]/=D
            lab,wt=label(im.astype(np.int16),cov,bg,boxes,D,clip); nm=f'{n}_{i}'
            np.savez(f'{out}/{nm}.npz',x=im,y=lab,w=(wt*255).astype(np.uint8),dpr=D,url='pdf://'+os.path.basename(f)+'/')
            json.dump(dict(url='pdf://'+os.path.basename(f)+'/',imgs=[b for b in boxes if 'class' in b],dpr=D),open(f'{out}/{nm}.json','w'))
        print(n,flush=True)
if __name__=='__main__': pages(Clip())
