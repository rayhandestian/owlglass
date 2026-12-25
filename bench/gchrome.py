"""Chrome with its GPU compositor on a software Vulkan driver, driven over CDP."""
import os,subprocess,time,contextlib,socket
@contextlib.contextmanager
def gpu_chrome(p,port=9444,extra=()):
    env={**os.environ,'CHROMIUM_FULL_AS_SHIPPED':'1','VK_ICD_FILENAMES':os.environ.get('LAVAPIPE','/usr/share/vulkan/icd.d/lvp_icd.json')}
    pr=subprocess.Popen(['google-chrome',f'--remote-debugging-port={port}',f'--user-data-dir=/tmp/ud{port}','--no-first-run','--ignore-gpu-blocklist','--enable-gpu-rasterization','--headless=new','--use-angle=vulkan','--enable-gpu','--hide-scrollbars','--disable-gpu-watchdog',*extra,'about:blank'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for _ in range(100):
        try: socket.create_connection(('127.0.0.1',port),.2).close(); break
        except OSError: time.sleep(.1)
    b=p.chromium.connect_over_cdp(f'http://127.0.0.1:{port}')
    try: yield b
    finally: b.close(); pr.terminate(); pr.wait()
