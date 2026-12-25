import glob,json,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
from label import lstar
for f in sorted(glob.glob('scans/*.jpg')):
    try: im=np.array(Image.open(f).convert('RGB'))
    except Exception: continue
    L=lstar(im); bg=nd.maximum_filter(L,31); bg=nd.gaussian_filter(bg,10)
    if (L<40).mean()>.35: continue
    n='scan-'+os.path.basename(f)[:-4].replace('.','_'); lab=(bg<55).astype(np.uint8); wt=np.full(lab.shape,150,np.uint8); wt[(bg>48)&(bg<62)]=20
    np.savez(f'lab/{n}.npz',x=im,y=lab,w=wt,dpr=1,url='scan://'+n+'/'); json.dump(dict(url='scan://'+n.rsplit('_',1)[0]+'/',imgs=[],dpr=1),open(f'lab/{n}.json','w'))
