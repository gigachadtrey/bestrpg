// Save files. `save` is the autosave (written at every step of the story); file1..3 are only written by the player.
import {maxOf,xpOf,party as partyOf,level,HOME} from './goods.js';import {USUAL,OLD} from './lines.js';import {carry} from './offline.js';import {cloud,load,ahead,note,link} from './cloud.js';import {signIn} from './signin.js';
export const beep={f:()=>{}};
const get=k=>{try{return localStorage.getItem('fb-'+k)}catch{return null}},put=(k,v)=>{try{localStorage.setItem('fb-'+k,v);return true}catch{return false}};
const parse=s=>{try{const q=JSON.parse(s);if(!q?.at||!q.F)return null;if(q.name===OLD.Hero)q.name=USUAL.Hero;for(const k of['Dax','Sable'])if(q.F.nm?.[k]===OLD[k])q.F.nm[k]=USUAL[k];return q}catch{return null}};
export const FILES=[1,2,3],auto=()=>parse(get('save')),file=n=>parse(get('file'+n)),inCloud=n=>parse(cloud.files[n]??null),keepAuto=q=>put('save',JSON.stringify({...q,when:Date.now()})),write=(n,o)=>{const k=put('file'+n,JSON.stringify(o));carry();return k};
// saves from before there were files: keep that game as File 1
if(!get('files')&&put('files','1')&&auto()&&!get('file1'))put('file1',get('save'));
export const any=()=>!!auto()||FILES.some(file);
export const newest=()=>{const L=[auto(),...FILES.map(file)].filter(Boolean);return L.sort((a,b)=>(b.when??0)-(a.when??0))[0]??null};
export const clock=s=>{s=Math.floor(s??0);return Math.floor(s/3600)+':'+String(Math.floor(s/60)%60).padStart(2,'0')};
const el=(t,p={},...k)=>{const e=Object.assign(document.createElement(t),p);e.append(...k);return e};
export const meter=(t,v,m,c)=>{const u=el('u'),q=el('span',{className:'bar'},u);u.style.transform=`scaleX(${Math.max(0,Math.min(1,v/m))})`;q.style.setProperty('--c',c);return el('span',{className:'st'},el('small',{textContent:t}),q,el('i',{textContent:v+'/'+m}))};
export const HPC=(h,m)=>h<m*.3?'#ff9a5c':'#7be0a0',MPC='#7fb4f5';
export const pic=k=>{const e=el('span',{className:'pf'});e.style.backgroundImage=`url(models/talk/${k}.webp)`;return e};
const party=q=>partyOf(q.F),nameOf=(q,k)=>k==='hero'?q.name??USUAL.Hero:k==='dax'?q.F.nm?.Dax??USUAL.Dax:q.F.nm?.Sable??USUAL.Sable;
const when=w=>w?new Date(w).toLocaleString([],{month:'short',day:'numeric',hour:'numeric',minute:'2-digit'}):'';
// one file as a button: where you are, who is with you and how they are, money and time
export function card(title,q,o={}){const b=el('button',{className:'file'+(q?'':' empty')+(o.cls?' '+o.cls:''),disabled:!!o.off,onclick:o.go});
 if(!q){b.append(el('b',{className:'ft',textContent:title}),el('span',{className:'none',textContent:o.empty??'Empty'}));return b}
 const P=party(q),F=q.F;b.append(el('span',{className:'fh'},el('b',{className:'ft',textContent:title}),el('b',{className:'fr',textContent:HOME[q.at[0]]??''}),el('small',{textContent:when(q.when)})),
  el('span',{className:'fp'},...P.map(k=>{const[h,m]=F.hp?.[k]??maxOf(F,k),[H,M]=maxOf(F,k);return el('span',{className:'fm'},pic(k!=='hero'?k:F.geared||F.coat?'hero':'casual'),el('span',{},el('b',{textContent:nameOf(q,k)},el('small',{textContent:' Lv '+level(xpOf(F,k))})),meter('HP',h,H,HPC(h,H)),meter('MP',m,M,MPC)))})),
  el('span',{className:'ff'},el('span',{textContent:P.length===1?'1 party member':P.length+' party members'}),el('span',{className:'gold',textContent:(F.gold??0)+' gold'}),el('span',{textContent:'Time '+clock(F.time)}),el('span',{className:'fq',textContent:q.goal??''})));return b}
// arrow keys: the nearest button that way
export function step(B,from,key){const dx={ArrowLeft:-1,ArrowRight:1,a:-1,d:1}[key]??0,dy={ArrowUp:-1,ArrowDown:1,w:-1,s:1}[key]??0;if(!B.includes(from))return B[0];const r=from.getBoundingClientRect();let best=null,q=1e9;
 for(const b of B){if(b===from)continue;const s=b.getBoundingClientRect(),gap=dx>0?s.left-r.right:dx<0?r.left-s.right:dy>0?s.top-r.bottom:r.top-s.bottom;if(gap<-6)continue;if(dy&&(s.right<r.left||s.left>r.right))continue;const off=dx?Math.max(0,s.top-r.bottom,r.top-s.bottom):Math.max(0,s.left-r.right,r.left-s.right),side=dx?Math.abs(s.top-r.top):Math.abs(s.left-r.left),c=Math.max(0,gap)+off*4+side*.02;if(c<q){q=c;best=b}}return best??from}
// this device or the Websim account; the last choice is remembered
export const place=()=>get('place')==='cloud'?'cloud':'local',setPlace=p=>put('place',p);
export const places=(on,go)=>el('div',{className:'places',role:'group',ariaLabel:'Where to save'},...[['local','Local save','Only on this device'],['cloud','Cloud save','With your Websim account']].map(([k,t,s])=>{const b=el('button',{onclick:()=>go(k)},el('b',{textContent:t}),el('small',{textContent:s}));b.setAttribute('aria-pressed',on===k);b.dataset.p=k;return b}));
export const cloudNote=again=>el('p',{className:'cnote',role:'status'},el('span',{textContent:note()}),...(cloud.state==='out'&&link.app?[el('button',{textContent:'Sign in',onclick:()=>signIn({sfx:beep.f}).then(y=>y&&again())})]:['bad','out'].includes(cloud.state)?[el('button',{textContent:'Try again',onclick:again})]:cloud.state==='ok'?[el('button',{className:'re',textContent:cloud.busy?'Refreshing…':'Refresh',disabled:cloud.busy,onclick:()=>again()}),...(link.on?[el('button',{textContent:'Sign out',onclick:()=>link.out().then(()=>again(true))})]:[])]:[]));
// the title screen's "Continue": pick a file, or null to go back
export function pickFile({sfx}){return new Promise(ok=>{let shut=false;const end=q=>{shut=true;removeEventListener('keydown',key,true);box.classList.add('out');setTimeout(()=>box.remove(),220);ok(q)},a=auto();let at=a||FILES.some(file)?place():'cloud';
 const mk=(t,q,e)=>card(t,q,{off:!q,empty:e,go:()=>{sfx('item');if(at==='cloud')keepAuto(q);end(q)}}),box=el('div',{id:'files',role:'dialog',ariaModal:'true',ariaLabel:'Load a game'});
 const fetchThem=()=>load().then(()=>{if(!shut&&at==='cloud')draw()});
 const peek=()=>{const was=JSON.stringify(cloud.files)+cloud.state,b=cloud.busy;ahead(20000).then(()=>{if(!shut&&at==='cloud'&&(b||was!==JSON.stringify(cloud.files)+cloud.state||box.querySelector('.re:disabled')))draw()})};
 const draw=first=>{const c=at==='cloud',was=document.activeElement?.dataset?.p,L=c?cloud.state==='ok'?FILES.map(n=>[`Cloud file ${n}`,inCloud(n)]):[]:[...(a?[['Autosave',a]]:[]),...FILES.map(n=>['File '+n,file(n)])];
  box.replaceChildren(el('div',{className:'win'},el('h1',{textContent:'Load a game'}),places(at,p=>{sfx('pick');at=p;setPlace(p);if(p==='cloud')peek();draw()}),...(c?[cloudNote(()=>{sfx('pick');fetchThem();draw()})]:[]),...L.map(q=>mk(...q)),el('button',{className:'back',textContent:'Back',onclick:()=>{sfx('back');end(null)}})));
  const B=[...box.querySelectorAll('.file')],w=L.map(q=>q[1]?.when??-1),i=w.indexOf(Math.max(...w));const f=was&&!first?box.querySelector(`[data-p=${at}]`):B[i]&&!B[i].disabled?B[i]:box.querySelector(`[data-p=${at}]`);f?.focus({preventScroll:true})};
 const key=e=>{if(document.querySelector('.sign'))return;if(e.ctrlKey||e.metaKey||e.altKey)return;const k=e.key.length===1?e.key.toLowerCase():e.key,B=[...box.querySelectorAll('button:not(:disabled)')];e.stopImmediatePropagation();if(k==='Tab')return;e.preventDefault();if(k==='Escape'||k==='x'){if(!e.repeat){sfx('back');end(null)}}else if(k==='Enter'||k===' '||k==='z'||k==='e'){if(!e.repeat)(B.includes(document.activeElement)?document.activeElement:B[0]).click()}else if(/^Arrow|^[wasd]$/.test(k)){const b=step(B,document.activeElement,k);b.focus();b.scrollIntoView({block:'nearest'});sfx('move')}};
 addEventListener('keydown',key,true);document.body.append(box);if(at==='cloud')peek();draw(true)})}
