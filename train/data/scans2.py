"""More scanned pages in colour (grain, yellowed paper, uneven light), from the "americana" scans of the Internet Archive"""
import json,urllib.request,urllib.parse,time,random,os
r=random.Random(11); UA={'User-Agent':'owlglass-research/0.1 (one pass, slow)'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
u='https://archive.org/advancedsearch.php?'+urllib.parse.urlencode({'q':'collection:americana AND mediatype:texts AND date:[1880-01-01 TO 1922-12-31] AND (scanningcenter:* )','rows':600,'output':'json','sort[]':'downloads desc'})+'&fl[]=identifier'
L=[x['identifier'] for x in json.loads(get(u))['response']['docs'] if 'birdsthathunt' not in x['identifier']]; r.shuffle(L); print(len(L))
for i in L[:75]:
    for k in r.sample(range(16,150),2):
        try: d=get(f'https://archive.org/download/{i}/page/n{k}_w{r.choice([700,900])}.jpg'); open(f'scans2/{i}_{k}.jpg','wb').write(d)
        except Exception as e: print('!',i,k,str(e)[:60],flush=True); time.sleep(3)
        time.sleep(1.2)
