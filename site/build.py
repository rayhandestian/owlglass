"""python build.py BUILD_DIR   (made by train/export.py) -> docs/"""
import json,sys,shutil,os,re,html
B=json.load(open(sys.argv[1]+'/build.json')); S=json.load(open('stats.json')) if os.path.exists('stats.json') else {}
t=open('src/index.html').read(); svg=B['svg'].replace('<svg ','<svg width="0" height="0" style="position:absolute" aria-hidden="true" ',1)
num=open('src/numbers.src.html').read()
for k in('SCREENSN','SITES','HTMLTABLE'): num=num.replace('{{'+k+'}}',str(S.get(k,'?')))
for k,v in dict(NUMBERS=num,SVG=svg,PRIMS=str(B['prims']),PARAMS=str(B['params']),SCREENS=S.get('screens','2,000'),KB=f"{B['bytes']/1000:.1f}".rstrip('0').rstrip('.'),BOOKMARK=html.escape(B['bookmark'],quote=True),TREE=json.dumps(B['tree'],separators=(',',':')),RULE=json.dumps(B['rule']),JS=open('src/page.js').read()).items(): t=t.replace('{{'+k+'}}',v)
assert '{{' not in re.sub(r'\$\{\{','',t) or print('left:',re.findall(r'\{\{\w+\}\}',t))
os.makedirs('../docs',exist_ok=True); open('../docs/index.html','w').write(t)
for f in os.listdir('src'):
    if f.split('.')[-1] in('woff2','jpg','png','mp4','webp'): shutil.copy('src/'+f,'../docs/'+f)
if os.path.isdir('src/pdfjs'): shutil.copytree('src/pdfjs','../docs/pdfjs',dirs_exist_ok=True)   # in the repository it lives in docs/ only
for f in ('owlglass.user.css','owlglass.css','owlglass.svg'): shutil.copy(sys.argv[1]+'/'+f,'../docs/'+f)
print('../docs',sum(os.path.getsize(os.path.join(d,f)) for d,_,F in os.walk('../docs') for f in F),'index',len(t))
