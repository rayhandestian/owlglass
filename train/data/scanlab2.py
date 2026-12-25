import glob,json,os,numpy as np,torch
from PIL import Image
from scipy import ndimage as nd
from label import lstar,Clip,names
torch.set_num_threads(1); clip=Clip(); n=0; keep=[]
for f in sorted(glob.glob('scans2/*.jpg')):
    try: im=Image.open(f).convert('RGB')
    except Exception: continue
    s=clip([im])[0]; pt=s[[t for _,t in names].index('a scanned page of text')]+s[[t for _,t in names].index('a screenshot of text')]; a=np.array(im); L=lstar(a)
    if pt<.75 or (L<45).mean()>.3: continue
    bg=nd.gaussian_filter(nd.maximum_filter(L,31),10); m='scan2-'+os.path.basename(f)[:-4].replace('.','_'); lab=(bg<50).astype(np.uint8); wt=np.full(lab.shape,200,np.uint8); wt[(bg>42)&(bg<60)]=20
    np.savez(f'lab/{m}.npz',x=a,y=lab,w=wt,dpr=1,url='scan2://'+m.rsplit('_',1)[0]+'/'); json.dump(dict(url='scan2://'+m.rsplit('_',1)[0]+'/',imgs=[],dpr=1),open(f'lab/{m}.json','w')); n+=1; keep.append(f)
print(n)
W=Image.new('RGB',(16*115,8*165),'#888')
for i,f in enumerate(keep[:128]): q=Image.open(f).convert('RGB'); q.thumbnail((112,162)); W.paste(q,(i%16*115,i//16*165))
W.save('look.png')
