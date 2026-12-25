"""Pictures where the trained network flatly contradicts the label (mostly things CLIP put on the wrong pile) get weight 0."""
import json,sys,os,numpy as np,torch,nets; from train import *; from data import PK,DATA
torch.set_num_threads(2); net=getattr(nets,sys.argv[1])(); net.load_state_dict(torch.load(sys.argv[2])); f=Fused(net)
I=json.load(open(PK+'.json')); mm=np.memmap(PK+'.bin',np.uint8,'r+'); out={}; tot=0; bad=0
for n,i in I.items():
    if part(i['url'])!='train' or n[:4]=='scan' or n[:3]=='syn': continue
    p=f'{DATA}/lab/{n}.json'
    if not os.path.exists(p): continue
    B=[q for q in json.load(open(p))['imgs'] if q['w']*q['h']>4000]
    if not B: continue
    A=mm[i['pos']:i['pos']+i['h']*i['w']*5].reshape(i['h'],i['w'],5); d=i['dpr']; _,m,_=predict(net,f,np.array(A[...,:3]),d); D=np.abs(m[0,0].numpy()-(A[...,3]==1)); W=(A[...,4]>60)&(A[...,3]!=2)
    for q in B:
        x0,y0,x1,y1=[max(0,int(round(v*d))) for v in(q['x'],q['y'],q['x']+q['w'],q['y']+q['h'])]; w=W[y0:y1,x0:x1]
        if w.sum()<2000: continue
        tot+=1; e=float((D[y0:y1,x0:x1]*w).sum()/w.sum())
        if e>.55: A[y0:y1,x0:x1,4]=0; bad+=1; out.setdefault(n,[]).append([x0,y0,x1,y1,round(e,2),q.get('class')])
json.dump(out,open('audit.json','w')); print(tot,'pictures,',bad,'dropped')
