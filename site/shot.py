import sys,http.server,threading,functools
from playwright.sync_api import sync_playwright
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='../docs'); H.log_message=lambda *a:None
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='../docs',**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
def run(fn,browser='chromium',w=1440,h=900,**k):
    with sync_playwright() as p:
        b=getattr(p,browser).launch(); c=b.new_context(viewport={'width':w,'height':h},**k); g=c.new_page(); g.on('console',lambda m:print('console',m.type,m.text[:200]) if m.type in('error','warning') else None); g.on('pageerror',lambda e:print('ERR',e)); g.goto(U); g.wait_for_timeout(1500); fn(g); b.close()
if __name__=='__main__':
    def f(g): g.screenshot(path='/tmp/s1.png')
    run(f)
