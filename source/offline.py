"""Writes battle/sw.js: the list of every file of the game with its hash, and the worker that keeps them on the device. Run it last, after every change to battle/."""
import hashlib,json,os
R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'battle');F=[]
for d,_,fs in os.walk(R):
    for f in fs:
        p=os.path.relpath(os.path.join(d,f),R)
        if p in('sw.js','server.js') or f.startswith('.'): continue
        b=open(os.path.join(R,p),'rb').read();F.append([p,hashlib.sha256(b).hexdigest()[:16],len(b)])
F.sort(key=lambda f:(not f[0].endswith(('.html','.js','.css','.woff2','.webmanifest')),not f[0].startswith(('title','models','tex')),f[0].startswith('audio/voice'),f[0]))
core=[f[0] for f in F if f[0].endswith(('.html','.js','.css','.woff2'))]
JS='''// Made by source/offline.py. Every file is stored under its hash, so a new version only downloads what changed.
const FILES=%s,
CORE=new Set(%s),CACHE='unnamed-files',v=new URLSearchParams(location.search).get('v'),MAP=new Map(FILES.map(f=>[f[0],f])),key=f=>'/_c/'+f[1];
const sum=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].slice(0,8).map(x=>x.toString(16).padStart(2,'0')).join('');
async function load(f){/* the player deleted the files: nothing is kept any more */if(!await caches.has(CACHE))return fetch(f[0]+(v?'?v='+v:''));const c=await caches.open(CACHE),h=await c.match(key(f));if(h)return h;const q=await fetch(f[0]+(v?'?v='+v:''),{cache:'no-cache'});if(!q.ok)return q;const b=await q.arrayBuffer(),r=()=>new Response(b,{headers:{'content-type':q.headers.get('content-type')??''}});/* Websim adds lines of its own to the start page, so that one never matches its hash */if(f[0]==='index.html'||await sum(b)===f[1])await c.put(key(f),r());else if(!CORE.has(f[0]))return r();else throw Error(f[0]+' is from another version');return r()}
// first visit: only the code, the page fetches the rest and shows how far it is. An update waits until every new file is here, so half an update can never be played offline
self.addEventListener('install',e=>e.waitUntil((async()=>{const c=await caches.open(CACHE),full=await c.match('/_c/done'),L=FILES.filter(f=>full||CORE.has(f[0]));const one=async()=>{for(let f;f=L.shift();){const r=await load(f);if(!r.ok)throw Error(f[0]+' '+r.status)}};await Promise.all([one(),one(),one(),one()]);if(!full)await self.skipWaiting()})()));
self.addEventListener('activate',e=>e.waitUntil((async()=>{const c=await caches.open(CACHE),keep=new Set([...FILES.map(key),'/_c/done']);for(const q of await c.keys())if(!keep.has(new URL(q.url).pathname))await c.delete(q);await self.clients.claim()})()));
self.addEventListener('message',e=>{if(e.data==='list')e.ports[0].postMessage({files:FILES,cache:CACHE,v})});
// only pages of their own (?app, or no version in the address) are served from the device. A version shown inside Websim always comes from Websim
const own=u=>{const q=new URL(u).searchParams;return q.has('app')||!q.has('v')};
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;const nav=e.request.mode==='navigate',p=decodeURIComponent(u.pathname.slice(1))||'index.html',f=MAP.get(p);if(!f||nav&&(p!=='index.html'||!own(u.href)))return;
 e.respondWith((async()=>{if(!nav){const c=e.clientId&&await self.clients.get(e.clientId);if(!c||!own(c.url))return fetch(e.request)}try{return await load(f)}catch(x){return fetch(e.request)}})())});
'''
open(os.path.join(R,'sw.js'),'w').write(JS%(json.dumps(F,separators=(',',':')),json.dumps(core,separators=(',',':'))));print(len(F),'files, %.1f MB'%(sum(f[2] for f in F)/1e6))
