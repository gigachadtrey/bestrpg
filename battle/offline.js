// Playing without internet. On Websim the game sits in a frame of websim.com, and that page never opens offline. So the title screen can open the
// game on a page of its own: there sw.js keeps every file on the device, and that page can go on the Home Screen. This file runs before anything reads a save.
const P=new URLSearchParams(location.search),v=P.get('v');
let top_=null;try{if(window.top.location.origin===location.origin)top_=window.top}catch{}
export const app=(P.has('app')||!v)&&!!top_&&'serviceWorker'in navigator&&'caches'in window&&isSecureContext;
const ios=/iP(hone|ad|od)/.test(navigator.userAgent)||/Mac/.test(navigator.userAgent)&&navigator.maxTouchPoints>1,home=matchMedia('(display-mode:standalone),(display-mode:fullscreen)').matches||navigator.standalone===true;
// `code` is a sign-in code that came along in the address, `give` one to take along: it works once, for ten minutes (cloud.js, server.js)
export const pass={code:'',give:''};
// saves travel along in the address, after the #, which is never sent to a server
const KEYS=['save','file1','file2','file3','files','name','taught'],pack=more=>{const o={...more};try{for(const k of KEYS){const s=localStorage.getItem('fb-'+k);if(s!==null)o[k]=s}}catch{}return'#s='+btoa(unescape(encodeURIComponent(JSON.stringify(o))))};
if(app){const m=/^#s=(.+)$/.exec(top_.location.hash);if(m)try{const o=JSON.parse(decodeURIComponent(escape(atob(m[1]))));if(typeof o.link==='string')pass.code=o.link;const L=k=>localStorage.getItem('fb-'+k);if(!['save','file1','file2','file3'].some(L))for(const k of KEYS)if(typeof o[k]==='string')localStorage.setItem('fb-'+k,o[k])}catch(e){console.warn('saves',e)}
 // an iPhone gives a Home Screen app a storage of its own: its icon keeps the address with the saves in it
 if(ios&&!home)document.querySelector('link[rel=manifest]')?.remove();else if(m)history.replaceState(null,'',location.pathname+location.search)}
export const carry=()=>{if(app&&ios&&!home)try{history.replaceState(null,'',location.pathname+location.search+pack())}catch{}};
// is it on the Home Screen already? Known for sure when the game runs from its icon. That is remembered, and Android browsers share the memory with the icon;
// Chrome can also be asked. An iPhone keeps the two apart, so a Safari tab there cannot know
const HAS='fb-home',mark=y=>{try{y?localStorage.setItem(HAS,'1'):localStorage.removeItem(HAS)}catch{}subs.forEach(f=>f())},there=()=>{try{return localStorage.getItem(HAS)==='1'}catch{return false}};
const song=new Promise(r=>addEventListener('song',r,{once:true}));
let state=app?'Getting offline play ready':'',pct=0,ask=null;const subs=new Set(),tell=s=>{state=s;subs.forEach(f=>f())};
const HOW=ios?'To add it to your Home Screen, tap the Share button in Safari, then “Add to Home Screen”.':'To add it to your Home Screen, open the browser menu and choose “Install app” or “Add to Home screen”.';
if(app){if(home)mark(1);addEventListener('appinstalled',()=>{ask=null;mark(1)});navigator.getInstalledRelatedApps?.().then(l=>l.length&&mark(1)).catch(()=>{});
 // the browser only offers to install what is not installed, so an offer also means the icon has been removed
 addEventListener('beforeinstallprompt',e=>{e.preventDefault();ask=e;mark(0)});navigator.storage?.persist?.().catch(()=>{});addEventListener('load',()=>carry());keep().catch(e=>{console.warn('offline',e);tell(navigator.onLine?'Could not save the game':'You are offline')})}
async function keep(){const c0=navigator.serviceWorker.controller;let r=null;
 // the newest published version, or the version this page was opened with if that has no copy yet
 for(const u of c0||!v?['sw.js',...(v?['sw.js?v='+v]:[])]:['sw.js?v='+v,'sw.js'])try{r=await navigator.serviceWorker.register(u);break}catch(e){if(!navigator.onLine)break}
 r??=await navigator.serviceWorker.getRegistration();if(!r)throw Error('no worker');
 // a worker that cannot install never becomes ready: say so instead of waiting for ever
 const n_=r.installing;await Promise.race([navigator.serviceWorker.ready,new Promise((_,no)=>{n_?.addEventListener('statechange',()=>n_.state==='redundant'&&!r.active&&no(Error('not installed')));setTimeout(()=>no(Error('no worker')),90000)})]);
 const w=r.active,L=await new Promise((ok,no)=>{const c=new MessageChannel;c.port1.onmessage=e=>ok(e.data);setTimeout(()=>no(Error('no list')),8000);w.postMessage('list',[c.port2])});
 const C=await caches.open(L.cache),have=new Set((await C.keys()).map(q=>new URL(q.url).pathname)),todo=L.files.filter(f=>!have.has('/_c/'+f[1])),all=L.files.reduce((n,f)=>n+f[2],0);let left=todo.reduce((n,f)=>n+f[2],0),bad=0;
 const show=()=>{pct=Math.floor(100*(1-left/all));tell(left?`Saving the game to this device: ${pct}%`:'')};show();
 // the title song goes first, the copy waits for it
 await Promise.race([song,new Promise(r=>setTimeout(r,15000))]);
 const one=async()=>{for(let f;f=todo.shift();){for(let k=0;;k++)try{const q=await fetch(f[0]+(L.v?'?v='+L.v:''));if(!q.ok)throw Error(f[0]+' '+q.status);const b=await q.arrayBuffer();if(f[0]!=='index.html'&&await sum(b)!==f[1])throw Error(f[0]+' changed');await C.put('/_c/'+f[1],new Response(b,{headers:{'content-type':q.headers.get('content-type')??''}}));left-=f[2];show();break}catch(e){if(k>2){bad++;console.warn(e);break}await new Promise(r=>setTimeout(r,800*2**k))}}};
 await Promise.all([one(),one(),one(),one()]);if(bad)return tell(`Saved ${pct}% of the game. Open it again with internet to finish`);await C.put('/_c/done',new Response('1'));tell('Ready to play without internet')}
const sum=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].slice(0,8).map(x=>x.toString(16).padStart(2,'0')).join('');
// full screen: the browser's own where it has one. In Websim's frame that may be switched off, then the page of its own does the job. An iPhone has neither, only the Home Screen
const URL_='https://bestrpg.on.websim.com/',can=()=>!!(document.fullscreenEnabled||document.webkitFullscreenEnabled),is=()=>!!(document.fullscreenElement||document.webkitFullscreenElement);
export const full={get can(){return !home&&(can()||!app)},get on(){return is()},toggle(){if(!can())return offline.open();const d=document,e=d.documentElement;try{const p=is()?(d.exitFullscreen??d.webkitExitFullscreen).call(d):(e.requestFullscreen??e.webkitRequestFullscreen).call(e,{navigationUI:'hide'});p?.then?.(()=>is()&&navigator.keyboard?.lock?.(['Escape'])).catch(()=>{if(!app)offline.open()})}catch{if(!app)offline.open()}},change(f){for(const n of['fullscreenchange','webkitfullscreenchange'])document.addEventListener(n,f)}};
full.change(()=>subs.forEach(f=>f()));
// what the title screen shows: a button that opens the page of its own, or how the copy is coming along
export const offline={app,where:URL_.slice(8,-1),open(){const a=document.createElement('a');a.href=URL_+'?app=1'+pack(pass.give?{link:pass.give}:{});pass.give='';setTimeout(()=>dispatchEvent(new Event('gave')),500);a.target='_blank';a.rel='noopener';a.referrerPolicy='origin';document.body.append(a);a.click();a.remove()},
 note(el){const f=()=>{if(!el.isConnected&&f.on)return subs.delete(f);const b=ask&&!home?Object.assign(document.createElement('button'),{textContent:'Add to Home Screen',onclick:e=>{e.stopPropagation();ask.prompt();ask=null;f()}}):null;const g=full.can?Object.assign(document.createElement('button'),{textContent:is()?'Leave full screen':'Full screen',onclick:e=>{e.stopPropagation();full.toggle()}}):null;el.replaceChildren(Object.assign(document.createElement('b'),{textContent:state}),...(home?[]:there()?['It’s on your Home Screen. Open it from there to play without internet.']:b?[b]:[HOW]),...(g?[g]:[]))};subs.add(f);f();requestAnimationFrame(()=>f.on=true)}};
