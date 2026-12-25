// Cloud saves: the same three files, kept with the player's Websim account by server.js. Every answer comes from there, nothing is guessed on the device.
import {app,pass} from './offline.js';
export const cloud={state:'new',user:'',files:{},busy:false,at:0};
// the key of a device that was signed in through websim.com. It opens this player's cloud saves, nothing else
const KEY='fb-key',key=()=>{try{return localStorage.getItem(KEY)??''}catch{return''}},keepKey=k=>{try{k?localStorage.setItem(KEY,k):localStorage.removeItem(KEY)}catch{}};
const post=async(what,o={})=>{const c=new AbortController,t=setTimeout(()=>c.abort(),12000);try{const q=await fetch('/api/link/'+what,{method:'POST',cache:'no-store',headers:{'content-type':'application/json','x-game':'1',...(key()?{'x-game-key':key()}:{})},body:JSON.stringify(o),signal:c.signal});return{status:q.status,...await q.json().catch(()=>({}))}}finally{clearTimeout(t)}};
const signed=q=>{if(!q.token)return false;keepKey(q.token);cloud.user=q.user??'';cloud.state='new';dispatchEvent(new Event('signed'));return true};
let first=null;
export const link={app,get on(){return app&&!!key()},
 // signed in one way or the other: with a code, or because Websim itself already knows who is playing
 get known(){return !!key()&&app||cloud.state==='ok'},
 // on websim.com: a code for "Play full screen" to take along
 async ready(){if(app)return;try{const q=await post('give');pass.give=q.code??''}catch(e){console.warn(String(e))}},
 // on the game's own page: a code that came along signs this device in, once
 use(){if(!app||!pass.code)return first??Promise.resolve();const code=pass.code;pass.code='';return first=post('use',{code}).then(signed).catch(e=>console.warn(String(e)))},
 start:()=>post('start'),approve:code=>post('approve',{code}),async poll(secret){const q=await post('poll',{secret});return signed(q)?'ok':q.wait?'wait':q.status===410?'old':'bad'},
 async out(){try{await post('out')}catch(e){console.warn(String(e))}keepKey('');cloud.user='';cloud.files={};cloud.state='out'}};
addEventListener('gave',()=>link.ready());
const ask=async(path,o={})=>{await first;const c=new AbortController,t=setTimeout(()=>c.abort(),12000);try{const q=await fetch('/api/saves'+path,{cache:'no-store',...o,headers:{...o.headers,...(link.on?{'x-game-key':key()}:{})},signal:c.signal});if(q.status===401){if(link.on)keepKey('');return{out:true}};if(!q.ok)throw Error('cloud '+q.status);return await q.json()}finally{clearTimeout(t)}};
// They load ahead of time (title screen, menu), so they are there when the player looks. While they are fetched again the old ones stay in view
let going=null,wrote=0;
export const ahead=(age=60000)=>{if(!going&&(cloud.state==='new'||cloud.state==='ok'&&Date.now()-cloud.at>age))return load();return going??Promise.resolve()};
export const load=()=>going??=(async()=>{cloud.busy=true;if(cloud.state!=='ok')cloud.state='wait';try{let q,w;do{w=wrote;q=await ask('')}while(w!==wrote&&!q.out);if(q.out){cloud.state='out';cloud.files={}}else if(q.files){cloud.user=q.user;cloud.files=q.files;cloud.state='ok';cloud.at=Date.now()}else throw Error('cloud answer')}catch(e){console.warn(String(e));cloud.state='bad'}finally{going=null;cloud.busy=false;dispatchEvent(new Event('cloudy'))}})();
export const send=async(n,o)=>{const data=JSON.stringify(o);try{const q=await ask('/'+n,{method:'PUT',headers:{'content-type':'application/json'},body:data});if(q.out){cloud.state='out';return false}if(!q.ok)return false;cloud.files[n]=data;wrote++;return true}catch(e){console.warn(String(e));return false}};
export const note=()=>({wait:'Looking for your cloud saves…',new:'Looking for your cloud saves…',out:app?'Sign in with Websim to use cloud saves here.':'Sign in to Websim to use cloud saves, then open the game on websim.com again.',bad:navigator.onLine?'Cloud saves can’t be reached right now.':'You are offline. Cloud saves need internet.'}[cloud.state]??(cloud.user?`Signed in as ${cloud.user}. `:'')+'You can load these on any device.'+(cloud.at?` Updated ${new Date(cloud.at).toLocaleTimeString([],{hour:'numeric',minute:'2-digit'})}.`:''));
link.use().then(()=>ahead());addEventListener('signed',()=>setTimeout(ahead,0));
