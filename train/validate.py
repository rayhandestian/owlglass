"""Validation that a few wrong labels cannot swing: each screen counts for at most 12 levels of 255."""
import sys,numpy as np,torch,nets; from train import *
def rob(net,R):
    r,A=evaluate(net,R); e=A[:,0]*255; g=lambda i:100*np.minimum(A[:,i]/np.maximum(A[:,i+1],1),.25)[A[:,i+1]>5000].mean(); return dict(capped=round(np.minimum(e,12).mean(),3),median=round(float(np.median(e)),3),mean=round(e.mean(),3),glare=round(g(1),2),damage=round(g(3),2))
if __name__=='__main__':
    torch.set_num_threads(int(os.environ.get('T','2'))); R=load('val')
    for a in sys.argv[1:]: arch,pt=a.split(':'); n=getattr(nets,arch)(); n.load_state_dict(torch.load(pt)); print(f'{pt:14s}',rob(n,R),flush=True)
