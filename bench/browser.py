"""Run a filter over a picture in a real browser."""
import io,base64,numpy as np
from PIL import Image
def _uri(a): b=io.BytesIO(); Image.fromarray(a).save(b,'PNG',compress_level=1); return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
def run(pg,svg,a,dpr=1,el='img'):
    H,W=a.shape[:2]; pg.set_viewport_size({'width':round(W/dpr),'height':round(H/dpr)})
    s=svg.replace('<svg ','<svg width="0" height="0" style="position:absolute" ',1)
    pg.set_content(f'<!doctype html><style>body{{margin:0;background:#fff}}img{{display:block;width:{W/dpr}px;height:{H/dpr}px;filter:url(#o)}}</style>{s}<img src="{_uri(a)}">'); pg.wait_for_function('document.images[0].complete'); pg.wait_for_timeout(80)
    return np.array(Image.open(io.BytesIO(pg.screenshot())).convert('RGB'))
