"""Scanned pages of old books from the Internet Archive"""
import json,urllib.request,urllib.parse,time,random,os
r=random.Random(3); UA={'User-Agent':'Mozilla/5.0 (research script; one pass)'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
ids=[]
for q in ('english','french','german','japanese'):
    u='https://archive.org/advancedsearch.php?'+urllib.parse.urlencode({'q':f'mediatype:texts AND language:{q} AND date:[1850-01-01 TO 1919-12-31] AND format:"Single Page Processed JP2 ZIP"','fl[]':'identifier','rows':400,'output':'json','sort[]':'downloads desc'})
    try: d=json.loads(get(u))['response']['docs']; L=[x['identifier'] for x in d]; r.shuffle(L); ids+=L[:9]
    except Exception as e: print('!',q,e)
for i in ids:
    for k in r.sample(range(20,120),2):
        f=f'scans/{i}_{k}.jpg'
        try: open(f,'wb').write(get(f'https://archive.org/download/{i}/page/n{k}_w900.jpg')); print(f,os.path.getsize(f),flush=True)
        except Exception as e: print('!',i,k,e,flush=True)
        time.sleep(1.5)
