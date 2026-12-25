"""Pages without a stylesheet: PDF pages and scans from papers and books that were kept out of training.  python score2.py SVG"""
import sys,json,numpy as np; sys.path[:0]=['../train/data','../train']
from playwright.sync_api import sync_playwright
import label as LB,browser; from data import load; from tone import dark; from PIL import Image
svg=open(sys.argv[1]).read().replace('id="owlglass"','id="o"'); R=[q for q in load('test') if q.n[:3]=='pdf' or q.n[:4]=='scan']; O={}
with sync_playwright() as p:
    b=p.chromium.launch(); c={}
    for q in R:
        a=np.array(q.a[...,:3]); y=np.array(q.a[...,3]); w=np.array(q.a[...,4])>70; k='pdf' if q.n[:3]=='pdf' else 'scan'
        if q.d not in c: c[q.d]=b.new_context(device_scale_factor=q.d).new_page()
        inv=np.array(browser.run(c[q.d],'<svg xmlns="http://www.w3.org/2000/svg"><filter id="o"></filter></svg>'.replace('<filter id="o"></filter>','<filter id="o" color-interpolation-filters="sRGB"><feColorMatrix values="-1 0 0 0 1 0 -1 0 0 1 0 0 -1 0 1 0 0 0 1 0"/><feColorMatrix type="hueRotate" values="180"/></filter>'),a,q.d)); owl=browser.run(c[q.d],svg,a,q.d); H,W=min(a.shape[0],owl.shape[0]),min(a.shape[1],owl.shape[1]); a,y,w,inv,owl=(v[:H,:W] for v in(a,y,w,inv,owl)); La=LB.lstar(a); pap=(y==0)&w&(La>70); pic=(y==1)&w&(np.array([[len(q.i['imgs'])>0]]))
        for m,o in (('invert',inv),('owlglass',owl)): Lo=LB.lstar(o); O.setdefault(k,{}).setdefault(m,[]).append([int((pap&(Lo>50)).sum()),int(pap.sum()),int((pic&(np.abs(a.astype(int)-o).max(-1)>20)).sum()),int(pic.sum())])
    b.close()
for k,d in O.items():
    for m,v in d.items(): A=np.array(v,float).sum(0); print(k,len(v),m,'still bright %.2f'%(100*A[0]/A[1]),'pictures harmed %.2f'%(100*A[2]/max(A[3],1)))
json.dump(O,open('results2.json','w'))
