"""Start from random mixtures that are scaled on real pages, so that no channel begins cut off or empty."""
import torch
from svgnet import *
@torch.no_grad()
def ddi(net,x,k,seed=0,s=.3):
    g=torch.Generator().manual_seed(seed)
    def act(n):
        if isinstance(n,Src): return x
        if isinstance(n,Edge): return n(x,k)
        if isinstance(n,CM):
            v=act(n.a)
            if not isinstance(n.a,Edge):
                M=torch.randn(3,3,generator=g); M=torch.linalg.qr(M)[0]*1.; u=torch.einsum('rc,bchw->brhw',M,v); m=u.mean((0,2,3)); d=u.std((0,2,3)).clamp(min=.01); n.M.copy_(M*(s/d)[:,None]); n.b.copy_(.5-s*m/d)
            return torch.floor((torch.einsum('rc,bchw->brhw',n.M,v)+n.b.view(1,3,1,1)).clamp(0,1)*255+.5)/255
        if isinstance(n,Add):
            a,b=act(n.a),act(n.b); w=.75; n.k.copy_(torch.tensor([0.,w,w,.5-w*float(a.mean()+b.mean())])); q=n.k; return (q[1]*a+q[2]*b+q[3]).clamp(0,1)
        kid=act(n.kids[0]); sv=n.a; n.a=_Const(kid)
        try: return n(x,k)
        finally: n.a=sv
    h=act(net.tree); w=torch.randn(3,generator=g); u=(h*w.view(1,3,1,1)).sum(1); net.head.copy_(w*.25/u.std().clamp(min=.01)); net.hb.copy_(.35-.25*u.mean()/u.std().clamp(min=.01)); return h
class _Const(Node):
    def __init__(s,v): super().__init__(); s.v=v
    def forward(s,x,k=1): return s.v
def groups(net,lr):
    """bigger steps for the thresholds on differences, whose size is about 40"""
    E=[];O=[]
    for n in net.modules():
        if isinstance(n,CM): (E if isinstance(n.a,Edge) else O).extend([n.M] if isinstance(n.a,Edge) else [n.M,n.b]); 
        if isinstance(n,CM) and isinstance(n.a,Edge): O.append(n.b)
        if isinstance(n,Add): O.append(n.k)
    O+=[net.head,net.hb]; return [dict(params=O,lr=lr,f=1.),dict(params=E,lr=lr*10,f=10.)]
