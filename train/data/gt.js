// Helpers injected in a page to take the pictures that the labels come from.
window.__gt={
 clean(){ // drop big fixed overlays (consent dialogs, banners) so that the page itself is visible
  const W=innerWidth,H=innerHeight;let n=0;
  for(const e of document.querySelectorAll('body *')){const s=getComputedStyle(e);
   if(s.position==='fixed'||s.position==='sticky'){const r=e.getBoundingClientRect();
    if(r.width*r.height>W*H*.18||(s.position==='fixed'&&r.bottom>H-4&&r.height>60)){e.style.setProperty('display','none','important');n++}}}
  for(const e of [document.documentElement,document.body]){e.style.setProperty('overflow','auto','important');e.style.setProperty('position','static','important')}
  for(const d of document.querySelectorAll('dialog[open]'))try{d.close()}catch(x){}
  return n},
 freeze(){const s=document.createElement('style');s.textContent='*,*::before,*::after{animation-play-state:paused!important;transition:none!important;caret-color:transparent!important;scroll-behavior:auto!important}';document.head.append(s);
  for(const v of document.querySelectorAll('video'))try{v.pause()}catch(x){}},
 list(){const out=[];let k=0;const W=innerWidth,H=innerHeight;
  for(const e of document.querySelectorAll('*')){const t=e.tagName.toLowerCase();let kind='';
   if(t==='img'||t==='video'||t==='canvas'||t==='iframe'||t==='object'||t==='embed')kind=t;
   else if(t==='svg'&&!e.ownerSVGElement)kind='svg';
   else if(!e.ownerSVGElement){const b=getComputedStyle(e).backgroundImage;if(/url\(/.test(b))kind='bg'}
   if(!kind)continue;const r=e.getBoundingClientRect();if(r.width<4||r.height<4||r.right<0||r.bottom<0||r.left>W||r.top>H)continue;
   const cs=getComputedStyle(e);if(cs.visibility==='hidden'||+cs.opacity<.05)continue;
   e.setAttribute('data-gt',k);out.push({k,kind,x:r.left,y:r.top,w:r.width,h:r.height,src:String(e.currentSrc||e.src||cs.backgroundImage||'').slice(0,300),nw:e.naturalWidth||e.videoWidth||e.width||0,nh:e.naturalHeight||e.videoHeight||e.height||0});k++}
  return out},
 flood(c){ // every picture becomes a flat colour, text and lines vanish: what is left is the background
  let s=document.getElementById('__gts');if(!s){s=document.createElement('style');s.id='__gts';document.head.append(s);
   const d=document.createElement('div');d.id='__gtd';d.style.cssText='position:absolute;width:0;height:0;overflow:hidden';document.body.append(d)}
  if(c===null){s.textContent='';document.getElementById('__gtd').innerHTML='';for(const e of document.querySelectorAll('[data-gtbg]')){e.style.backgroundImage=e.__bg;e.removeAttribute('data-gtbg')}return}
  document.getElementById('__gtd').innerHTML=`<svg width=0 height=0><filter id=__gtf x=0 y=0 width=1 height=1 color-interpolation-filters=sRGB><feFlood flood-color="${c}"/><feComposite in2=SourceAlpha operator=in /></filter></svg>`;
  s.textContent=`*,*::before,*::after{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important;border-color:transparent!important;box-shadow:none!important;text-decoration-color:transparent!important;outline:none!important}::placeholder{color:transparent!important}
  svg{visibility:hidden!important}hr{visibility:hidden!important}img,video,canvas,iframe{filter:url(#__gtf)!important}input[type=checkbox],input[type=radio]{visibility:hidden!important}`;
  for(const e of document.querySelectorAll('[data-gt]')){const t=e.tagName.toLowerCase();if(/^(img|video|canvas|iframe|svg|object|embed)$/.test(t))continue;
   if(!e.hasAttribute('data-gtbg')){e.__bg=e.style.backgroundImage;e.setAttribute('data-gtbg','1')}
   const r=e.getBoundingClientRect();e.style.setProperty('background-image',(r.width<48||r.height<48)?'none':`linear-gradient(${c},${c})`,'important')}
 }};
