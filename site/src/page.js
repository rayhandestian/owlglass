const $=(s,e=document)=>e.querySelector(s),$$=(s,e=document)=>[...e.querySelectorAll(s)];
// ---- the glasses
const chart=$('#chart'),cut=$('#cut'),specs=$('#specs'),night=$('#day').cloneNode(true);
night.id='night';night.className='scene night';for(const e of $$('[id]',night))e.removeAttribute('id');cut.append(night);
let R=0,G=0,px=0,py=0,moved=false;
function draw(){
 const W=chart.clientWidth,H=$('#day').clientHeight;R=Math.max(62,Math.min(W*.115,H*.2));G=R*.5;
 const w=4*R+G,s=Math.max(8,R*.085),k='#ffc400';
 if(!moved){const img=$('#day img'),b=img.offsetLeft;px=b-w/2+R*.06;py=H*.18}
 px=Math.max(-R,Math.min(W-w+R,px));py=Math.max(-R*.5,Math.min(H-2*R+R*.5,py));
 const c=(x)=>`M${x-R},${R}a${R},${R} 0 1,0 ${2*R},0a${R},${R} 0 1,0 ${-2*R},0z`;
 cut.style.clipPath=`path("${c(px+R).replace(/M([\d.-]+),([\d.-]+)/,(_,a,b)=>`M${a},${+b+py}`)}${c(px+3*R+G).replace(/M([\d.-]+),([\d.-]+)/,(_,a,b)=>`M${a},${+b+py}`)}")`;
 const m=R*.35;cut.style.height=H+'px';specs.setAttribute('width',w+2*m);specs.setAttribute('height',2*R+2*m);specs.setAttribute('viewBox',`${-m} ${-m} ${w+2*m} ${2*R+2*m}`);specs.style.transform=`translate(${px-m}px,${py-m}px)`;
 specs.innerHTML=`<rect width="${w}" height="${2*R}" fill="transparent"/><g fill="none" stroke-linecap="round"><g stroke="#000" stroke-width="${s+4}"><circle cx="${R}" cy="${R}" r="${R}"/><circle cx="${3*R+G}" cy="${R}" r="${R}"/><path d="M${2*R-1},${R*.86}q${G/2+1},${-R*.34} ${G+2},0M${.06*R},${.66*R}l${-.3*R},${-.12*R}M${w-.06*R},${.66*R}l${.3*R},${-.12*R}"/></g><g stroke="${k}" stroke-width="${s}"><circle cx="${R}" cy="${R}" r="${R}"/><circle cx="${3*R+G}" cy="${R}" r="${R}"/><path d="M${2*R-1},${R*.86}q${G/2+1},${-R*.34} ${G+2},0M${.06*R},${.66*R}l${-.3*R},${-.12*R}M${w-.06*R},${.66*R}l${.3*R},${-.12*R}"/></g></g>`;
 specs.setAttribute('aria-valuenow',Math.round(100*(px+w/2)/W));
}
let grab=null;
specs.addEventListener('pointerdown',e=>{grab=[e.clientX-px,e.clientY-py];specs.setPointerCapture(e.pointerId);e.preventDefault();specs.focus({preventScroll:true})});
specs.addEventListener('pointermove',e=>{if(!grab)return;moved=true;px=e.clientX-grab[0];py=e.clientY-grab[1];draw()});
for(const t of['pointerup','pointercancel'])specs.addEventListener(t,()=>grab=null);
specs.addEventListener('keydown',e=>{const d={ArrowLeft:[-24,0],ArrowRight:[24,0],ArrowUp:[0,-24],ArrowDown:[0,24]}[e.key];if(!d)return;e.preventDefault();moved=true;px+=d[0];py+=d[1];draw()});
addEventListener('resize',draw);draw();document.fonts.ready.then(draw);
// ---- wearing them. On other pages this is one filter on the root; here every block has its own, so that the pictures of the
// network further down are left alone. Chromium filters what is on the screen, on the graphics card. Firefox does it on the processor.
// Safari works the whole length out at once, so there only the first screen goes dark, and moving pictures stand still in both.
const gecko=CSS.supports('-moz-appearance','none'),el=gecko?document.body:document.documentElement,root=document.documentElement,wear=$('#wear');let on=false;
const quick=!!navigator.userAgentData||!!window.chrome,safari=!quick&&!gecko;
wear.onclick=()=>{
 const go=()=>{on=!on;root.classList.toggle('worn',on&&!safari);chart.classList.toggle('dim',on&&safari);cut.style.display=on&&!safari?'none':'';specs.style.display=on?'none':'';if(safari&&on)cut.style.clipPath='none';else draw();
  for(const w of $$('.wipe')){const i=$('input',w);if(!safari&&on){w.was=i.value;i.value=0}else if(w.was)i.value=w.was;i.oninput()}
  wear.textContent=on?'Take them off':'Put them on'};
 const r=wear.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2;
 if(safari||!document.startViewTransition||matchMedia('(prefers-reduced-motion:reduce)').matches)return go();
 document.startViewTransition(go).ready.then(()=>root.animate({clipPath:[`circle(0 at ${x}px ${y}px)`,`circle(${Math.hypot(Math.max(x,innerWidth-x),Math.max(y,innerHeight-y))}px at ${x}px ${y}px)`]},{duration:700,easing:'ease-in-out',pseudoElement:'::view-transition-new(root)'})).catch(()=>{});
};
// ---- before and after
for(const w of $$('.wipe')){
 const m=w.firstElementChild,c=m.cloneNode(true),n=document.createElement('div'),i=document.createElement('input');n.className='n';n.setAttribute('aria-hidden','true');c.removeAttribute('alt');c.removeAttribute('aria-label');n.append(c);w.append(n);
 i.type='range';i.min=0;i.max=100;i.step=.1;i.value=parseFloat(w.style.getPropertyValue('--at'));i.setAttribute('aria-label','How much of the picture to show dark');i.oninput=()=>w.style.setProperty('--at',i.value+'%');w.append(i);
 w.addEventListener('pointermove',e=>{if(e.pointerType==='mouse'){const r=w.getBoundingClientRect();i.value=100*(e.clientX-r.left)/r.width;i.oninput()}});
 if(m.tagName==='VIDEO'){const still=!quick||matchMedia('(prefers-reduced-motion:reduce)').matches;if(still)m.currentTime=c.currentTime=5;new IntersectionObserver(([e])=>{for(const v of[m,c])e.isIntersecting&&!still?v.play().catch(()=>{}):v.pause()}).observe(w);setInterval(()=>{if(!m.paused&&Math.abs(m.currentTime-c.currentTime)>.05)c.currentTime=m.currentTime},700)}
}
// ---- your own file
const file=$('#file'),drop=$('#drop'),mine=$('#mine');let old;
async function pdf(f,to){                       // the pages are drawn here by pdf.js, because Chrome keeps filters out of its own PDF viewer
 const L=await import('./pdfjs/pdf.min.mjs');L.GlobalWorkerOptions.workerSrc='pdfjs/pdf.worker.min.mjs';
 const u=new URL('pdfjs/',location.href).href,doc=await L.getDocument({data:await f.arrayBuffer(),cMapUrl:u+'cmaps/',cMapPacked:true,standardFontDataUrl:u+'standard_fonts/',wasmUrl:u+'wasm/',iccUrl:u+'iccs/'}).promise;
 const seen=new IntersectionObserver(es=>{for(const e of es){const c=e.target;if(e.isIntersecting&&!c.done){c.done=true;paint(c)}}},{rootMargin:'100% 0px'}),first=(await doc.getPage(1)).getViewport({scale:1});
 const paint=async c=>{const p=await doc.getPage(c.n),w=c.clientWidth*devicePixelRatio,v=p.getViewport({scale:w/p.getViewport({scale:1}).width});c.width=v.width;c.height=v.height;c.style.aspectRatio=`${v.width}/${v.height}`;await p.render({canvasContext:c.getContext('2d'),canvas:c,viewport:v}).promise};
 for(let n=1;n<=doc.numPages;n++){const c=document.createElement('canvas');c.n=n;c.setAttribute('role','img');c.setAttribute('aria-label',`Page ${n}`);c.style.aspectRatio=`${first.width}/${first.height}`;to.append(c);seen.observe(c)}}
function show(f){if(!f)return;if(old)URL.revokeObjectURL(old);const u=old=URL.createObjectURL(f);mine.textContent='';const e=document.createElement('div');e.className='pane on';let v;
 const say=t=>{mine.textContent='';const p=document.createElement('p');p.textContent=t;mine.append(p)};
 if(f.type==='application/pdf'){e.classList.add('pages');pdf(f,e).catch(x=>say(`${f.name} could not be read: ${x.message}`))}
 else if(f.type.startsWith('video/')){v=document.createElement('video');v.src=u;v.controls=v.loop=v.muted=true;v.play().catch(()=>{})}
 else if(f.type.startsWith('image/')){v=document.createElement('img');v.src=u;v.alt=f.name}
 else return say(`${f.name} is not a PDF, a picture or a video. Choose one of those.`);
 if(v)e.append(v);const bar=document.createElement('p'),b=document.createElement('button'),w=document.createElement('button');b.type=w.type='button';w.className='plain';b.textContent='Take the glasses off';b.onclick=()=>{b.textContent=e.classList.toggle('on')?'Take the glasses off':'Put the glasses on'};
 w.textContent='Fill the screen';w.onclick=()=>e.requestFullscreen?.();bar.append(b,' ',w);mine.append(bar,e);bar.scrollIntoView({block:'start'})}
$('#pick').onclick=()=>file.click();file.onchange=()=>show(file.files[0]);
for(const t of['dragover','dragenter'])addEventListener(t,e=>{e.preventDefault();drop.classList.add('over')});
addEventListener('dragleave',e=>{if(!e.relatedTarget)drop.classList.remove('over')});
addEventListener('drop',e=>{e.preventDefault();drop.classList.remove('over');show(e.dataTransfer.files[0])});
// ---- the rule
$('#rule').textContent=RULE;$('#copy').onclick=async e=>{const b=e.target;try{await navigator.clipboard.writeText(RULE);b.textContent='Copied'}catch{getSelection().selectAllChildren($('#rule'));b.textContent='Selected, now press Ctrl+C'}setTimeout(()=>b.textContent='Copy the rule',2500)};
$('#mark').onclick=e=>{e.preventDefault();wear.click()};
// ---- inside the network: the same steps, worked out here one by one so that each can be shown
const about={
 edge:c=>['Difference',`How unlike the pixel ${c.dx} px to the left${c.dy?' and above':''} each one is. On a page this is mostly black, because paper has exactly the same colour everywhere. In a photograph hardly two pixels are equal.`],
 mix:c=>[c.p.length>1?'Colour mix, twice':'Colour mix','Each new colour is a weighted sum of red, green and blue, cut off at black and at full brightness. That cut is what makes this a neural network and not just one big matrix.'],
 blur:c=>[`Blur, ${c.r} px`,'What things are like around here, on average. A wide blur lets a pixel in the middle of a sky know that it is in the middle of a sky.'],
 max:c=>[`Largest value within ${c.r} px`,'Bright things grow and gaps between them close. Printed text melts into its paper, and a photograph does not.'],
 min:c=>[`Smallest value within ${c.r} px`,'Bright things shrink, and thin ones vanish.'],
 join:c=>['Two branches meet','A weighted sum of two pictures, plus a little of their product, cut off at both ends.'],
 decision:c=>['The decision','White is a picture and stays as it is. Black is page and gets its lightness turned over.'],
 result:c=>['The page, dark','The page and its dark version, laid over each other the way the decision says.']};
{
 const w=640,h=400,n=w*h,q=v=>v<0?0:v>255?255:v+.5|0,N=()=>new Uint8ClampedArray(n*3);
 const op={
  feColorMatrix(a,{values}){const m=values.trim().split(/[ ,]+/).map(Number),o=N();for(let i=0;i<n*3;i+=3)for(let c=0;c<3;c++)o[i+c]=q(m[c*5]*a[i]+m[c*5+1]*a[i+1]+m[c*5+2]*a[i+2]+m[c*5+4]*255);return o},
  tone(a,k,b,S){const t=op.feColorMatrix(S,k),o=N();for(let i=0;i<n*3;i++)o[i]=q(S[i]*a[i]/255+t[i]*(255-a[i])/255);return o},
  shift(a,dx,dy){const o=N();for(let y=0;y<h;y++)for(let x=0;x<w;x++){const j=3*(Math.max(0,y-dy)*w+Math.max(0,x-dx)),i=3*(y*w+x);for(let c=0;c<3;c++)o[i+c]=Math.abs(a[i+c]-a[j+c])}return o},
  lines(a,f){const o=N(),t=new Float32Array(Math.max(w,h));for(let c=0;c<3;c++){for(let y=0;y<h;y++){for(let x=0;x<w;x++)t[x]=a[3*(y*w+x)+c];f(t,w);for(let x=0;x<w;x++)o[3*(y*w+x)+c]=t[x]+.5}for(let x=0;x<w;x++){for(let y=0;y<h;y++)t[y]=o[3*(y*w+x)+c];f(t,h);for(let y=0;y<h;y++)o[3*(y*w+x)+c]=t[y]+.5}}return o},
  feGaussianBlur(a,{stdDeviation:s}){const d=Math.floor(s*3*Math.sqrt(2*Math.PI)/4+.5),u=new Float32Array(1024);const box=(t,L,l,r)=>{let z=0;for(let i=-l;i<=r;i++)z+=t[Math.min(L-1,Math.max(0,i))];for(let i=0;i<L;i++){u[i]=z/(l+r+1);z+=t[Math.min(L-1,i+r+1)]-t[Math.max(0,i-l)]}for(let i=0;i<L;i++)t[i]=u[i]};
   const e=d>>1;return op.lines(a,(t,L)=>d%2?(box(t,L,e,e),box(t,L,e,e),box(t,L,e,e)):(box(t,L,e,e-1),box(t,L,e-1,e),box(t,L,e,e)))},
  feMorphology(a,{operator,radius:r}){r=+r;const g=operator==='dilate'?Math.max:Math.min,u=new Float32Array(1024);return op.lines(a,(t,L)=>{for(let i=0;i<L;i++){let v=t[i];for(let k=Math.max(0,i-r),e=Math.min(L-1,i+r);k<=e;k++)v=g(v,t[k]);u[i]=v}for(let i=0;i<L;i++)t[i]=u[i]-.5})},
  feComposite(a,k,b){const [p,r,s,t]=[1,2,3,4].map(i=>+(k['k'+i]||0)),o=N();for(let i=0;i<n*3;i++)o[i]=q(p*a[i]*b[i]/255+r*a[i]+s*b[i]+t*255);return o}};
 const W=128,H=80,X=W+26,Y=H+26,board=$('#board'),mx=Math.max(...TREE.map(c=>c.x)),my=Math.max(...TREE.map(c=>c.y)),big=$('#big').getContext('2d');
 board.style.width=(mx+1)*X-26+'px';board.style.height=(my+1)*Y-26+'px';
 let d='';TREE.forEach(c=>c.c.forEach(k=>{if(k<0)return;const a=TREE[k],x0=a.x*X+W,y0=a.y*Y+H/2,x1=c.x*X,y1=c.y*Y+H/2;d+=y0===y1?`M${x0},${y0}H${x1}`:`M${x0},${y0}H${x1-13}V${y1}H${x1}`}));
 board.insertAdjacentHTML('beforeend',`<svg class="wires" width="${(mx+1)*X}" height="${(my+1)*Y}" aria-hidden="true"><path d="${d}" fill="none" stroke="#000" stroke-width="2"/></svg>`);
 const cells=TREE.map((c,i)=>{const b=document.createElement('button'),v=document.createElement('canvas');v.width=w;v.height=h;b.type='button';b.className='cell';b.style.cssText=`left:${c.x*X}px;top:${c.y*Y}px;width:${W}px;height:${H}px`;b.setAttribute('aria-label',about[c.k](c)[0]);b.setAttribute('aria-pressed','false');b.onclick=()=>pick(i);b.append(v);board.append(b);return b});
 let now=TREE.length-1,turn=0;
 const pick=i=>{now=i;const[t,p]=about[TREE[i].k](TREE[i]);$('#lookname').textContent=t;$('#looktext').textContent=p;big.drawImage($('canvas',cells[i]),0,0);cells.forEach((b,k)=>b.setAttribute('aria-pressed',k===i))};
 const work=async src=>{const me=++turn,c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d',{willReadFrequently:true}),iw=src.naturalWidth,ih=src.naturalHeight;g.fillStyle='#fff';g.fillRect(0,0,w,h);g.drawImage(src,Math.min(0,(w-iw)/2)|0,Math.min(0,(h-ih)/2)|0);
  const px=g.getImageData(0,0,w,h),S=N(),V=[];for(let i=0,j=0;i<n*4;i++)if(i%4<3)S[j++]=px.data[i];
  for(let i=0;i<TREE.length;i++){const c=TREE[i];let v=c.c[0]<0?S:V[c.c[0]];if(c.k==='edge')v=op.shift(S,c.dx,c.dy);else for(const[t,a]of c.p)v=op[t](v,a,c.c[1]<0?S:V[c.c[1]],S);V[i]=v;
   const im=new ImageData(w,h);for(let k=0,j=0;k<n*4;k++)im.data[k]=k%4===3?255:v[j++];$('canvas',cells[i]).getContext('2d').putImageData(im,0,0);if(i===now||i===TREE.length-1)pick(now);
   await new Promise(r=>setTimeout(r));if(me!==turn)return}};
 const load=u=>{const m=new Image;m.onload=()=>work(m);m.src=u};
 new IntersectionObserver(([e],o)=>{if(e.isIntersecting){o.disconnect();load('sample.png')}},{rootMargin:'800px'}).observe(board);
 $('#other').onclick=()=>$('#otherfile').click();$('#otherfile').onchange=e=>{const f=e.target.files[0];if(f)load(URL.createObjectURL(f))};
 pick(now);const net=$('.net');net.scrollLeft=net.scrollWidth;
}
// ---- how fast it is here
{const b=$('#time');if(b)b.onclick=async()=>{
 b.disabled=true;const was=el.style.filter,y=scrollY,out=$('#timed'),box=document.createElement('div');box.style.cssText='position:absolute;left:0;width:8px;height:8px;background:#000';document.body.append(box);
 const run=async()=>{const t=[];await new Promise(r=>{let k=0,l;const f=n=>{if(l)t.push(n-l);l=n;box.style.top=y+20+(k%50)*6+'px';if(++k<75)requestAnimationFrame(f);else r()};requestAnimationFrame(f)});t.splice(0,10);t.sort((a,b)=>a-b);return t.reduce((a,b)=>a+b)/t.length};
 el.style.filter='';out.textContent='Measuring without.';const a=await run();el.style.filter='url(#owlglass)';out.textContent='Measuring with.';const c=await run();el.style.filter=was;box.remove();b.disabled=false;
 const d=devicePixelRatio,p=`${Math.round(innerWidth*d)} × ${Math.round(innerHeight*d)} pixels`;
 out.textContent=c<a*1.25?`No difference: ${a.toFixed(1)} ms a frame without and ${c.toFixed(1)} ms with the glasses, at ${p}.`:`${a.toFixed(1)} ms a frame without and ${c.toFixed(1)} ms with the glasses, at ${p}. That makes ${(1000/c).toFixed(c>200?1:0)} frames a second while something moves.`}}
