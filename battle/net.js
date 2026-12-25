// Fetching files. U(): the address of a file in the version of the game this page belongs to, which saves the server one redirect per file.
const v=new URLSearchParams(location.search).get('v');
export const U=u=>v&&!/^(blob:|data:|https?:)/.test(u)&&!/[?&]v=/.test(u)?u+(u.includes('?')?'&':'?')+'v='+v:u;
// pull(): a file as an ArrayBuffer. .binz and .glbz are gzipped, see source/pack.py. on(bytes): called as it arrives
export async function pull(u,on){const q=await fetch(U(u));if(!q.ok)throw Error(u+' '+q.status);if(!/z$/.test(u)&&!on)return q.arrayBuffer();let n=0;
 let s=q.body;if(on)s=s.pipeThrough(new TransformStream({transform(b,c){on(n+=b.length);c.enqueue(b)}}));if(/z$/.test(u))s=s.pipeThrough(new DecompressionStream('gzip'));return new Response(s).arrayBuffer()}
// background work steps aside every few milliseconds, so the game keeps moving while the next room is being built
let t0=0;export const breathe=()=>{if(performance.now()-t0<6)return null;return new Promise(r=>setTimeout(()=>{t0=performance.now();r()},4))};
