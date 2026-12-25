"""One training step of a network, with every run of per-pixel primitives fused (seg.c). Same numbers as svgnet.py."""
import ctypes,numpy as np,torch,os
from svgnet import *; from svgnet import _L,_l,_f
import tone
_S=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'seg.so'))
vp=ctypes.c_void_p
def ptr(a): return a.ctypes.data_as(vp)
MT=np.array(tone.M,np.float32); BT=np.array(tone.B,np.float32)
class Fused:
    """tree -> list of steps: ('seg',inputs,ops,params) | ('blur',i,s) | ('morph',i,r,neg) | ('edge',dx,dy)"""
    def __init__(s,net):
        s.net=net; s.steps=[]; s.root=s.build(net.tree)
    def build(s,n):
        if isinstance(n,Src): return -1                          # the page
        if isinstance(n,(CM,Add)):
            ins,ops,par=[],[],[]
            def walk(m):
                if isinstance(m,CM): a=walk(m.a); ops.append([0,a,0,s_off(par)]); par.append(m); return len(ops)-1
                if isinstance(m,Add): a=walk(m.a); b=walk(m.b); ops.append([1,a,b,s_off(par)]); par.append(m); return len(ops)-1
                ins.append(s.build(m)); return ~(len(ins)-1)
            def s_off(p): return sum(12 if isinstance(q,CM) else 4 for q in p)
            walk(n); s.steps.append(('seg',ins,np.array(ops,np.int32),par,s_off(par))); return len(s.steps)-1
        if isinstance(n,Blur): i=s.build(n.a); s.steps.append(('blur',i,n.sigma)); return len(s.steps)-1
        if isinstance(n,(Dil,Ero)): i=s.build(n.a); s.steps.append(('morph',i,n.r,int(isinstance(n,Ero)))); return len(s.steps)-1
        if isinstance(n,Edge): s.steps.append(('edge',n.dx,n.dy,n)); return len(s.steps)-1
        raise TypeError(n)
    def pars(s,par): return np.concatenate([np.concatenate([np.round(m.M.detach().numpy().ravel(),3),np.round(m.b.detach().numpy(),3)]) if isinstance(m,CM) else np.round(m.k.detach().numpy(),3) for m in par]).astype(np.float32)
    def forward(s,x,k):
        B,_,H,W=x.shape; n=H*W; V=[]; get=lambda i:x if i<0 else V[i]; dims=(_l(B),_l(H),_l(W))
        for st in s.steps:
            if st[0]=='edge': V.append(np.ascontiguousarray(st[3](torch.from_numpy(x),k).numpy())); continue
            y=np.empty_like(x)
            if st[0]=='seg': I=(vp*16)(*[get(i).ctypes.data for i in st[1]]); q=s.pars(st[3]); _S.seg_f(I,ptr(st[2]),len(st[2]),ptr(q),ptr(y),_l(B),_l(n))
            elif st[0]=='blur': _L.blur_f(ptr(get(st[1])),ptr(y),_f(st[2]*k),*dims,1)
            else: _L.morph_f(ptr(get(st[1])),ptr(y),None,round(st[2]*k),st[3],*dims)
            V.append(y)
        return V
    def needs(s,i): return i>=0 and s.steps[i][0]!='edge'
    def step(s,x,y,w,k,aux):
        """fills .grad and returns (colour error, mask error)"""
        x=np.ascontiguousarray(x,np.float32); B,_,H,W=x.shape; n=H*W; V=s.forward(x,k); G=[None]*len(V); dims=(_l(B),_l(H),_l(W)); net=s.net
        h=V[s.root]; c=np.append(np.round(net.head.detach().numpy(),3),np.round(net.hb.item(),3)).astype(np.float32); gc=np.empty(4,np.float32); res=np.empty(3); g=np.empty_like(h)
        _S.end_fb(ptr(h),ptr(x),ptr(y),ptr(w),ptr(c),ptr(MT),ptr(BT),_f(aux),ptr(g),ptr(gc),ptr(res),_l(B),_l(n)); G[s.root]=g
        def acc(p,v): v=torch.from_numpy(np.array(v,np.float32)); p.grad=v if p.grad is None else p.grad+v
        acc(net.head,gc[:3]); acc(net.hb,gc[3])
        for i in range(len(V)-1,-1,-1):
            st=s.steps[i]; g=G[i]
            if st[0]=='edge' or g is None: continue
            if st[0]=='seg':
                gi=[np.empty_like(x) if s.needs(j) else None for j in st[1]]; I=(vp*16)(*[(x if j<0 else V[j]).ctypes.data for j in st[1]]); J=(vp*16)(*[None if a is None else a.ctypes.data for a in gi]); q=s.pars(st[3]); gq=np.empty_like(q)
                _S.seg_b(I,J,len(st[1]),ptr(st[2]),len(st[2]),ptr(q),ptr(gq),len(q),ptr(g),_l(B),_l(n)); o=0
                for m in st[3]:
                    if isinstance(m,CM): acc(m.M,gq[o:o+9].reshape(3,3)); acc(m.b,gq[o+9:o+12]); o+=12
                    else: acc(m.k,gq[o:o+4]); o+=4
                for j,a in zip(st[1],gi):
                    if a is not None: G[j]=a
            elif s.needs(st[1]):
                a=np.empty_like(x)
                if st[0]=='blur': _L.blur_b(ptr(g),ptr(a),_f(st[2]*k),*dims)
                else: _L.morph_b(ptr(V[st[1]]),ptr(g),ptr(a),round(st[2]*k),st[3],*dims)
                G[st[1]]=a
            G[i]=None; V[i]=None if i!=s.root else V[i]
        return res[0],res[1]
