"""Pages of open-access papers (arXiv), drawn with pdfium; pictures inside are found through the PDF's own objects."""
import sys,subprocess,time,json,os,re,urllib.request,random
ids="1512.03385 1706.03762 2010.11929 1406.2661 2112.10752 2003.08934 1703.06870 1505.04597 2005.14165 1608.06993 1903.02428 2304.02643 1812.04948 2103.00020 1409.1556 1801.04381 2203.02155 1912.04958 2006.11239 2105.05233 1511.06434 1611.07004 1703.10593 2208.12242 1905.11946 2111.06377 2104.14294 1508.06576 1603.08155 2308.04079 1711.10925 2004.10934 astro-ph/9806396 1602.03837 1906.11238 2106.09685 2303.08774 1610.02391 1312.6034 1506.02640 1911.05722 2201.03545 1804.02767 1801.03924 2212.09748 2305.20050 1503.03832 1705.08086 1701.07875 2107.03374".split()
for i in ids:
    f='pdf/'+i.replace('/','_')+'.pdf'
    if os.path.exists(f): continue
    try:
        r=urllib.request.Request('https://arxiv.org/pdf/'+i,headers={'User-Agent':'Mozilla/5.0 (research script; one pass)'}); open(f,'wb').write(urllib.request.urlopen(r,timeout=60).read()); print(i,os.path.getsize(f),flush=True)
    except Exception as e: print('!',i,e,flush=True)
    time.sleep(3)
