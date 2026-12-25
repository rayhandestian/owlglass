"""The rule, the script and the bookmark on pages with awkward backgrounds, a strict security policy, or a filter of the same name,
in three browsers. With the glasses on the ground must be dark and the text light. Off again, all must be as before.
python test/ways.py   (from the root of the repository)"""
import io,sys,numpy as np,urllib.parse
from PIL import Image
from playwright.sync_api import sync_playwright
core=open('extension/owlglass.js').read(); rule=open('owlglass.css').read(); mark=urllib.parse.unquote(open('bookmark.txt').read().strip()[11:]); svg=open('owlglass.svg').read()
P={'plain':'<style>body{margin:0}p{margin:20px}</style>','dark body':'<style>body{margin:0;background:#111;color:#eee}</style>','dark root':'<style>html{background:#111;color:#eee}</style>','cream body':'<style>body{background:#fdf6e3}</style>',
 'strict policy':'<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'none\'; require-trusted-types-for \'script\'"><style>body{margin:0}</style>',
 'filter of its own':'<style>body{margin:0}</style>'+svg.replace('<svg ','<svg width="0" height="0" style="position:absolute" ',1)}
bad=0
with sync_playwright() as p:
    for bn in ('chromium','firefox','webkit'):
        b=getattr(p,bn).launch()
        for k,s in P.items():
            for how in ('rule','script','bookmark'):
                if (k,how)==('strict policy','rule'): continue          # such a policy forbids styles too
                c=b.new_context(viewport={'width':500,'height':400},color_scheme='dark'); g=c.new_page(); errors=[]; g.on('pageerror',lambda e:errors.append(str(e)[:120]))
                look=lambda:np.array(Image.open(io.BytesIO(g.screenshot())).convert('RGB')).astype(int); own=lambda:g.evaluate("document.querySelectorAll('#owlglass').length")
                put=lambda extra:(g.unroute('**/*'),g.route('**/*',lambda r:r.fulfill(body=f'<!doctype html><title>t</title>{s}{extra}<p>Hello there, some text to read here</p>',content_type='text/html')),g.goto('http://t.local/'))
                put(''); before,had=look(),own()
                if how=='rule': put(f'<style>{rule}</style>')
                else: g.evaluate(core if how=='script' else mark)
                g.wait_for_timeout(150); on=look(); ground=[on[300,300].max(),on[-5,300].max(),on[5,5].max()]; ok=max(ground)<48 and on[:120].max()>200
                if how!='rule': g.evaluate(core if how=='script' else mark); g.wait_for_timeout(150); ok=ok and np.abs(look()-before).max()<=2 and own()==had
                ok=ok and not errors; bad+=not ok; print('ok  ' if ok else 'FAIL',bn,k,how,'ground',*ground,'text',on[:120].max(),*errors); c.close()
        b.close()
print('all well' if not bad else f'{bad} failed'); sys.exit(bad>0)
