// How much of the picture this device can draw.
// level 0: everything. 1: fewer sparks and softer edges off. 2: simple shading, no tall grass, no smoke. 3: as little as possible.
// Auto starts high and goes down by itself while the game runs slowly (pace_ in game.js). The other settings stay where the player puts them.
const get=(k,d)=>{try{return localStorage.getItem('fb-'+k)??d}catch{return d}},put=(k,v)=>{try{localStorage.setItem('fb-'+k,v)}catch{}};
export const MODES=['auto','high','low','min'],NAME={auto:'Auto',high:'High',low:'Low',min:'Lowest'},FIX={high:0,low:2,min:3};
const ask=new URLSearchParams(location.search).get('gfx'),m0=MODES.includes(ask)?ask:get('gfx','auto'),old=window.OLD_PC|0,clip=n=>Math.max(0,Math.min(3,n|0));
export const Q={mode:MODES.includes(m0)?m0:'auto',level:0,gl1:false};
Q.level=Q.mode==='auto'?clip(get('lvl',old)):FIX[Q.mode];
const mats=new Set(),subs=new Set(),paint=m=>{const y=Q.level>1;if(y===!!m.defines.LOW)return;if(y)m.defines.LOW=1;else delete m.defines.LOW;m.needsUpdate=true};
// materials with a simple version of their own (#ifdef LOW), see area.js
export const simple=m=>{m.defines??={};if(Q.level>1)m.defines.LOW=1;mats.add(m);m.addEventListener('dispose',()=>mats.delete(m));return m};
export const onLevel=f=>subs.add(f);
export function setLevel(n){n=clip(n);if(n===Q.level)return;Q.level=n;if(Q.mode==='auto')put('lvl',n);mats.forEach(paint);subs.forEach(f=>f(n))}
export function setMode(m){Q.mode=m;put('gfx',m);setLevel(m==='auto'?clip(get('lvl',old)):FIX[m])}
export const nextMode=()=>setMode(MODES[(MODES.indexOf(Q.mode)+1)%MODES.length]);
// people far from the camera move their limbs less often. Gives the time since their last turn, or -1 to skip this one
let n_=0;export const beat=()=>{n_++};
export function due(a,d,d2){a.dt_=(a.dt_??0)+d;const L=Q.level;if(L&&d2>[0,200,80,40][L]){a.no_??=Math.random()*6|0;if((n_+a.no_)%(L>2?3:2))return-1}const t=a.dt_;a.dt_=0;return t}
