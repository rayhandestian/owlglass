"""The C code against PyTorch: values and gradients.  python check.py"""
import torch,svgnet as s,torch.nn.functional as F,time
torch.manual_seed(1)
x=torch.rand(2,3,70,83); 
# morphology against torch, blur against its transpose, matrices against autograd
for r in (1,2,3,5,9):
    y=s._Morph.apply(x,r,0); z=F.max_pool2d(F.pad(x,(r,)*4,mode='replicate'),2*r+1,1); a=x.clone().requires_grad_(); g=torch.rand(2,3,70,83); s._Morph.apply(a,r,0).backward(g); b=x.clone().requires_grad_(); F.max_pool2d(F.pad(b,(r,)*4,mode='replicate'),2*r+1,1).backward(g); print(r,(y-z).abs().max().item(),(a.grad-b.grad).abs().max().item(), (s._Morph.apply(x,r,1)-(1-F.max_pool2d(F.pad(1-x,(r,)*4,mode='replicate'),2*r+1,1))).abs().max().item())
import ctypes
for sg in (1.,3.,6.,17.,40.):
    f=lambda v,b:(lambda y:(s._L.blur_f(s._p(v),s._p(y),s._f(sg),s._l(2),s._l(70),s._l(83),0),y)[1])(torch.empty_like(v))
    u=torch.rand(2,3,70,83); y=torch.empty_like(u); s._L.blur_b(s._p(u),s._p(y),s._f(sg),s._l(2),s._l(70),s._l(83)); print('blur',sg,(f(x,0)*u).sum().item(),(x*y).sum().item(),f(torch.ones_like(x),0).std().item())
M=torch.randn(3,3); b=torch.randn(3)*.3; 
a1=x.clone().requires_grad_(); M1=M.clone().requires_grad_(); b1=b.clone().requires_grad_(); g=torch.rand_like(x); y1=s._CM.apply(a1,M1,b1); y1.backward(g)
a2=x.clone().requires_grad_(); M2=M.clone().requires_grad_(); b2=b.clone().requires_grad_(); y2=s.clamp(F.conv2d(a2,M2[...,None,None],b2)); y2.backward(g); print('cm',(y1-y2).abs().max().item(),(a1.grad-a2.grad).abs().max().item(),(M1.grad-M2.grad).abs().max().item(),(b1.grad-b2.grad).abs().max().item())
# the fused engine against PyTorch's own gradients
import numpy as np,nets; from fastrun import Fused; from train import losses
net=nets.v14(); f=Fused(net); x=torch.rand(2,3,192,192); x=s._Blur.apply(x,3.); y=(torch.rand(2,192,192)>.5).byte(); w=torch.ones(2,192,192)
l,a,*_=losses(net,x,y,w,1.); (l+.1*a).backward(); g={n:p.grad.clone() for n,p in net.named_parameters()}
for p in net.parameters(): p.grad=None
r=f.step(x.numpy(),y.numpy(),np.full((2,192,192),255,np.uint8),1.,.1); print('losses',(l.item(),a.item()),tuple(map(float,r)),'largest relative difference between gradients',max(((p.grad-g[n]).abs().max()/(g[n].abs().max()+1e-9)).item() for n,p in net.named_parameters()))
