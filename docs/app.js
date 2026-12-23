{
const $=s=>document.querySelector(s), D=TOUR, NR=D.nr, calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const small=Math.min(screen.width,screen.height)<700, touch=matchMedia('(pointer:coarse)').matches;
const T={mk:{views:{sky:'Над облаци',air:'Од воздух',front:'Напред',right:'Десно',back:'Назад',left:'Лево'},pick:'Избери поглед',rooms:'Избери соба',
  dnevna:'Дневна',kujna:'Кујна и трпезарија',spalna:'Главна спална',soba1:'Соба 1',soba2:'Соба 2',banja1:'Бања 1',banja2:'Бања 2',hodnik:'Ходник',
  apt:'Стан на прв кат',facts:[['Површина','89 m²'],['Место','десно, над влезот 35'],['Соби','дневна, кујна, 3 спални'],['Бањи','2'],['Паркинг','сопствен'],['Поглед','кон Водно']],pin:'Прв кат, десно',enter:'Влези во станот',skip:'Прескокни',toB:'Зграда',toF:'Станот одозгора',spin:'Влечи за да ја вртиш зградата',look:'Влечи за да гледаш наоколу',tap:'Избери соба за да влезеш',prev:'Претходно',next:'Следно',title:'Зграда и стан во 360°'},
 en:{views:{sky:'Above the clouds',air:'Aerial view',front:'Front',right:'Right side',back:'Back',left:'Left side'},pick:'Choose your view',rooms:'Choose a room',
  dnevna:'Living room',kujna:'Kitchen and dining',spalna:'Main bedroom',soba1:'Room 1',soba2:'Room 2',banja1:'Bathroom 1',banja2:'Bathroom 2',hodnik:'Hallway',
  apt:'First floor flat',facts:[['Area','89 m²'],['Position','right side, above entrance 35'],['Rooms','living, kitchen, 3 bedrooms'],['Bathrooms','2'],['Parking','private space'],['Outlook','towards Vodno']],pin:'First floor, right',enter:'Enter the flat',skip:'Skip',toB:'Building',toF:'Flat from above',spin:'Drag to turn the building',look:'Drag to look around',tap:'Pick a room to step inside',prev:'Previous',next:'Next',title:'Building and flat in 360°'}};
let lang='mk'; try{lang=localStorage.getItem('lang')||'mk'}catch(e){} if(!T[lang])lang='mk';
const VIEWS=['sky','air','front','right','back','left'], ANG={front:0,right:50,back:180,left:317.5}, ROOMS=Object.keys(D.pano);
let mode='ring', view='front', ang=0, busy=false, room=null, sel=false;
const t=k=>T[lang][k];

/* ---------- loading: files as blobs, only a window of frames decoded at a time ---------- */
const ring=$('#ring'), rx=ring.getContext('2d',{alpha:false}), dir=small?'r-small-':'r-large-', NP=D.packs;
// pack k holds frames k, k+NP, k+2NP... so every pack that arrives makes the whole turn smoother
const packs=[], getPack=k=>packs[k]||(packs[k]=fetch(dir+k+'.json').then(r=>{if(!r.ok)throw 0;return r.json()}));
const blobs=new Array(NR), bmp=new Map(), KEEP=small?24:(navigator.deviceMemory||8)>=8?76:40; let loaded=0;
const getBlob=i=>blobs[i]||(blobs[i]=getPack(i%NP).then(a=>{const s=atob(a[(i-i%NP)/NP]),u=new Uint8Array(s.length);for(let k=0;k<s.length;k++)u[k]=s.charCodeAt(k);loaded++;return new Blob([u],{type:'image/webp'})}).catch(()=>{blobs[i]=null;return null}));
const want=i=>{i=(i%NR+NR)%NR; let e=bmp.get(i); if(e){bmp.delete(i);bmp.set(i,e);return e}
  e={i,im:null}; bmp.set(i,e); e.p=getBlob(i).then(b=>b?createImageBitmap(b):null).then(im=>{e.im=im;if(!im)bmp.delete(i);else if(mode==='ring')draw();return im});
  if(bmp.size>KEEP){const k=bmp.keys().next().value,o=bmp.get(k);bmp.delete(k);o.p.then(()=>o.im&&o.im.close&&o.im.close())} return e};
const media=(f)=>fetch(f).then(r=>{if(!r.ok)throw Error(f);return r.blob()}).then(b=>URL.createObjectURL(b));
const clips={}, clip=n=>clips[n]||(clips[n]=media(n+(small?'_s':'')+'.mp4'));

/* ---------- mapping picture coordinates to the screen (object-fit: cover) ---------- */
const vids=[$('#v0'),$('#v1')]; let W=1,H=1; const AS=16/9, EXT=1.15, tall=()=>matchMedia('(max-width:760px),(max-aspect-ratio:1/1)').matches;
// every picture has 15 % more on its right side: beside the panel the building stands further left
const cover=(e=EXT)=>{const h=Math.max(W/AS,H),w=h*AS; let x=(W-w)/2; if(tall())x=W/2-(mode==='flat'||flying==='enter'?.485:.5)*w; else if(!flying||flying!=='enter')x=Math.max(W-w*EXT,x-w*.15); return {w,h,x:Math.max(W-w*e,Math.min(0,x)),y:(H-h)/2}};
let flying='';
const fit=(el,e)=>{const c=cover(e);el.style.width=c.w*e+'px';el.style.height=c.h+'px';el.style.left=c.x+'px';el.style.top=c.y+'px'};
function fitAll(){fit(ring,EXT);fit($('#flat'),EXT);for(const v of vids)fit(v,+v.dataset.e||EXT)}
const at=(p,c)=>[c.x+p[0]*c.w,c.y+p[1]*c.h];

let shown=-1;
function draw(){
  const f=(ang/360*NR%NR+NR)%NR, i=Math.round(f)%NR; let e=want(i);
  if(!e.im){let best=null,bd=1e9; for(const q of bmp.values())if(q.im){let d=Math.abs(q.i-i);d=Math.min(d,NR-d);if(d<bd){bd=d;best=q}} e=best}
  if(!e||!e.im)return;
  if(ring.width!==e.im.width){ring.width=e.im.width;ring.height=e.im.height}
  if(shown!==e.i||1){rx.drawImage(e.im,0,0);shown=e.i}
  marks();
}
function marks(){
  const o=$('#over'), pin=$('#flatpin'); if(mode!=='ring'||busy&&!turning){o.style.opacity=0;pin.hidden=true;return}
  const q=D.ring[shown]||{}, c=cover(); let html='',top=null;
  for(const k of['f','s'])if(q[k]){const P=q[k].map(p=>at(p,c)); html+=`<polygon data-k="${k}" points="${P.map(p=>p.map(n=>n.toFixed(1)).join()).join(' ')}"/>`; const a=(P[2][0]+P[3][0])/2,b=Math.min(P[2][1],P[3][1]),w=Math.abs(P[1][0]-P[0][0]); if(!top||w>top[2])top=[a,b,w]}
  if(o.dataset.h!==html){o.innerHTML=html;o.dataset.h=html} o.style.opacity=1; o.classList.toggle('sel',sel);
  pin.hidden=!top; if(top){pin.style.left=Math.max(80,Math.min(W-80,top[0]))+'px';pin.style.top=Math.max(110,top[1]-16)+'px'}
}

/* ---------- turning the building ---------- */
let turning=false, vel=0, raf=0;
const ease=u=>u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;
function turnTo(a,ms){return new Promise(ok=>{
  let d=((a-ang)%360+540)%360-180; if(calm||Math.abs(d)<.5){ang=(a+360)%360;draw();return ok()}
  const s=ang; let t0=0; ms=ms||Math.min(2300,420+Math.abs(d)*10.5); turning=true;
  const n=Math.round(d/360*NR), ahead=[]; for(let k=0;k<=Math.min(Math.abs(n),KEEP-6);k++)ahead.push(want(Math.round(s/360*NR)+Math.sign(n)*k).p);
  const go=now=>{const u=Math.min(1,(now-t0)/ms); ang=((s+d*ease(u))%360+360)%360; const f=Math.round(ang/360*NR); for(let k=1;k<10;k++)want(f+Math.sign(n)*k); draw(); if(u<1)requestAnimationFrame(go);else{turning=false;draw();ok()}}; Promise.race([Promise.all(ahead),wait(700)]).then(()=>{t0=performance.now();requestAnimationFrame(go)})})}
// from one view to another there is a ready 60 fps film of the turn; the loose pictures are for dragging and as a fallback
const ready={}, fetchClip=n=>clip(n).then(u=>{ready[n]=u;return u}).catch(()=>{delete clips[n]});
const turnClips=()=>{const v=nearest();for(const k in ANG)if(k!==v)fetchClip('m-'+v+'-'+k)};
async function turnView(k){
  const n=nearest(); let d=Math.abs(((ANG[n]-ang)%360+540)%360-180); const name='m-'+n+'-'+k;
  if(calm||n===k||d>9)return turnTo(ANG[k]);
  if(!ready[name])await Promise.race([fetchClip(name),wait(600)]);
  if(!ready[name])return turnTo(ANG[k]);
  if(d>.5)await turnTo(ANG[n],260); await want(Math.round(ANG[n]/360*NR)).p; draw();
  const end=want(Math.round(ANG[k]/360*NR)).p; mode='fly'; marks(); await play(name,1); await end; mode='ring'; flying=''; ang=ANG[k]; draw(); await wait(30); hideVids();
}
function nearest(){let b='front',bd=999;for(const k in ANG){let d=Math.abs(ANG[k]-ang);d=Math.min(d,360-d);if(d<bd){bd=d;b=k}}return b}

/* ---------- flights are short films; the still under them is the same picture ---------- */
let cv=0, stopClip=null;
async function play(name,rate=1){
  let url; try{url=await clip(name)}catch(e){return}
  const v=vids[cv^=1], o=vids[cv^1]; v.dataset.e=name==='enter'?1:EXT; flying=name; fitAll(); v.src=url; v.playbackRate=rate; v.currentTime=0; v.style.zIndex=2; o.style.zIndex=1;
  await new Promise(ok=>{let done=false;const end=()=>{if(done)return;done=true;stopClip=null;ok()};
    v.onended=end; v.onerror=end; stopClip=()=>{try{v.pause();v.currentTime=Math.max(0,v.duration-.02)}catch(e){} setTimeout(end,60)};
    const p=v.play(); if(p)p.then(()=>{const show=()=>{v.classList.remove('off');setTimeout(()=>o.classList.add('off'),300)};v.requestVideoFrameCallback?v.requestVideoFrameCallback(show):setTimeout(show,60)}).catch(()=>{v.classList.remove('off');end()})});
}
const hideVids=()=>vids.forEach(v=>{v.classList.add('off');v.pause()});

/* ---------- moving between the outside views ---------- */
async function goView(k){
  if(busy||(k===view&&mode==='ring'&&ANG[k]===ang))return; busy=true; vel=0; sel=false; hint('');
  const wasSky=mode==='sky', wasAir=mode==='air'; view=k; ui();
  const fast=calm?6:1.15;
  if(k==='sky'||k==='air'){
    if(mode==='ring'){await turnView('front'); mode='fly'; marks(); await play('up',fast); mode='air'}
    if(k==='sky'&&mode==='air'){await play('sky',fast);mode='sky'} else if(k==='air'&&wasSky){await play('sky_r',fast);mode='air'}
  }else{
    if(wasSky){await play('sky_r',fast*1.15);mode='air'}
    if(mode==='air'){await play('up_r',fast);mode='ring';flying='';ang=0;draw();hideVids()}
    busy=true; await turnView(k); hint('spin');
  }
  busy=false; ui(); marks(); if(mode==='ring')turnClips();
}

/* ---------- entering the flat ---------- */
const flat=$('#flat'), dots=$('#dots');
async function enter(){
  if(busy)return; if(mode==='sky'||mode==='air')await goView('front'); busy=true; sel=true; panel(false); hint('');
  await turnView('front'); mode='fly'; marks(); $('#skip').hidden=false; flying='enter'; fitAll(); await wait(calm?0:520);
  await play('enter',calm?8:1.1); $('#skip').hidden=true; flat.src=D.top.img; try{await flat.decode()}catch(e){} flat.style.transform=''; fitAll(); flat.classList.remove('off'); await wait(320); hideVids(); mode='flat'; flying=''; fitAll(); busy=false; ui(); hint('tap'); pre();
}
const wait=ms=>new Promise(r=>setTimeout(r,ms));
async function leave(){
  if(busy)return; busy=true; dots.innerHTML=''; panel(false); mode='ring'; ang=0; view='front'; sel=false; flying=''; size(); draw(); flat.classList.add('off'); hideVids(); await wait(450); busy=false; ui(); marks(); hint('spin');
}
function places(){ // room pins on the flat seen from above
  const c=cover(); dots.innerHTML=mode==='flat'?ROOMS.map(r=>{const p=at(D.top.at[r],c);if(tall())p[0]=Math.max(48,Math.min(W-(r==='spalna'?70:48),p[0]));return `<button class="pin dot glass" data-r="${r}" style="left:${p[0]}px;top:${p[1]}px"><i></i>${t(r).split(' и ')[0].split(' and ')[0]}</button>`}).join(''):'';
}

/* ---------- 360 rooms ---------- */
const gc=$('#gl'), gl=gc.getContext('webgl2',{antialias:false})||gc.getContext('webgl',{antialias:false}); let prog,U={},yaw=0,pit=0,fov=88,tyaw=0,tpit=0,tfov=88,spin=0,texs={},cur=null,old=null,mixv=1, glide=false;
const LINKS={dnevna:{kujna:[1.7,7.9,.9],hodnik:[8.35,4.3,.9],soba1:[5.17,2.8,1.1],soba2:[4.65,4.21,1.1],banja1:[5.7,3.68,1.1]},kujna:{dnevna:[5.2,7.3,1]},hodnik:{dnevna:[6.8,6.2,.9],spalna:[9.73,5.35,1.1],banja2:[9.88,4.05,1.1]},spalna:{hodnik:[9.73,5.35,1.1]},soba1:{dnevna:[5.17,2.8,1.1]},soba2:{dnevna:[4.65,4.21,1.1]},banja1:{dnevna:[5.7,3.68,1.1]},banja2:{hodnik:[9.88,4.05,1.1]}};
const LOOK={dnevna:[28,-8,92],kujna:[-20,-10,94],spalna:[42,-11,92],soba1:[-54,-14,100],soba2:[106,-14,98],banja1:[-70,-12,100],banja2:[-72,-12,100],hodnik:[-84,-8,92]};
if(gl){
  const sh=(ty,s)=>{const o=gl.createShader(ty);gl.shaderSource(o,s);gl.compileShader(o);return o};
  prog=gl.createProgram(); gl.attachShader(prog,sh(gl.VERTEX_SHADER,'attribute vec2 p;varying vec2 v;void main(){v=p;gl_Position=vec4(p,0.,1.);}'));
  gl.attachShader(prog,sh(gl.FRAGMENT_SHADER,`precision highp float;varying vec2 v;uniform sampler2D a,b;uniform vec4 c;uniform vec4 e;uniform float m;
  vec3 look(sampler2D s,float yw,float pt,float f){vec3 d=normalize(vec3(v.x*c.z*f,v.y*c.w*f,1.));float cp=cos(pt),sp=sin(pt);d=vec3(d.x,d.y*cp+d.z*sp,-d.y*sp+d.z*cp);float lo=atan(d.x,d.z)+yw,la=asin(clamp(d.y,-1.,1.));return texture2D(s,vec2(fract(lo/6.2831853+.5),.5-la/3.14159265)).rgb;}
  void main(){vec3 x=look(a,c.x,c.y,1.);if(m<1.)x=mix(look(b,e.x,e.y,e.z),x,m);gl_FragColor=vec4(x,1.);}`));
  gl.linkProgram(prog);gl.useProgram(prog);const bf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,bf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.bindAttribLocation(prog,0,'p');gl.vertexAttribPointer(gl.getAttribLocation(prog,'p'),2,gl.FLOAT,false,0,0);
  for(const k of'abcem')U[k]=gl.getUniformLocation(prog,k);
}
const big=gl&&!small&&gl.getParameter(gl.MAX_TEXTURE_SIZE)>=6144, pdir=big?'p6/':'p4/';
const pic=r=>texs[r]||(texs[r]={r,p:fetch(pdir+r+'.jpg').then(q=>{if(!q.ok)throw 0;return q.blob()}).then(b=>createImageBitmap(b))});
function tex(o){return o.tx?Promise.resolve(o):o.p.then(im=>{if(!o.tx){o.tx=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,o.tx);for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,im);im.close&&im.close()} return o})}
function trim(){const live=Object.values(texs).filter(o=>o.tx&&o!==cur&&o!==old),max=small?1:3;while(live.length>max){const o=live.shift();gl.deleteTexture(o.tx);delete texs[o.r]}}
function pre(){if(!small)for(const r of['dnevna','spalna'])pic(r)}
const RAD=Math.PI/180; let from=[0,0,1];
function paint(){
  if(mode!=='room'||!cur)return; const d=Math.min(devicePixelRatio||1,small?1.6:2),w=Math.round(W*d),h=Math.round(H*d); if(gc.width!==w||gc.height!==h){gc.width=w;gc.height=h}
  gl.viewport(0,0,w,h); const th=Math.tan(fov*RAD/2), wide=W>H; const cx=wide?th:th*W/H*1.2, cy=cx*H/W;
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,cur.tx);gl.uniform1i(U.a,0); if(old&&old.tx){gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,old.tx);gl.uniform1i(U.b,1)}
  gl.uniform4f(U.c,yaw*RAD,pit*RAD,cx,cy);gl.uniform4f(U.e,from[0]*RAD,from[1]*RAD,1-.35*mixv,0);gl.uniform1f(U.m,old?mixv:1);gl.drawArrays(gl.TRIANGLES,0,3);
  for(const b of dots.children){const[lo,la]=b._d, y=((lo-yaw)%360+540)%360-180; const a=y*RAD,l=la*RAD,p=pit*RAD; let X=Math.sin(a)*Math.cos(l),Y=Math.sin(l),Z=Math.cos(a)*Math.cos(l); const Y2=Y*Math.cos(p)-Z*Math.sin(p),Z2=Y*Math.sin(p)+Z*Math.cos(p); const on=Z2>.1&&mixv>=1; b.style.visibility=on?'visible':'hidden'; if(on){b.style.left=(W/2+X/Z2/cx*W/2)+'px';b.style.top=(H/2-Y2/Z2/cy*H/2)+'px'}}
}
let lastT=0;
function tick(now){
  const dt=Math.min(50,now-lastT);lastT=now;
  if(mode==='room'){
    if(spin&&!glide&&!calm&&!drag&&mixv>=1)tyaw+=dt*.0035*spin; if(glide&&Math.abs(tyaw-yaw)<1.5)glide=false; const k=1-Math.exp(-dt/(glide?600:70)); yaw+=(tyaw-yaw)*k;pit+=(tpit-pit)*k;fov+=(tfov-fov)*k; if(mixv<1){mixv=Math.min(1,mixv+dt/650);if(mixv===1){old=null;trim()}} paint();
  }else if(mode==='ring'&&!busy&&Math.abs(vel)>.004){ang=((ang+vel*dt)%360+360)%360;vel*=Math.exp(-dt/320);draw();if(Math.abs(vel)<=.004){view=nearest();ui()}}
  requestAnimationFrame(tick);
}
async function goRoom(r){
  if(busy||r===room||!gl)return; busy=true; hint(''); const was=mode, prev=cur, link=was==='room'&&room&&LINKS[room][r];
  if(was==='flat'){const p=D.top.at[r];flat.style.transformOrigin=p[0]/EXT*100+'% '+p[1]*100+'%';flat.style.transform='scale(2.1)';dots.innerHTML=''}
  room=r; let o; try{o=await tex(pic(r))}catch(e){busy=false;room=was==='room'?prev.r:null;flat.style.transform='';ui();return}
  from=[yaw,pit,1]; const was0=prev&&prev.r; old=was==='room'?prev:null; mixv=old?0:1; cur=o;
  const L=LOOK[r]; let y=L[0]; if(link&&was==='room'){const A=D.pano[was0],B=D.pano[r]; y=Math.atan2(B[1]-A[1],B[0]-A[0])/RAD} yaw=y; tyaw=y+((L[0]-y)%360+540)%360-180; pit=tpit=L[1]; tfov=L[2]; fov=old||calm?L[2]:L[2]+9; glide=!!link&&!calm; if(!glide)yaw=tyaw; spin=1; mode='room'; document.body.classList.add('in'); ui(); size();
  dots.innerHTML=Object.keys(LINKS[r]).map(k=>`<button class="pin link glass" data-r="${k}" style="visibility:hidden"><i></i>${t(k)}</button>`).join('');
  const P=D.pano[r]; for(const b of dots.children){const q=LINKS[r][b.dataset.r],du=q[0]-P[0],dv=q[1]-P[1];b._d=[Math.atan2(dv,du)/RAD,Math.atan2(q[2]-P[2],Math.hypot(du,dv))/RAD]}
  paint(); gc.classList.remove('off'); await wait(420); flat.classList.add('off'); busy=false; ui(); hint('look'); for(const k in LINKS[r])if(!small)pic(k);
}
async function toFlat(){if(busy)return;busy=true;dots.innerHTML='';mode='flat';flying='';document.body.classList.remove('in');size();dots.innerHTML='';hint('');flat.src=D.top.img;flat.style.transform='';flat.classList.remove('off');gc.classList.add('off');await wait(460);room=null;busy=false;ui();hint('tap')}

/* ---------- interface ---------- */
let ht=0; function hint(k){const h=$('#hint');clearTimeout(ht);if(!k){h.classList.add('off');h.dataset.k='';return} h.dataset.k=k;$('#hintt').textContent=t(k);h.classList.remove('off');ht=setTimeout(()=>h.classList.add('off'),5200)}
const panel=on=>$('#panel').classList.toggle('away',!on);
function ui(){
  const inn=mode==='flat'||mode==='room', L=inn?ROOMS:VIEWS, c=inn?room:view; document.documentElement.lang=lang; document.title=t('title'); {const q=$('#loadh');if(q)q.textContent=t('title')}
  $('#ptitle').textContent=t(inn?'rooms':'pick'); const nm=k=>inn?t(k):T[lang].views[k], im=k=>'t/'+k+'.jpg';
  const l=$('#list'), key=lang+inn; if(l.dataset.k!==key){l.dataset.k=key;l.innerHTML=L.map(k=>`<button data-k="${k}" style="background-image:url(${im(k)})"><span>${nm(k)}</span></button>`).join('')}
  for(const b of l.children){const on=b.dataset.k===c;b.setAttribute('aria-current',on);if(on&&mode==='room'&&tall())l.scrollTo({left:b.offsetLeft-l.clientWidth/2+66,behavior:'smooth'})}
  const bg=c||'dnevna'; $('#big img').src=im(bg); $('#big img').alt=nm(bg); $('#big span').textContent=nm(bg);
  $('#pv').ariaLabel=t('prev');$('#nx').ariaLabel=t('next');
  $('#apt').hidden=inn; $('#apt h3').textContent=t('apt');$('#apt dl').innerHTML=t('facts').map(f=>`<dt>${f[0]}</dt><dd>${f[1]}</dd>`).join('');$('#apt .go').textContent=t('enter');
  $('#flatpin').innerHTML=`${t('pin')}<small>${sel?t('enter'):'89 m²'}</small>`; $('#skip').textContent=t('skip');
  const b=$('#back');b.hidden=!inn;b.querySelector('span').textContent=t(mode==='room'?'toF':'toB'); $('#lang').textContent=lang==='mk'?'EN':'МК';$('#lang').ariaLabel=lang==='mk'?'English':'Македонски';
  panel(mode!=='fly'); if(mode==='flat')places(); if($('#hint').dataset.k)$('#hintt').textContent=t($('#hint').dataset.k);
}
const pickOne=k=>mode==='flat'||mode==='room'?goRoom(k):goView(k);
$('#list').onclick=e=>{const b=e.target.closest('button');if(b)pickOne(b.dataset.k)};
const stepBy=d=>{const inn=mode==='flat'||mode==='room',L=inn?ROOMS:VIEWS,i=L.indexOf(inn?room:view);pickOne(L[(i+d+L.length)%L.length])};
$('#pv').onclick=()=>stepBy(-1);$('#nx').onclick=()=>stepBy(1);
$('#apt .go').onclick=enter; $('#skip').onclick=()=>stopClip&&stopClip(); $('#back').onclick=()=>mode==='room'?toFlat():leave();
$('#lang').onclick=()=>{lang=lang==='mk'?'en':'mk';try{localStorage.setItem('lang',lang)}catch(e){}ui();if(mode==='room')for(const b of dots.children)b.lastChild.textContent=t(b.dataset.r);marks()};
dots.onclick=e=>{const b=e.target.closest('button');if(b)goRoom(b.dataset.r)};
const choose=()=>{if(busy)return;if(sel)return enter();sel=true;ui();marks()};
$('#flatpin').onclick=choose; let moved=0; $('#over').onclick=()=>{if(moved<6)choose()};

/* ---------- mouse, finger, keys ---------- */
let drag=null; const pts=new Map(), st=$('#stage');
st.addEventListener('pointerdown',e=>{if(e.target.closest('button')||e.button>0)return;pts.set(e.pointerId,[e.clientX,e.clientY]);moved=0;if(busy)return;drag={x:e.clientX,y:e.clientY,t:performance.now()};vel=0;spin=0;if(glide){glide=false;tyaw=yaw}if(pts.size===2){const[a,b]=[...pts.values()];drag.z=Math.hypot(a[0]-b[0],a[1]-b[1]);drag.f=tfov}st.classList.add('grab')});
addEventListener('pointermove',e=>{if(!pts.has(e.pointerId)||!drag)return;pts.set(e.pointerId,[e.clientX,e.clientY]);if(busy)return;
  if(pts.size===2&&mode==='room'){const[a,b]=[...pts.values()];tfov=Math.max(40,Math.min(102,drag.f*drag.z/Math.max(20,Math.hypot(a[0]-b[0],a[1]-b[1]))));return}
  const dx=e.clientX-drag.x,dy=e.clientY-drag.y,n=performance.now();moved+=Math.abs(dx)+Math.abs(dy);
  if(mode==='room'){const s=fov/Math.max(W,360)*(W>H?1:1.5);tyaw-=dx*s;tpit=Math.max(-70,Math.min(70,tpit+dy*s));yaw+=(tyaw-yaw)*.6;pit+=(tpit-pit)*.6}
  else if(mode==='ring'){const d=-dx*(W<700?.42:.2);ang=((ang+d)%360+360)%360;const f=Math.round(ang/360*NR),s=Math.sign(d);for(let k=1;k<8;k++)want(f+s*k);vel=.7*vel+.3*d/Math.max(8,n-drag.t);draw();if(moved>30)hint('')}
  drag.x=e.clientX;drag.y=e.clientY;drag.t=n});
const up=e=>{pts.delete(e.pointerId);if(!pts.size){if(drag&&performance.now()-drag.t>90)vel=0;drag=null;st.classList.remove('grab');if(mode==='ring'&&!busy){view=nearest();ui();turnClips()}}};addEventListener('pointerup',up);addEventListener('pointercancel',up);
st.addEventListener('wheel',e=>{if(mode==='room'){e.preventDefault();spin=0;tfov=Math.max(40,Math.min(102,tfov+e.deltaY*.04))}},{passive:false});
addEventListener('keydown',e=>{if(e.target.closest&&e.target.closest('button')&&!e.key.startsWith('Esc'))return;const d={ArrowLeft:-1,ArrowRight:1}[e.key];if(e.key==='Escape'){if(mode==='room')toFlat();else if(mode==='flat')leave()}else if(d&&mode==='room'){spin=0;tyaw+=d*12}else if(d&&mode==='ring'&&!busy){e.preventDefault();turnTo(ang+d*15,420).then(()=>{view=nearest();ui()})}else if(mode==='room'&&(e.key==='ArrowUp'||e.key==='ArrowDown')){tpit=Math.max(-70,Math.min(70,tpit+(e.key==='ArrowUp'?8:-8)))}});
function size(){W=st.clientWidth;H=st.clientHeight;$('#over').setAttribute('viewBox',`0 0 ${W} ${H}`);fitAll();marks();if(mode==='flat')places();paint()}
new ResizeObserver(size).observe(st);

/* ---------- start ---------- */
(async()=>{
  ui(); panel(false); size(); requestAnimationFrame(tick);
  const first=[getPack(0),getBlob(0)]; const bar=$('#bar b'); let n=0; const need=[...first,...(calm?[]:[clip('sky_r').catch(()=>{}),clip('up_r').catch(()=>{})])]; need.forEach(p=>p.then(()=>bar.style.width=100*++n/need.length+'%'));
  await Promise.all(need); await want(0).p; ang=0; draw();
  const h=location.hash.slice(1); const rest=async()=>{for(const k of [...Array(NP).keys()].sort((a,b)=>(a%2-b%2)||(a%4-b%4)||a-b))await getPack(k).catch(()=>{packs[k]=null});for(const k of['right','left','back'])await fetchClip('m-front-'+k);clip('enter').catch(()=>{});clip('up').catch(()=>{});clip('sky').catch(()=>{})}; rest();
  const L=$('#load'), open=()=>{L.style.opacity=0;setTimeout(()=>L.remove(),700)};
  if(ROOMS.includes(h)){mode='flat';open();ui();size();goRoom(h);return}
  if(!calm){busy=true;mode='fly';view='front';$('#skip').hidden=false;let cut=false;const sk=$('#skip');const stopAll=()=>{cut=true;stopClip&&stopClip()};sk.addEventListener('click',stopAll);
    const p=play('sky_r',1);setTimeout(open,250);await p;if(!cut)await play('up_r',1);sk.removeEventListener('click',stopAll);sk.hidden=true;mode='ring';flying='';ang=0;draw();hideVids();busy=false}else open();
  ui();marks();hint('spin');
})();
window.__tour={goView,goRoom,enter,toFlat,leave,get s(){return{mode,view,ang,room,busy,loaded}}};
}
