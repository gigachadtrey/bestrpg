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
// how the copy on this device is coming along: work, done, bad
const dl={s:'work',all:0},NO='fb-nooff';let gen=0,off=(()=>{try{return localStorage.getItem(NO)==='1'}catch{return false}})();let ask=null,busy=false;const subs=new Set(),tell=s=>{dl.s=s;subs.forEach(f=>f())};
const start=()=>{if(!app||off||busy||dl.s==='done')return;const g=gen;busy=true;tell('work');keep().catch(e=>{console.warn('offline',e);if(g===gen)tell('bad')}).finally(()=>{if(g===gen)busy=false})};
// "I don't want to play offline": every file goes, and none come back until the player asks for them. Saves live somewhere else and stay
async function wipe(){off=true;gen++;busy=false;try{localStorage.setItem(NO,'1');localStorage.removeItem('fb-offtold')}catch{}tell('off');for(const r of await navigator.serviceWorker.getRegistrations())await r.unregister();for(const n of await caches.keys())await caches.delete(n)}
const want=()=>{off=false;try{localStorage.removeItem(NO)}catch{}start()};
const HOW=ios?'To add it to your Home Screen, tap the Share button in Safari, then “Add to Home Screen”.':'To add it to your Home Screen, open the browser menu and choose “Install app” or “Add to Home screen”.';
if(app){if(home)mark(1);addEventListener('appinstalled',()=>{ask=null;mark(1)});navigator.getInstalledRelatedApps?.().then(l=>l.length&&mark(1)).catch(()=>{});
 // the browser only offers to install what is not installed, so an offer also means the icon has been removed
 addEventListener('beforeinstallprompt',e=>{e.preventDefault();ask=e;mark(0)});navigator.storage?.persist?.().catch(()=>{});addEventListener('load',()=>carry());addEventListener('online',()=>dl.s==='bad'&&start());start()}
async function keep(){const g=gen,c0=navigator.serviceWorker.controller;let r=null;
 // the newest published version, or the version this page was opened with if that has no copy yet
 for(const u of c0||!v?['sw.js',...(v?['sw.js?v='+v]:[])]:['sw.js?v='+v,'sw.js'])try{r=await navigator.serviceWorker.register(u);break}catch(e){if(!navigator.onLine)break}
 r??=await navigator.serviceWorker.getRegistration();if(!r)throw Error('no worker');
 // a worker that cannot install never becomes ready: say so instead of waiting for ever
 const n_=r.installing;await Promise.race([navigator.serviceWorker.ready,new Promise((_,no)=>{n_?.addEventListener('statechange',()=>n_.state==='redundant'&&!r.active&&no(Error('not installed')));setTimeout(()=>no(Error('no worker')),90000)})]);
 const w=r.active,L=await new Promise((ok,no)=>{const c=new MessageChannel;c.port1.onmessage=e=>ok(e.data);setTimeout(()=>no(Error('no list')),8000);w.postMessage('list',[c.port2])});
 if(g!==gen)return;dl.all=L.files.reduce((n,f)=>n+f[2],0);const C=await caches.open(L.cache),have=new Set((await C.keys()).map(q=>new URL(q.url).pathname)),todo=L.files.filter(f=>!have.has('/_c/'+f[1]));let bad=0;
 
 // the title song goes first, the copy waits for it
 await Promise.race([song,new Promise(r=>setTimeout(r,15000))]);if(g!==gen)return;
 const one=async()=>{for(let f;f=todo.shift();){for(let k=0;;k++)try{const q=await fetch(f[0]+(L.v?'?v='+L.v:''));if(!q.ok)throw Error(f[0]+' '+q.status);const b=await q.arrayBuffer();if(g!==gen)return;if(f[0]!=='index.html'&&await sum(b)!==f[1])throw Error(f[0]+' changed');await C.put('/_c/'+f[1],new Response(b,{headers:{'content-type':q.headers.get('content-type')??''}}));break}catch(e){if(k>2){bad++;console.warn(e);break}await new Promise(r=>setTimeout(r,800*2**k))}}};
 await Promise.all([one(),one(),one(),one()]);if(g!==gen)return;if(bad)return tell('bad');await C.put('/_c/done',new Response('1'));tell('done')}
const sum=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].slice(0,8).map(x=>x.toString(16).padStart(2,'0')).join('');
// full screen: the browser's own where it has one. In Websim's frame that may be switched off, then the page of its own does the job. An iPhone has neither, only the Home Screen
const URL_='https://bestrpg.on.websim.com/',can=()=>!!(document.fullscreenEnabled||document.webkitFullscreenEnabled),is=()=>!!(document.fullscreenElement||document.webkitFullscreenElement);
export const full={get can(){return !home&&(can()||!app)},get on(){return is()},toggle(){if(!can())return offline.open();const d=document,e=d.documentElement;try{const p=is()?(d.exitFullscreen??d.webkitExitFullscreen).call(d):(e.requestFullscreen??e.webkitRequestFullscreen).call(e,{navigationUI:'hide'});p?.then?.(()=>is()&&navigator.keyboard?.lock?.(['Escape'])).catch(()=>{if(!app)offline.open()})}catch{if(!app)offline.open()}},change(f){for(const n of['fullscreenchange','webkitfullscreenchange'])document.addEventListener(n,f)}};
full.change(()=>subs.forEach(f=>f()));
// opens the page of its own. The copy comes by itself; game.js tells the player when it is complete (savedBox in settings.js)
export const offline={app,ios,where:URL_.slice(8,-1),open(){const a=document.createElement('a');a.href=URL_+'?app=1'+pack(pass.give?{link:pass.give}:{});pass.give='';setTimeout(()=>dispatchEvent(new Event('gave')),500);a.target='_blank';a.rel='noopener';a.referrerPolicy='origin';document.body.append(a);a.click();a.remove()},
 get done(){return dl.s==='done'},get off(){return off},get size(){return dl.all},wipe,want,again(){if(dl.s==='bad')start()},on(f){subs.add(f);return()=>subs.delete(f)},
 get there(){return home||there()},how:HOW,get ask(){return ask&&!home?()=>{ask.prompt();ask=null;subs.forEach(f=>f())}:null}};
