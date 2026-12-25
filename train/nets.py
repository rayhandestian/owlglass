import torch,torch.nn as nn
from svgnet import *
from tone import dark,M as TM,B as TB
class Owl(nn.Module):
    """mask tree -> page*m + dark(page)*(1-m)"""
    def __init__(s,tree): super().__init__(); s.tree=tree; s.head=nn.Parameter(torch.tensor([1.,.3,.3])); s.hb=nn.Parameter(torch.tensor(-.3))
    def mask(s,x,k=1):
        h=s.tree(x,k); return clamp((h*quant(s.head,3).view(1,3,1,1)).sum(1,keepdim=True)+quant(s.hb,3))
    def forward(s,x,k=1): m=s.mask(x,k); return x*m+dark(x)*(1-m),m
    def primitives(s):
        o=Out(); i=s.tree.emit(o); h=s.head.tolist()
        i=o('<feColorMatrix{in} values="'+'0 0 0 0 1 '*3+' '.join(fmt(v) for v in h)+f' 0 {fmt(s.hb.item())}"/>',i)
        i=o('<feComposite{in}{in2} operator="in"/>','SourceGraphic',i)
        j=o('<feColorMatrix{in} values="'+' '.join(' '.join([*(fmt(v,4) for v in TM[r]),'0',fmt(TB[r],4)]) for r in range(3))+' 0 0 0 1 0"/>','SourceGraphic')
        o('<feComposite{in}{in2}/>',i,j); return o.text()
    def svg(s,id='o'):
        return f'<svg xmlns="http://www.w3.org/2000/svg"><filter id="{id}" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">'+''.join(s.primitives())+'</filter></svg>'
S=Src
GRAY=[[1.,1,1],[4,4,4],[.4,.4,.4]]
def hi(g): return [[g,g,g],[g/8,g/8,g/8],[g/40,g/40,g/40]]
def cm2(a,n=.12): return CM(CM(a,noise=n),noise=n)

def mix2(a,b,k=(0.,1.,1.,-.3)): return Add(cm2(a),cm2(b),k)

def E1(g,dx=1,dy=1): return CM(Edge(dx,dy),hi(g),noise=0.)

def closing(g,r): return Ero(Dil(E1(g),r),r)

def ground(r): return Dil(cm2(S()),r)          # lightest and darkest value nearby, in one step: a channel can be turned over first

# Layouts are trees: nothing that comes out of a step may be used twice (see MAKING-OF.md).
# WebKit draws no filter with more than 200 child nodes, and line breaks between the tags count as well.
def v8():   # the smallest that worked
    core=Dil(Ero(Dil(E1(40.),1),4),4); c1=Blur(E1(20.,1,0),8); c2=Blur(E1(20.,0,1),32); p1=Blur(cm2(S()),8); p2=Blur(cm2(S()),32)
    a=mix2(mix2(core,c1),mix2(p1,mix2(c2,p2))); a=mix2(Blur(cm2(a),8),closing(40.,3)); h=mix2(a,mix2(E1(30.),S())); return Owl(cm2(h))
def v14():  # v8, plus: is it exactly flat, and what are the lightest and darkest values nearby
    core=Dil(Ero(Dil(E1(40.),1),4),4); c1=Blur(E1(20.,1,0),8); c2=Blur(E1(20.,0,1),32); p1=Blur(cm2(S()),8); p2=Blur(cm2(S()),32)
    a=mix2(mix2(core,c1),mix2(p1,mix2(c2,p2))); a=mix2(a,mix2(Blur(E1(80.,4,4),6),ground(5))); a=mix2(Blur(cm2(a),8),closing(40.,3)); h=mix2(a,mix2(E1(30.),S())); return Owl(cm2(h))
