"""The picture at the top of the README, and the card for links"""
import math,io,subprocess
from PIL import Image,ImageDraw,ImageFilter
from shot import run
W,H=1200,740; F=25
def film(g):
    g.add_style_tag(content='.credit{display:none}'); g.mouse.move(2,2)
    day=g.evaluate("[...document.querySelectorAll('#specs')].map(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})[0]"); n=0
    ease=lambda t:t*t*(3-2*t)
    K=[(0,.34,.30),(.6,.34,.30),(2.0,-.06,.52),(2.4,-.06,.52),(3.9,.52,.08),(4.3,.52,.08),(5.4,.115,.235),(6.0,.115,.235)]
    def snap(name=None):
        nonlocal n; b=g.screenshot(type='png'); im=Image.open(io.BytesIO(b)).convert('RGB')
        if name: return im
        im.save(f'/tmp/g/{n:04d}.png',compress_level=1); n+=1; return im
    for f in range(int(6.0*F)):
        t=f/F; i=max(k for k in range(len(K)) if K[k][0]<=t); a,b=K[i],K[min(i+1,len(K)-1)]; u=ease((t-a[0])/max(b[0]-a[0],1e-6)) if b[0]>a[0] else 0
        g.evaluate('([x,y])=>{moved=true;px=x*innerWidth;py=y*innerHeight;draw()}',[a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u]); snap()
    last=snap('last'); bt=g.evaluate("(()=>{const r=document.querySelector('#wear').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
    g.evaluate("document.startViewTransition=undefined;document.querySelector('#wear').click()"); g.wait_for_timeout(900); dark=snap('dark')
    R=math.hypot(max(bt[0],W-bt[0]),max(bt[1],H-bt[1]))
    for f in range(int(.9*F)+1):
        r=R*ease(f/(.9*F)); m=Image.new('L',(W*2,H*2)); ImageDraw.Draw(m).ellipse([2*(bt[0]-r),2*(bt[1]-r),2*(bt[0]+r),2*(bt[1]+r)],fill=255); im=Image.composite(dark,last,m.resize((W,H),Image.BILINEAR)); im.save(f'/tmp/g/{n:04d}.png',compress_level=1); n+=1
    for f in range(int(1.6*F)): dark.save(f'/tmp/g/{n:04d}.png',compress_level=1); n+=1
    print(n)
run(film,w=W,h=H)
subprocess.run('ffmpeg -v error -y -framerate 25 -i /tmp/g/%04d.png -vf scale=960:-1:flags=lanczos -c:v libwebp_anim -lossless 0 -q:v 62 -compression_level 4 -loop 0 ../docs/owlglass.webp',shell=True,check=True)
def card(g): g.screenshot(path='/tmp/card.png')
run(card,w=1200,h=630); Image.open('/tmp/card.png').convert('RGB').save('../docs/card.jpg',quality=88)
