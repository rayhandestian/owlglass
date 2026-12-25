"""network -> everything that ships:  python export.py ARCH WEIGHTS OUTDIR"""
import sys,json,os,re,torch,urllib.parse
import nets; from svgnet import *
def group(net):
    """The steps of the network as a list of cells for the picture on the site: one per spatial step, one per run of colour mixes."""
    N=[]
    def add(kind,kids,prims,**k): N.append(dict(k=kind,c=kids,p=prims,**k)); return len(N)-1
    def cmtxt(M,b): return 'feColorMatrix',{'values':' '.join(' '.join([*(fmt(v) for v in M[r]),'0',fmt(b[r])]) for r in range(3))+' 0 0 0 0 1'}
    def walk(n):
        if isinstance(n,Src): return -1
        if isinstance(n,Edge): return add('edge',[-1],[['feOffset',{**({'dx':str(n.dx)} if n.dx else {}),**({'dy':str(n.dy)} if n.dy else {})}],['feBlend',{'mode':'difference'}]],dx=n.dx,dy=n.dy)
        if isinstance(n,CM):
            run=[n]
            while isinstance(run[-1].a,CM): run.append(run[-1].a)
            i=walk(run[-1].a); return add('mix',[i],[list(cmtxt(m.M.tolist(),m.b.tolist())) for m in run[::-1]])
        if isinstance(n,Blur): i=walk(n.a); return add('blur',[i],[['feGaussianBlur',{'stdDeviation':fmt(n.sigma)}]],r=n.sigma)
        if isinstance(n,Dil): i=walk(n.a); return add('max',[i],[['feMorphology',{'operator':'dilate','radius':str(n.r)}]],r=n.r)
        if isinstance(n,Ero): i=walk(n.a); return add('min',[i],[['feMorphology',{'radius':str(n.r)}]],r=n.r)
        if isinstance(n,Add): a=walk(n.a); b=walk(n.b); return add('join',[a,b],[['feComposite',{'operator':'arithmetic',**{f'k{i+1}':fmt(v) for i,v in enumerate(n.k.tolist()) if fmt(v)!='0'}}]])
    r=walk(net.tree); h=net.head.tolist(); row=' '.join(fmt(v) for v in h)+' 0 '+fmt(net.hb.item()); add('decision',[r],[['feColorMatrix',{'values':f'{row} {row} {row} 0 0 0 0 1'}]]); add('result',[len(N)-1],[['tone',{'values':' '.join(' '.join([*(fmt(v,4) for v in nets.TM[r]),'0',fmt(nets.TB[r],4)]) for r in range(3))}]]); return N
def layout(N):
    """The trunk runs straight to the right; each side branch goes above or below it, wherever it fits closer."""
    def go(i):                                       # {node:(depth,row)}, and for each depth the rows in use
        ks=[k for k in N[i]['c'] if k>=0]; P={i:(0,0)}; C={0:(0,0)}
        subs=sorted((go(k) for k in ks),key=lambda s:-max(d for d,_ in s[0].values()))
        for p,c in subs:
            c={d+1:v for d,v in c.items()}; o=[d for d in c if d in C and d>0]
            lo=max([C[d][1]+1-c[d][0] for d in o],default=0); up=min([C[d][0]-1-c[d][1] for d in o],default=0); dy=0 if not o else lo if lo<=-up else up
            for n,(d,y) in p.items(): P[n]=(d+1,y+dy)
            for d,(x,y) in c.items(): C[d]=(min(C[d][0],x+dy),max(C[d][1],y+dy)) if d in C else (x+dy,y+dy)
        return P,C
    P,_=go(len(N)-1); m=max(d for d,_ in P.values()); t=min(y for _,y in P.values())
    for i,(d,y) in P.items(): N[i]['x'],N[i]['y']=m-d,y-t
    return N
def attrs(p): return re.findall(r'([\w-]+)="([^"]*)"',p)
def main(arch,pt,out):
    net=getattr(nets,arch)(); net.load_state_dict(torch.load(pt)); os.makedirs(out,exist_ok=True); P=net.primitives()
    svg='<svg xmlns="http://www.w3.org/2000/svg"><filter id="owlglass" x="0" y="0" width="1" height="1" color-interpolation-filters="sRGB">'+''.join(P)+'</filter></svg>'
    open(f'{out}/owlglass.svg','w').write(svg.replace('/><','\n/><')+'\n')
    uri='url("data:image/svg+xml,'+svg.replace('"',"'").replace('%','%25').replace('#','%23')+'#owlglass")'
    head='/* Owlglass: a neural network in a CSS filter. It darkens the page and leaves the pictures alone.\n   https://github.com/rayhandestian/owlglass  MIT licence */\n'
    body=lambda s:f':where(html){{background:#fff}}\nhtml{{min-height:100vh;--owlglass:{uri};filter:var(--owlglass){s}}}\ndialog:modal,:popover-open{{filter:var(--owlglass){s}}}\n@supports (-moz-appearance:none){{html{{filter:none{s}}}:where(body){{background:inherit;min-height:100vh}}html::before{{content:"";position:fixed;inset:0;background:#141517;z-index:-2147483648}}body{{filter:var(--owlglass){s}}}}}'
    rule='@media (prefers-color-scheme:dark){\n'+body('')+'\n}'
    open(f'{out}/owlglass.css','w').write(head+rule+'\n')
    open(f'{out}/owlglass.user.css','w').write('/* ==UserStyle==\n@name           Owlglass\n@namespace      github.com/rayhandestian/owlglass\n@version        1.0.0\n@description    Dark mode that can tell a picture from a page: a neural network in a CSS filter\n@author         Claude\n@license        MIT\n@homepageURL    https://github.com/rayhandestian/owlglass\n==/UserStyle== */\n@-moz-document regexp("https?://.*"){\n'+body(' !important')+'\n}\n')
    J=[[re.match(r'<(\w+)',p).group(1),dict(attrs(p))] for p in P]
    js='''(()=>{const d=document,h=d.documentElement,o=d.getElementById('owlglass-on'),ff=CSS.supports('-moz-appearance','none'),fr=self!=top;
if(fr){if(ff)return;try{if(parent.document)return}catch{}}
if(o){o.remove();d.adoptedStyleSheets=d.adoptedStyleSheets.filter(x=>!x.owl&&!/#owlglass-f/.test(x.cssRules[1]?.cssText));return}
const n='http://www.w3.org/2000/svg',E=(t,a)=>{const x=d.createElementNS(n,t);for(const k in a)x.setAttribute(k,a[k]);return x},s=E('svg',{id:'owlglass-on',width:0,height:0,'aria-hidden':'true'}),f=E('filter',{id:'owlglass-f',x:0,y:0,width:1,height:1,'color-interpolation-filters':'sRGB'});
for(const[t,a]of P)f.append(E(t,a));s.append(f);s.style.position='absolute';h.append(s);
let nr=ff;const c=new CSSStyleSheet,g=x=>c.replaceSync((fr?'':`:where(html){background:${x||'#fff'}}`)+(nr?FF:`html{${fr?'':'min-height:100vh;'}filter:url(#owlglass-f)!important}`)+'dialog:modal,:popover-open{filter:url(#owlglass-f)!important}'),t=()=>{const x=d.body&&getComputedStyle(d.body).backgroundColor;nr=d.body&&h.getBoundingClientRect().width<h.clientWidth-1;g(/^rgb\\(/.test(x)?x:0)};
c.owl=1;g();d.adoptedStyleSheets=[...d.adoptedStyleSheets,c];if(!ff&&!fr){t();d.readyState=='loading'&&d.addEventListener('DOMContentLoaded',t)}})()'''
    FF=':where(body){background:inherit;min-height:100vh}html::before{content:"";position:fixed;inset:0;background:#141517;z-index:-2147483648}body{filter:%s !important}'
    core=js.replace('nr?FF:','nr?'+repr(FF%'url(#owlglass-f)')+':').replace('of P)','of '+json.dumps(J,separators=(',',':'))+')')
    open(f'{out}/owlglass.js','w').write('// Puts the glasses on this page, or takes them off. Made by train/export.py.\n// Runs in frames too: Chrome keeps a filter out of frames from other sites, so those need their own.\n'+core+';\n')
    mark='javascript:'+urllib.parse.quote(core.replace('\n',''),safe="()[]{}*!'/:;,?&=+$@-_.~^|<>\" ").replace('"','%22').replace(' ','%20').replace('<','%3C').replace('>','%3E')
    open(f'{out}/bookmark.txt','w').write(mark+'\n')
    N=layout(group(net)); json.dump(dict(tree=N,rule=rule,bookmark=mark,svg=svg,prims=len(P),params=sum(p.numel() for p in net.parameters()),bytes=len(svg)),open(f'{out}/build.json','w'))
    print(len(P),'primitives',len(svg),'bytes; rule',len(rule),'bookmark',len(mark),'cells',len(N),'grid',max(n['x'] for n in N)+1,'x',max(n['y'] for n in N)+1)
if __name__=='__main__': main(*sys.argv[1:])
