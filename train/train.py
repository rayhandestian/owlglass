"""python train.py ARCH NAME STEPS [LR] [SEED] [INIT]    env: T threads, EV steps between checks, CROP, AUX, BATCH"""
import sys,time,math,json,os,torch,numpy as np
import nets; from tone import dark; from data import *; from svgnet import clamp,quant; from fastrun import Fused
E=os.environ.get; torch.set_num_threads(int(E('T','2')))
def losses(net,x,y,w,k):
    o,m=net(x,k); keep=(y==1).float(); v=w*(y!=2).float(); d=dark(x); t=x*keep[:,None]+d*(1-keep[:,None])
    e=(o-t).abs().mean(1); m=m[:,0]; aux=((m-keep)**2)
    return (e*v).sum()/v.sum().clamp(min=1),(aux*v).sum()/v.sum().clamp(min=1),o,m,t,v
@torch.no_grad()
def predict(net,f,x,d):
    """x: uint8 H,W,3 -> page after the filter (float 1,3,H,W), mask"""
    X=np.ascontiguousarray(x.transpose(2,0,1)[None],np.float32)/255; h=torch.from_numpy(f.forward(X,d)[f.root]); m=clamp((h*quant(net.head,3).view(1,3,1,1)).sum(1,keepdim=True)+quant(net.hb,3)); X=torch.from_numpy(X)
    return X*m+dark(X)*(1-m),m,X
LUM=torch.tensor([.3,.55,.15]).view(1,3,1,1)
@torch.no_grad()
def evaluate(net,R,every=1):
    if not R: return 'no validation pages',None
    f=Fused(net); A=[]
    for q in R[::every]:
        a=np.array(q.a); o,m,X=predict(net,f,a[...,:3],q.d); Y=torch.from_numpy(a[...,3])[None]; W=torch.from_numpy(a[...,4])[None].float()/255
        keep=(Y==1).float(); v=W*(Y!=2); t=X*keep[:,None]+dark(X)*(1-keep[:,None]); e=((o-t).abs().mean(1)*v).sum()/v.sum().clamp(min=1)
        lum=lambda z:(z*LUM).sum(1); ok=(W>.27)&(Y!=2); pap=ok&(Y==0)&(lum(X)>.6); ph=ok&(Y==1)
        A.append((e.item(),((lum(o)>.35)&pap).sum().item(),pap.sum().item(),(((o-X).abs().amax(1)>.08)&ph).sum().item(),ph.sum().item(),((lum(o)>.5)&(lum(X)<.33)&(Y==1)&(W>.05)).sum().item(),((lum(X)<.33)&(Y==1)&(W>.05)).sum().item()))
    A=np.array(A); return dict(err=round(float(A[:,0].mean())*255,3),glare=round(float(100*A[:,1].sum()/A[:,2].sum()),2),damage=round(float(100*A[:,3].sum()/A[:,4].sum()),2),pale=round(float(100*A[:,5].sum()/max(A[:,6].sum(),1)),2)),A
if __name__=='__main__':
    arch,name,steps=sys.argv[1],sys.argv[2],int(sys.argv[3]); lr=float(sys.argv[4]) if len(sys.argv)>4 else 4e-3; seed=int(sys.argv[5]) if len(sys.argv)>5 else 0
    torch.manual_seed(seed); net=getattr(nets,arch)(); tr=load('train'); te=load('val'); print(len(tr),len(te),'primitives',len(net.primitives()),'params',sum(p.numel() for p in net.parameters()),'bytes',len(net.svg()),flush=True)
    if len(sys.argv)>6: net.load_state_dict(torch.load(sys.argv[6]))
    f=Fused(net); S=Sampler(tr,int(E('CROP','448')),seed); 
    if len(sys.argv)<=6: q=S.batch(6); from init import ddi; ddi(net,q[0],q[3],seed)
    from init import groups; opt=torch.optim.Adam(groups(net,lr),lr=lr,betas=(.9,.99)); t0=time.time(); run=None; ema={k:v.clone() for k,v in net.state_dict().items()}; live=None; PAPER=float(E('PAPER','.8')); aux=float(E('AUX','.15')); bs=int(E('BATCH','2')); ev=int(E('EV','500'))
    for i in range(steps):
        for g in opt.param_groups: g['lr']=g['f']*(lr*min(1,(i+1)/100)*(.5+.5*math.cos(math.pi*i/steps))+1e-5)
        x,y,w,k=S.batch(bs); opt.zero_grad(); l,a=f.step(x.numpy(),y.numpy(),(w.numpy()*255*np.where(y.numpy()==0,PAPER,1)).round().astype(np.uint8),k,aux*(1-.7*i/steps))
        torch.nn.utils.clip_grad_norm_(net.parameters(),.5); opt.step(); d=min(.999,(i+1)/(i+20)); [ema[k].mul_(d).add_(v,alpha=1-d) for k,v in net.state_dict().items()]; run=l if run is None else .995*run+.005*l
        if (i+1)%ev==0:
            live={k:v.clone() for k,v in net.state_dict().items()}; net.load_state_dict(ema); print(i+1,round(run*255,2),evaluate(net,te,max(1,len(te)//30))[0],round(time.time()-t0),flush=True); torch.save(net.state_dict(),f'{name}.pt'); net.load_state_dict(live)
    net.load_state_dict(ema); r,A=evaluate(net,te); print('FINAL',name,r,round(time.time()-t0),flush=True); torch.save(net.state_dict(),f'{name}.pt')
