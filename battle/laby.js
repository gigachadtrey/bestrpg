// The third way out: a maze under the keep (source/laby.py). You walk it yourself. The giant follows the way you took, the ghosts of knights who lost their armor come straight through the walls.
// A dead end is a trap: two knights close it behind you and nobody can run from that fight. Red flags hang over the right way at every fork.
import * as T from 'three';import {LINES} from './lines.js';
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),mix=(a,b,t)=>a+(b-a)*t,rnd=(a,b)=>a+Math.random()*(b-a),ease=t=>t*t*(3-2*t);
export const GATE=[-2.5,-3.6];      // where they come in
export function makeLaby(X,E,H){
 let run=null;const F=()=>X.F,tall=()=>innerWidth/innerHeight<.85,I=()=>X.A.info,far=(a,b,x,z)=>Math.hypot(a-x,b-z);
 const pain=k=>{const h=F().hp;for(const n of['hero','dax','sable'])if(h[n]?.[0]>0)h[n][0]=Math.max(1,Math.round(h[n][0]*(1-k)))};
 // how far it still has to walk to you, and the place on the way back to the entrance that lies `m` metres behind you
 const len=(P,x,z)=>{let l=0;for(const p of P){l+=far(p[0],p[1],x,z);[x,z]=p}return l};
 function behind(m){const p=X.me.pos;let x=p.x,z=p.z;for(const q of H.way({pos:p},GATE[0],GATE[1]+1.4)){const l=far(q[0],q[1],x,z);if(l>=m)return[mix(x,q[0],m/l),mix(z,q[1],m/l)];m-=l;[x,z]=q}return[GATE[0],GATE[1]+1.4]}
 function stop(){if(!run)return;for(const a of[run.G,...run.gh,...(run.trap??[])])if(a)H.drop(a);run=null}
 async function start(){stop();const c=F().chase,r=run={on:false,t:0,wait:2.1,gh:[],st:0,safe:3},me=X.me,p=me.pos;r.said=!!c.at;const w=c.at?behind(1.3):[GATE[0]+.8,GATE[1]-.5],w2=c.at?behind(2.1):[GATE[0]-.8,GATE[1]-1.1];
  [[X.dax,w],[X.mage,w2]].forEach(([a,q])=>{if(a){X.put(a,q[0],q[1],me.yaw);X.rest(a,0)}});const g=behind(c.at?11:3.6),G=await H.make('giant',g[0],g[1],0);if(run!==r)return H.drop(G);r.G=G;X.face(G,me);E.play(G,'Idle');
  for(let i=0;i<Math.min(2,c.gh??0);i++){const a=await H.make('ghost',g[0]+(i?-1:1)*rnd(8,11),g[1]+rnd(-2,4),0);if(run!==r)return H.drop(a);a.wait=3+i*3.5;a.hv=rnd(0,6);r.gh.push(a)}}
 async function intro(){const r=run;if(!r)return;H.on();const me=X.me,g=r.G,P=tall(),d=V(me.pos.x-g.pos.x,0,me.pos.z-g.pos.z).normalize();
  if(!r.said){X.shot=()=>[V(me.pos.x+d.x*(P?3.6:2.6)+.9,P?1.3:1.0,me.pos.z+d.z*(P?3.6:2.6)),V(g.pos.x,P?2.0:2.1,g.pos.z)];X.camera(0,true);await X.dark(0,.3);if(run!==r)return;E.play(g,'Raise',{once:true,fade:.1,speed:1.2});E.sfx('ghost',1,.55);X.quake(.12);for(const a of[me,X.dax,X.mage])if(a?.acts.Startle)E.play(a,'Startle',{once:true,fade:.08});await E.wait(1.15);if(run!==r)return}
  me.yaw=Math.PI;X.quake(0);H.off();X.cy=me.yaw;X.camera(0,true);if(r.said)await X.dark(0,.35);if(run!==r)return;r.on=true;r.t=0;E.say('Find the way out!',2.2);X.quest();if(!r.said)E.wait(.8).then(()=>run===r&&X.shout(LINES.laby0))}
 // ---- it has you: it storms past where there is room, plants itself in front of you and swings
 const keepAt=()=>{const p=X.me.pos;F().chase.at=[+p.x.toFixed(2),+p.z.toFixed(2),+X.me.yaw.toFixed(2)]};
 async function swing(r,line,front){for(const a of r.gh)a.root.visible=a.sh.visible=false;const g=r.G,m=X.me.pos,P=tall();g.root.visible=true;let d=V(m.x-g.pos.x,0,m.z-g.pos.z);if(d.length()<.1)d.set(0,0,-1);d.normalize();if(!front){if(Math.abs(d.x)>Math.abs(d.z))d.set(Math.sign(d.x),0,0);else d.set(0,0,Math.sign(d.z))}
  const open=X.A.dist(m.x+d.x*3.3,m.z+d.z*3.3)>.7&&X.A.dist(m.x+d.x*1.7,m.z+d.z*1.7)>.5,s=V(-d.z,0,d.x),k=X.A.dist(m.x+s.x*1.05,m.z+s.z*1.05)>.2?1:-1,x0=g.pos.x,z0=g.pos.z,to=open?3.3:-2.7,put=(x,z)=>{g.pos.x=x;g.pos.z=z},yaw=y=>{g.yaw=y;g.root.rotation.y=y},ry=Math.atan2(d.x,d.z);g.go=null;X.me.v=0;X.rest(X.me,.1);
  X.shot=()=>[V(m.x-d.x*(open?3.3:-3.1)+s.x*-k*1.0,P?1.9:1.55,m.z-d.z*(open?3.3:-3.1)+s.z*-k*1.0),V(m.x+d.x*to*.7,P?1.6:1.7,m.z+d.z*to*.7)];X.camera(0,true);E.sfx('ghost',1,.55);yaw(ry);
  if(open){E.play(g,'Run',{fade:.08,speed:1.5});await E.tween(.62,t=>put(mix(x0,m.x+s.x*k*1.15,t),mix(z0,m.z+s.z*k*1.15,t)));if(run!==r)return;X.quake(.12);E.play(g,'Dodge',{once:true,fade:.1,speed:1.25});E.sfx('dust',1.2,.6);E.sfx('clank',.8,.6);for(const a of[X.me,X.dax,X.mage])if(a?.acts.Startle)E.play(a,'Startle',{once:true,fade:.08});
   await E.tween(.58,t=>{const e=1-(1-t)*(1-t);put(m.x+d.x*to*e+s.x*k*1.15*(1-e),m.z+d.z*to*e+s.z*k*1.15*(1-e));yaw(ry+Math.PI*ease(Math.min(1,t*1.25)));g.root.rotation.z=-.18*Math.sin(t*Math.PI);X.puff(g.pos.x+rnd(-.8,.8),rnd(0,.35),g.pos.z+rnd(-.8,.8),1,0xb8ae9e)});g.root.rotation.z=0}
  else{E.play(g,'Run',{fade:.08,speed:1.3});await E.tween(.45,t=>put(mix(x0,m.x+d.x*to,t),mix(z0,m.z+d.z*to,t)))}
  if(run!==r)return;X.rest(g,.1);E.sfx('slam',1.1,.6);X.quake(.2);if(line)X.shout(line);await E.wait(.15);X.quake(0);E.play(g,'Slash',{once:true,fade:.12,speed:.92});E.sfx('ghost',.9,.45);await E.wait(.95);if(run!==r)return;E.sfx('swing',1.3,.55);await E.wait(.12);
  E.sfx('slash',1.2,.7);E.sfx('slam',1.2,.8);X.quake(.35);E.flash('#ffffff',.55);if(X.me.acts.Stumble)E.play(X.me,'Stumble',{once:true,fade:.04,speed:1.2});await E.wait(.14);X.quake(0)}
 async function caught(){const r=run;r.on=false;H.on();keepAt();await swing(r,null);if(run!==r)return;stop();H.fight('giantR')}
 // ---- the hall at the end. With the giant close on your heels it is on you before you can turn round
 async function out(L){const r=run,me=X.me,h=I().hall,P=tall();r.on=false;H.on();for(const a of r.gh)a.root.visible=a.sh.visible=false;const close=L<13;
  X.to(h[0],h[1]-9,3.6);[[X.dax,-1.7,-7.8],[X.mage,1.7,-8.4]].forEach(([a,x,z])=>a&&X.send(a,h[0]+x,h[1]+z,3.8));X.shot=()=>[V(h[0]+(P?1.2:2.4),P?2.0:1.6,h[1]-(P?15.5:14)),V(h[0],1.7,h[1])];X.camera(0,true);X.shout(LINES.laby2);await E.wait(1.7);if(run!==r)return;
  const g=r.G;g.way=null;g.pos.x=h[0];g.pos.z=h[1]+1.2;for(const a of[me,X.dax,X.mage])if(a){a.go=null;if(close)a.yaw=Math.PI;else X.face(a,g);X.rest(a,.15)}
  await swing(r,LINES[close?'laby3':'catch3'],true);if(run!==r)return;const c=F().chase;c.n=3;c.s=0;delete c.at;delete c.dk;stop();H.fight('giant3',close)}
 // ---- a dead end: they were waiting for that
 async function trap(q){const r=run,me=X.me,P=tall();r.on=false;H.on();keepAt();const d=V(q[2]-q[0],0,q[3]-q[1]).normalize(),s=V(-d.z,0,d.x),L=await Promise.all([-.75,.75].map(k=>H.make('knight',q[0]+d.x*7.4+s.x*k,q[1]+d.z*7.4+s.z*k,Math.atan2(-d.x,-d.z))));if(run!==r)return L.forEach(H.drop);r.trap=L;
  L.forEach((a,i)=>{H.mist(a,14);X.send(a,q[0]+d.x*3.3+s.x*(i?.75:-.75),q[1]+d.z*3.3+s.z*(i?.75:-.75),2.6)});me.v=0;for(const a of[me,X.dax,X.mage])if(a){a.go=null;a.yaw=Math.atan2(d.x,d.z);X.rest(a,.15)}
  X.put(me,q[0],q[1],me.yaw);[[X.dax,-.95],[X.mage,.95]].forEach(([a,k])=>a&&X.put(a,q[0]+s.x*k-d.x*.5,q[1]+s.z*k-d.z*.5,me.yaw));X.shot=()=>[V(q[0]-d.x*1.6+s.x*.35,P?2.3:2.0,q[1]-d.z*1.6+s.z*.35),V(q[0]+d.x*4.4,1.0,q[1]+d.z*4.4)];X.camera(0,true);E.sfx('clank',1,.8);X.shout(LINES.laby1);await E.wait(2.0);if(run!==r)return;E.sfx('ghost',.9,1.1);await E.wait(.35);if(run!==r)return;
  const i=I().dead.indexOf(q);F().chase.at=[q[2],q[3],Math.atan2(d.x,d.z)];stop();H.fight('mazeK',false,()=>{const c=F().chase;if(c)(c.dk??={})[i]=1})}
 // a ghost swims through the stone, straight at you, and draws back when it has had its bite
 function haunt(r,a,d){a.hv+=d;const e_=X.eye();a.root.visible=a.sh.visible=far(a.pos.x,a.pos.z,e_.x,e_.z)>1.7;const m=X.me.pos,L=far(a.pos.x,a.pos.z,m.x,m.z);a.lift=a.y=.18+.12*Math.sin(a.hv*2.4);if(a.wait>0){a.wait-=d;if(a.back){const k=Math.min(1,d*1.8);a.pos.x+=a.back[0]*d*4.2;a.pos.z+=a.back[1]*d*4.2;if(a.wait<4)a.back=null}return}
  if(L>26){const q=behind(16);a.pos.x=q[0]+rnd(-3,3);a.pos.z=q[1]+rnd(-3,3)}const v=L<3.5?4.05:3.0;a.pos.x+=(m.x-a.pos.x)/L*v*d;a.pos.z+=(m.z-a.pos.z)/L*v*d;a.yaw=Math.atan2(m.x-a.pos.x,m.z-a.pos.z);E.play(a,'Run',{fade:.2,speed:1});if(L<6&&!a.near){a.near=1;E.sfx('ghost',.7,1.3);if(!r.tellG){r.tellG=1;X.shout(LINES.laby4)}}
  if(L<.85&&r.safe<=0){r.safe=2;a.near=0;a.wait=6.5;for(const o of r.gh)if(o!==a)o.wait=Math.max(o.wait,3.2);a.back=[(a.pos.x-m.x)/L,(a.pos.z-m.z)/L];pain(.06);E.flash('#7fd8ff',.35);E.sfx('hurt',.8);E.sfx('ghost',.8,1.5);X.quake(.12);r.slow=.6;E.say('The ghost got you!',1.3)}}
 function tick(d){const r=run;if(!r?.on)return;X.marksOff();if(X.busy||X.mode!=='walk')return;d=Math.min(d,.05);r.t+=d;r.safe-=d;r.slow=Math.max(0,(r.slow??0)-d);const m=X.me.pos,h=I().hall,g=r.G;
  const y_=X.eye();g.root.visible=far(g.pos.x,g.pos.z,y_.x,y_.z)>1.9;const e=far(g.pos.x,g.pos.z,m.x,m.z),L=g.way?.length?Math.max(e,len(g.way,g.pos.x,g.pos.z)):e;if(m.z<h[1]-3.6)return out(L);
  for(const a of r.gh)haunt(r,a,d);if((r.wait-=d)>0)return;
  if(e<2.3&&H.clear(g,m.x,m.z))return caught();
  // it is a little slower than you are, but it never loses the way. Far behind it breaks into long strides
  H.walkTo(g,m.x,m.z,L>17?5.4:L>10?3.95:3.55,d);r.st+=d;if(r.st>(L>17?.42:.55)){r.st=0;const k=Math.max(0,1-L/24);E.sfx('slam',.10+.5*k,.55);if(k>.3)X.quake(.045*k)}
  for(const[i,q]of I().dead.entries())if(!F().chase.dk?.[i]&&far(q[0],q[1],m.x,m.z)<1.35)return trap(q)}
 return{start,intro,stop,tick,get on(){return!!run},get playing(){return!!run?.on},get slow(){return run?.slow>0},get debug(){return run}}}
