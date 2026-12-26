// The stranger who follows them around before anybody knows her name. She is never on the path: she stands close behind a tree or a corner, mostly behind
// them or at the edge of the picture, with half of her showing, and goes round her cover as they move, so that it always stays between them.
// Looked at for a moment, or walked up to, she slips back behind it or runs off, and is gone.
// env: {cam, me(), top(x,z), ground(x,z), room(x,z), put(x,z,yaw), clip(name,speed), show(bool), look(bool)}
const rnd=(a,b)=>a+Math.random()*(b-a);
const tmp=[];
// how far away the first thing on the line from c to that point is (Infinity: nothing in between)
const shotAt=(T,root,c,x,y,z)=>{const d=new T.Vector3(x-c.x,y-c.y,z-c.z),L=d.length(),R=new T.Raycaster(new T.Vector3(c.x,c.y,c.z),d.divideScalar(L),.3,L-.05);tmp.length=0;root.traverseVisible(o=>{if(o.isMesh&&!o.isSkinnedMesh)tmp.push(o)});const q=R.intersectObjects(tmp,false)[0];return q?Math.hypot(q.point.x-c.x,q.point.z-c.z):Infinity};
// is that point in plain sight?
export const sight=(...q)=>shotAt(...q)===Infinity;
export function makeSpy(T,env){
 const v=new T.Vector3(),f=new T.Vector3();let st='off',x=0,z=0,yaw=0,T0=0,seen=0,o={},hid=0,C=null,gap=.6,sd=1,w=0,tick_=0,head=false,bare=false,out=0,to=null,then=null,sp=1,clip_='',runs=0;
 const hyp=Math.hypot,see=(c,X,Y,Z)=>shotAt(T,env.root,c,X,Y,Z)===Infinity;
 const inView=(X,Z,m=.92)=>{v.set(X,env.ground(X,Z)+1.3,Z).project(env.cam);return v.z<1&&Math.abs(v.x)<m&&Math.abs(v.y)<.95};
 // where she is looked at from: the camera, or, while they look the other way, the place where it would be if they turned round
 const eye=(X,Z)=>{if(inView(X,Z,1.15))return env.cam.position;const p=env.me(),L=hyp(X-p.x,Z-p.z)||1;return{x:p.x-(X-p.x)/L*4.4,y:env.ground(p.x,p.z)+2.3,z:p.z-(Z-p.z)/L*4.4}};
 // any open, fairly level ground will do, as long as nobody can walk there: beside the path, or flat against a wall
 const stand=(X,Z)=>{const g=env.ground(X,Z);if(!Number.isFinite(g)||env.room(X,Z)>.30)return false;for(const[a,b]of[[0,0],[.2,0],[-.2,0],[0,.2],[0,-.2]])if(env.top(X+a,Z+b)>g+.35||Math.abs(env.ground(X+a*2,Z+b*2)-g)>.5)return false;return true};
 const place=(c,W)=>{const L=hyp(C.x-c.x,C.z-c.z)||1,a=(C.x-c.x)/L,b=(C.z-c.z)/L;return[C.x+a*gap-b*sd*W,C.z+b*gap+a*sd*W]};
 // head: her face can be seen. bare: so can the shoulder that ought to be behind the cover
 const look=(c,X,Z)=>{const L=hyp(X-c.x,Z-c.z)||1,a=(X-c.x)/L,b=(Z-c.z)/L,g=env.ground(X,Z);return[see(c,X-b*sd*.08,g+1.55,Z+a*sd*.08),see(c,X+b*sd*.26,g+1.05,Z-a*sd*.26)]};
 function find(){const p=env.me();env.cam.getWorldDirection(f);const w0=Math.atan2(f.x,f.z),edge=o.edge??Math.random()<.4;
  for(let k=0;k<30;k++){const s=Math.random()<.5?1:-1,a=w0+s*(edge?rnd(.18,.85):rnd(1.1,3.1)),r=rnd(...o.r),X=p.x+Math.sin(a)*r,Z=p.z+Math.cos(a)*r;if(!stand(X,Z)||Math.abs(env.ground(X,Z)-env.ground(p.x,p.z))>1.9)continue;const iv=inView(X,Z,1.15);if(edge?!inView(X,Z,.9)||Math.abs(v.x)<.34:iv)continue;
   const c=eye(X,Z),g=env.ground(X,Z),L=hyp(X-c.x,Z-c.z),q=shotAt(T,env.root,c,X,g+1.5,Z);if(L-q>2.4||L-q<.25)return null;const a_=(X-c.x)/L,b_=(Z-c.z)/L;if(shotAt(T,env.root,c,X,g+.9,Z)<q-1.5)return null;
   C={x:c.x+a_*q,z:c.z+b_*q};gap=L-q;for(const e of[.45,.7,1])if(e<gap&&stand(C.x+a_*e,C.z+b_*e)){gap=e;break}
   for(const t of Math.random()<.5?[1,-1]:[-1,1]){sd=t;for(let W=.12;W<1.7;W+=.14){const[A,B]=place(c,W);if(!stand(A,B))break;const[h,n]=look(c,A,B);if(h){if(n)break;w=W;return[A,B]}}}return null}return null}
 const play=(n,s=1)=>{if(clip_!==n){clip_=n;env.clip(n,s)}},go=(P,s,n,g)=>{to=P;sp=s;then=g;play(n,n==='Run'?1.1:.85)},end=()=>{st='off';env.show(false);env.look(false);o.done?.(hid)};
 const vis=()=>inView(x,z)&&see(env.cam.position,x,env.ground(x,z)+1.4,z);
 // away from them, never across the path, best to where something hides her again
 function flee(any){const p=env.me(),dx=x-p.x,dz=z-p.z,D=hyp(dx,dz)||1;let b=null;for(let k=0;k<140;k++){const a=Math.atan2(dx,dz)+rnd(-1.35,1.35)*(any?1.25:1),r=rnd(3,o.run??10),X=x+Math.sin(a)*r,Z=z+Math.cos(a)*r;if(any?env.room(X,Z)>.6||!Number.isFinite(env.ground(X,Z)):!stand(X,Z))continue;const n=Math.ceil(r/.3);let ok=true,g=env.ground(x,z);for(let i=1;i<=n&&ok;i++){const A=x+(X-x)*i/n,B=z+(Z-z)*i/n,h=env.ground(A,B);ok=env.room(A,B)<.6&&env.top(A,B)<h+(any?.6:.35)&&Math.abs(h-g)<(any?.75:.35);g=h}if(!ok)continue;const s=(hyp(X-p.x,Z-p.z)-D)-r*.3+rnd(0,2);if(!b||s>b[0])b=[s,X,Z]}return b&&b[1]!==undefined?[b[1],b[2]]:null}
 // nowhere left to go and somebody right in front of her: a puff of violet smoke, and she is not there any more
 const poof=()=>{env.poof?.(x,z);end()};
 const run=()=>{const R=flee()??flee(true);if(!R||runs++>7)return near()?poof():duck();st='run';if(runs===1)o.start?.();go(R,o.fast??5.6,'Run',()=>vis()?run():end())};
 const duck=()=>{st='duck';T0=0;const P=place(eye(x,z),0);go(stand(...P)?P:[x,z],2.2,'Walk',()=>play('Idle'))};
 const leave=()=>{hid=seen>.5?1:0;env.look(false);runs=0;vis()&&(near()||Math.random()<.35)?run():duck()},near=()=>{const p=env.me();return hyp(p.x-x,p.z-z)<(o.near??9)},close=()=>{const p=env.me();return hyp(p.x-x,p.z-z)<5};
 return{get st(){return st},get at(){return[x,z]},get seen(){return seen},get bare(){return bare},get head(){return head},get w(){return w},
  start(q){o=q;const P=find();if(!P)return false;const c=eye(...P),H=place(c,0);[x,z]=stand(...H)?H:P;const p=env.me();yaw=Math.atan2(p.x-x,p.z-z);seen=hid=out=tick_=0;head=bare=false;clip_='';env.put(x,z,yaw,true);env.show(true);env.look(true);T0=0;st='peek';go(P,.85,'Walk',()=>play('Idle'));return true},
  off(){if(st!=='off'){st='off';env.show(false);env.look(false)}},
  tick(d){if(st==='off')return;T0+=d;tick_-=d;const p=env.me();
   if(st==='peek'){if(tick_<=0){tick_=.22;const c=eye(x,z);[head,bare]=look(c,x,z);if(bare)w=Math.max(0,w-.16);else if(!head)w=Math.min(1.8,w+.10);out=bare?out+.22:Math.max(0,out-.08);const P=place(c,w);if(hyp(P[0]-x,P[1]-z)>.05&&stand(...P))go(P,bare?1.5:.9,'Walk',()=>play('Idle'))}
    if(head&&inView(x,z))seen+=d;if(near()||seen>(o.hold??2)||out>.8||T0>(o.wait??14))leave()}
   else if(st==='duck'&&T0>.5&&tick_<=0){tick_=.2;if(!vis())return end();if(T0>1.6||close())run()}
   if(to){const L=hyp(to[0]-x,to[1]-z),s=sp*d;if(L<=s){[x,z]=to;to=null;then?.()}else{x+=(to[0]-x)/L*s;z+=(to[1]-z)/L*s}if(st==='off')return}
   const W=st==='run'&&to?Math.atan2(to[0]-x,to[1]-z):Math.atan2(p.x-x,p.z-z);yaw+=Math.atan2(Math.sin(W-yaw),Math.cos(W-yaw))*(1-Math.exp(-d*12));env.put(x,z,yaw)}}}
