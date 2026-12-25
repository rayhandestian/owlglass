"""Differentiable SVG filter primitives, and a compiler from a tree of them to a <filter>.

Every node keeps an image of three 8-bit channels in [0,1], exactly like a browser does between
two primitives, so what is trained is what runs. The graph has to be a TREE whose leaves are the
page: Chrome's GPU path works out a shared node again for every user it has."""
import math,torch,torch.nn as nn,torch.nn.functional as F
import ctypes,os,numpy as np
_L=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fast.so')); _l=ctypes.c_long; _f=ctypes.c_float
def _p(t): return ctypes.c_void_p(t.data_ptr())
def _c(x): return x if x.is_contiguous() else x.contiguous()
class _CM(torch.autograd.Function):
    @staticmethod
    def forward(c,x,M,b):
        x=_c(x); B,_,H,W=x.shape; y=torch.empty_like(x); M=_c(M.detach()); b=_c(b.detach()); _L.cm_f(_p(x),_p(y),_p(M),_p(b),_l(B),_l(H),_l(W)); c.save_for_backward(x,M,b); return y
    @staticmethod
    def backward(c,g):
        x,M,b=c.saved_tensors; g=_c(g); B,_,H,W=x.shape; gx=torch.empty_like(x); gM=torch.empty(3,3); gb=torch.empty(3)
        _L.cm_b(_p(x),_p(g),_p(gx),_p(M),_p(b),_p(gM),_p(gb),_l(B),_l(H),_l(W)); return gx,gM,gb
class _Add(torch.autograd.Function):
    @staticmethod
    def forward(c,a,b,k): a,b,k=_c(a),_c(b),_c(k.detach()); y=torch.empty_like(a); _L.add_f(_p(a),_p(b),_p(y),_p(k),_l(a.numel())); c.save_for_backward(a,b,k); return y
    @staticmethod
    def backward(c,g):
        a,b,k=c.saved_tensors; g=_c(g); ga,gb,gk=torch.empty_like(a),torch.empty_like(a),torch.empty(4); _L.add_b(_p(a),_p(b),_p(g),_p(ga),_p(gb),_p(k),_p(gk),_l(a.numel())); return ga,gb,gk
class _Blur(torch.autograd.Function):
    @staticmethod
    def forward(c,x,s): x=_c(x); B,_,H,W=x.shape; y=torch.empty_like(x); c.s=s; _L.blur_f(_p(x),_p(y),_f(s),_l(B),_l(H),_l(W),1); return y
    @staticmethod
    def backward(c,g): g=_c(g); B,_,H,W=g.shape; y=torch.empty_like(g); _L.blur_b(_p(g),_p(y),_f(c.s),_l(B),_l(H),_l(W)); return y,None
class _Morph(torch.autograd.Function):
    @staticmethod
    def forward(c,x,r,neg): x=_c(x); B,_,H,W=x.shape; y=torch.empty_like(x); c.save_for_backward(x); c.a=(r,neg); _L.morph_f(_p(x),_p(y),None,r,neg,_l(B),_l(H),_l(W)); return y
    @staticmethod
    def backward(c,g): x,=c.saved_tensors; g=_c(g); B,_,H,W=x.shape; y=torch.empty_like(x); _L.morph_b(_p(x),_p(g),_p(y),*c.a,_l(B),_l(H),_l(W)); return y,None,None
class Clamp(torch.autograd.Function):
    @staticmethod
    def forward(c,x): c.save_for_backward((x>=0)&(x<=1)); return torch.floor(x.clamp(0,1)*255+.5)/255
    @staticmethod
    def backward(c,g): m,=c.saved_tensors; return g*torch.where(m,1.,.05)
clamp=Clamp.apply
def quant(x,n): return x+(torch.round(x*10**n)/10**n-x).detach()
class Node(nn.Module):
    kids=()
    def leaves(s): return sum((k.leaves() for k in s.kids),0) if s.kids else 1
    def count(s): return sum(k.count() for k in s.kids)+s.cost
    cost=1
class Src(Node):
    cost=0
    def forward(s,x,k=1): return x
    def emit(s,o): return 'SourceGraphic'
def fmt(v,n=3):
    t=f'{v:.{n}f}'.rstrip('0').rstrip('.') if '.' in f'{v:.{n}f}' else f'{v:.{n}f}'
    t='0' if t in('-0','') else t
    return t.replace('0.','.',1) if t.startswith('0.') else t.replace('-0.','-.',1) if t.startswith('-0.') else t
class CM(Node):
    """feColorMatrix: y = clip(M x + b)"""
    def __init__(s,a,M=None,b=None,noise=.15):
        super().__init__(); s.a=a; s.kids=(a,)
        s.M=nn.Parameter((torch.eye(3) if M is None else torch.tensor(M,dtype=torch.float))+noise*torch.randn(3,3)); s.b=nn.Parameter(torch.zeros(3) if b is None else torch.tensor(b,dtype=torch.float))
    def forward(s,x,k=1):
        return _CM.apply(s.a(x,k),quant(s.M,3),quant(s.b,3))
    def emit(s,o):
        i=s.a.emit(o); M,b=s.M.tolist(),s.b.tolist()
        return o(f'<feColorMatrix{{in}} values="{" ".join(" ".join([*(fmt(v) for v in M[r]),"0",fmt(b[r])]) for r in range(3))} 0 0 0 0 1"/>',i)
class Blur(Node):
    def __init__(s,a,sigma): super().__init__(); s.a=a; s.kids=(a,); s.sigma=sigma
    def forward(s,x,k=1): return _Blur.apply(s.a(x,k),float(s.sigma*k))
    def emit(s,o): return o(f'<feGaussianBlur{{in}} stdDeviation="{fmt(s.sigma)}"/>',s.a.emit(o))
class Dil(Node):
    def __init__(s,a,r): super().__init__(); s.a=a; s.kids=(a,); s.r=r
    def forward(s,x,k=1): return _Morph.apply(s.a(x,k),round(s.r*k),0)
    def emit(s,o): return o(f'<feMorphology{{in}} operator="dilate" radius="{s.r}"/>',s.a.emit(o))
class Ero(Node):
    def __init__(s,a,r): super().__init__(); s.a=a; s.kids=(a,); s.r=r
    def forward(s,x,k=1): return _Morph.apply(s.a(x,k),round(s.r*k),1)
    def emit(s,o): return o(f'<feMorphology{{in}} radius="{s.r}"/>',s.a.emit(o))
class Edge(Node):
    """|x - x moved by (dx,dy)|, of the page itself"""
    cost=2
    def __init__(s,dx,dy): super().__init__(); s.dx,s.dy=dx,dy
    def forward(s,x,k=1):
        dx,dy=round(s.dx*k),round(s.dy*k); H,W=x.shape[-2:]
        p=F.pad(x,(max(dx,0),max(-dx,0),max(dy,0),max(-dy,0)),mode='replicate')
        return (x-p[...,max(-dy,0):max(-dy,0)+H,max(-dx,0):max(-dx,0)+W]).abs()
    def emit(s,o):
        i=o(f'<feOffset{{in}}'+(f' dx="{s.dx}"' if s.dx else '')+(f' dy="{s.dy}"' if s.dy else '')+'/>','SourceGraphic')
        return o('<feBlend{in}{in2} mode="difference"/>',i,'SourceGraphic')
class Add(Node):
    """feComposite arithmetic: y = clip(k1 a b + k2 a + k3 b + k4)"""
    def __init__(s,a,b,k=(0.,1.,1.,0.)): super().__init__(); s.a,s.b=a,b; s.kids=(a,b); s.k=nn.Parameter(torch.tensor(k,dtype=torch.float))
    def forward(s,x,k=1):
        return _Add.apply(s.a(x,k),s.b(x,k),quant(s.k,3))
    def emit(s,o):
        a=s.a.emit(o); b=s.b.emit(o); k=s.k.tolist()
        return o('<feComposite{in}{in2} operator="arithmetic"'+''.join(f' k{i+1}="{fmt(v)}"' for i,v in enumerate(k) if fmt(v)!='0')+'/>',a,b)
class Out:
    """collects primitives; an input that is the primitive just before is left out"""
    def __init__(s): s.p=[]; s.uses={}
    def __call__(s,t,a,b=None):
        def ref(name,r):
            if isinstance(r,int) and r==len(s.p)-1 and name=='in': return ''
            if isinstance(r,int): s.uses[r]=s.uses.get(r,0)+1; assert s.uses[r]==1,'not a tree'; return f' {name}="\x01{r}\x01"'
            return f' {name}="{r}"' if not(name=='in' and not s.p) else ''
        t=t.replace('{in}',ref('in',a)).replace('{in2}',ref('in2',b) if b is not None else ''); s.p.append(t); return len(s.p)-1
    def text(s):
        names={r:(chr(97+i) if i<26 else f'a{i}') for i,r in enumerate(sorted(s.uses))}
        out=[]
        for i,t in enumerate(s.p):
            for r in names: t=t.replace(f'\x01{r}\x01',names[r])
            if i in names: t=t[:-2]+f' result="{names[i]}"/>'
            out.append(t)
        return out
