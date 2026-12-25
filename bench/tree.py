"""What a shared step costs in Chrome: a chain, and a graph with skip connections, drawn on the graphics card path."""
import time; from gchrome import gpu_chrome; from playwright.sync_api import sync_playwright
CM='<feColorMatrix values=".9 0 0 0 0 0 .9 0 0 0 0 0 .9 0 0 0 0 0 0 1"/>'
def skips(n): return '<feColorMatrix values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 0 1" result="r0"/>'+''.join(f'<feColorMatrix in="r{i}" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 0 1" result="t{i}"/><feComposite in="t{i}" in2="r{i}" operator="arithmetic" k2=".5" k3=".5" result="r{i+1}"/>' for i in range(n))
with sync_playwright() as p,gpu_chrome(p) as b:
    g=b.new_context(viewport={'width':1280,'height':720}).new_page(); g.set_default_timeout(60000)
    def ms(f):
        g.set_content(f'<!doctype html><svg width=0 height=0 style=position:absolute><filter id=f x=0 y=0 width=1 height=1 color-interpolation-filters=sRGB>{f}</filter></svg><style>html{{background:#fff;filter:url(#f);min-height:100vh}}</style><div id=d style="width:50px;height:50px;background:red"></div>'+'<p>text here for all</p>'*20); g.wait_for_timeout(300); g.screenshot(); t=time.time()
        for k in range(3): g.evaluate(f'd.style.marginLeft="{k*7+3}px"'); g.screenshot()
        return round((time.time()-t)/3*1000)
    print('chain of n colour matrices',{n:ms(CM*n) for n in(1,8,24)}); print('n skip connections',{n:ms(skips(n)) for n in(2,4,6,8,10)})
