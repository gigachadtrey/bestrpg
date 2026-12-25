// What browsers from around 2015 to 2022 are missing and the game uses
import {gunzipSync} from 'fflate';
window.GUNZIP=gunzipSync;
const def=(o,k,f)=>{if(!o[k])Object.defineProperty(o,k,{value:f,writable:true,configurable:true})};
const at=function(i){i=Math.trunc(i)||0;return this[i<0?i+this.length:i]};
def(Array.prototype,'at',at);def(String.prototype,'at',function(i){i=Math.trunc(i)||0;return this.charAt(i<0?i+this.length:i)||undefined});def(Object.getPrototypeOf(Int8Array.prototype),'at',at);
def(Array.prototype,'flat',function(d=1){return this.reduce((a,x)=>a.concat(Array.isArray(x)&&d>0?(d>1?x.flat(d-1):x):[x]),[])});
def(Array.prototype,'flatMap',function(f,t){return this.map(f,t).flat()});
def(Array.prototype,'findLast',function(f){for(let i=this.length;i--;)if(f(this[i],i,this))return this[i]});
def(Object,'fromEntries',it=>{const o={};for(const[k,v]of it)o[k]=v;return o});
def(Object,'hasOwn',(o,k)=>Object.prototype.hasOwnProperty.call(o,k));
def(String.prototype,'replaceAll',function(a,b){return a instanceof RegExp?this.replace(a,b):this.split(a).join(typeof b==='function'?b(a):b)});
def(String.prototype,'matchAll',function(r){const g=new RegExp(r.source,r.flags.includes('g')?r.flags:r.flags+'g'),L=[];let m;while(m=g.exec(this)){L.push(m);if(!m[0])g.lastIndex++}return L});
def(Promise,'allSettled',L=>Promise.all([...L].map(p=>Promise.resolve(p).then(value=>({status:'fulfilled',value}),reason=>({status:'rejected',reason})))));
def(Promise.prototype,'finally',function(f){return this.then(v=>Promise.resolve(f()).then(()=>v),e=>Promise.resolve(f()).then(()=>{throw e}))});
for(const P of[Element,Document,DocumentFragment])def(P.prototype,'replaceChildren',function(...n){while(this.firstChild)this.removeChild(this.firstChild);this.append(...n)});
if(!window.structuredClone)window.structuredClone=v=>{const go=x=>{if(x===null||typeof x!=='object')return x;if(Array.isArray(x))return x.map(go);if(x instanceof Set)return new Set([...x].map(go));if(x instanceof Map)return new Map([...x].map(([a,b])=>[go(a),go(b)]));if(x instanceof Date)return new Date(+x);const o={};for(const k of Object.keys(x))o[k]=go(x[k]);return o};return go(v)};
if(!window.globalThis)window.globalThis=window;
if(!window.queueMicrotask)window.queueMicrotask=f=>{Promise.resolve().then(f)};
if(!window.AudioContext&&window.webkitAudioContext)window.AudioContext=window.webkitAudioContext;
// Safari before 14.1 gives sounds back through a callback, not a promise
if(window.AudioContext){const P=(window.BaseAudioContext??AudioContext).prototype,D=P.decodeAudioData;if(D&&!/^(?!.*Version\/(9|1[0-4])).*$/.test(navigator.userAgent))P.decodeAudioData=function(b,y,n){const p=new Promise((a,c)=>D.call(this,b,a,c));if(y)p.then(y,n);return p}}
