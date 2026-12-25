from playwright.sync_api import sync_playwright
import base64
o=base64.b64encode(open('src/owl.jpg','rb').read()).decode()
h=f'''<!doctype html><meta charset=utf8><style>@font-face{{font-family:A;src:url(data:font/woff2;base64,{base64.b64encode(open('src/atkinson.woff2','rb').read()).decode()});font-weight:200 800}}
body{{margin:0;width:640px;height:400px;overflow:hidden;background:#fff;font:15px/1.45 A;color:#111;position:relative}}h1{{font-size:25px;line-height:1.15;margin:18px 0 8px 20px;width:290px}}p{{margin:0 0 9px 20px;width:290px}}a{{color:#0b46c4}}
.i{{position:absolute;left:334px;top:18px;width:286px;height:226px;background:url(data:image/jpeg;base64,{o}) 32% 30%/440px}}.b{{position:absolute;left:20px;top:340px;background:#123;color:#fff;padding:9px 16px;border-radius:4px;font-weight:700}}.g{{position:absolute;left:150px;top:340px;background:#ffc400;color:#000;padding:9px 16px;border-radius:4px;font-weight:700}}
.t{{position:absolute;left:334px;top:262px;width:286px;height:118px;background:#eef3f8}}.c{{position:absolute;bottom:14px;width:26px;background:#0b67b2}}</style>
<h1>An owl hunts by ear when the light is gone</h1><p>Its face is a dish. The feathers around the eyes lead the sound to the ears, and in many owls one ear sits higher than the other.</p><p>So a mouse that rustles below arrives at one ear <a href=#>a little louder</a> than at the other, and the owl knows how far down to strike.</p>
<div class=i></div><div class=b>Read on</div><div class=g>Listen</div><div class=t>{''.join(f'<i class=c style="left:{22+k*42}px;height:{v}px"></i>' for k,v in enumerate((28,45,70,88,62,33)))}</div>'''
with sync_playwright() as p: b=p.chromium.launch(); g=b.new_page(viewport={'width':640,'height':400}); g.set_content(h); g.wait_for_timeout(300); g.screenshot(path='src/sample.png'); b.close()
