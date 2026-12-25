// The stranger who follows them around before anybody knows her name. She stands behind a corner that hides her from the camera, leans out, watches,
// and runs for the next hiding place when she is noticed. It works anywhere: the hiding places are looked up in the height map of the area.
// env: {cam, top(x,z), ground(x,z), room(x,z), put(x,z,yaw), clip(name,speed), show(bool), look(bool)}
const rnd=(a,b)=>a+Math.random()*(b-a);
// is that point in plain sight? asks the scenery itself, leaves and all
const tmp=[];export function sight(T,root,c,x,y,z){const d=new T.Vector3(x-c.x,y-c.y,z-c.z),L=d.length(),R=new T.Raycaster(c.clone(),d.divideScalar(L),.3,L-.05);tmp.length=0;root.traverseVisible(o=>{if(o.isMesh&&!o.isSkinnedMesh)tmp.push(o)});return!R.intersectObjects(tmp,false).length}
export function makeSpy(T,env){
 const v=new T.Vector3(),f=new T.Vector3();let st='off',x=0,z=0,yaw=0,path=[],T0=0,seen=0,P=null,H=null,o={},hid=0;
 const eye=()=>env.cam.position,open=(X,Y,Z)=>{const c=eye(),L=Math.hypot(X-c.x,Z-c.z),n=Math.ceil(L/.16);for(let i=2;i<n-1;i++){const q=i/n;if(env.top(c.x+(X-c.x)*q,c.z+(Z-c.z)*q)>c.y+(Y-c.y)*q)return false}return true};
 const side=(X,Z)=>{const c=eye(),L=Math.hypot(X-c.x,Z-c.z)||1;return[-(Z-c.z)/L,(X-c.x)/L]};
 // she may leave the path: any open, fairly level ground will do
 const stand=(X,Z)=>{const g=env.ground(X,Z);if(!Number.isFinite(g))return false;for(const[a,b]of[[0,0],[.22,0],[-.22,0],[0,.22],[0,-.22]]){if(env.top(X+a,Z+b)>g+.3)return false;if(Math.abs(env.ground(X+a*2,Z+b*2)-g)>.45)return false}return true};
 const inView=(X,Z,m=.8)=>{v.set(X,env.ground(X,Z)+1.3,Z).project(env.cam);return v.z<1&&Math.abs(v.x)<m&&v.y<(o.up??.72)&&v.y>(o.down??-.5)};
 // people standing in front of her would spoil it
 const clearOf=(X,Z)=>{const c=eye(),L=Math.hypot(X-c.x,Z-c.z),a=(X-c.x)/L,b=(Z-c.z)/L;return env.shy().every(p=>{const u=(p.x-c.x)*a+(p.z-c.z)*b;return u<0||Math.abs(-(p.x-c.x)*b+(p.z-c.z)*a)/Math.max(u,.5)>(u<L?.085:.04)})};
 const sees=(X,Z)=>{const g=env.ground(X,Z);return env.sees(X,g+1.55,Z)&&env.sees(X,g+1.05,Z)},unseen=(X,Z)=>{const g=env.ground(X,Z),[a,b]=side(X,Z);return[[-.3,1.1],[.3,1.1],[0,1.7]].every(([s,y])=>!env.sees(X+a*s,g+y,Z+b*s))};
 // cheap looks at the height map first; the scenery itself is asked about one good place per frame
 function find(){const c=eye();env.cam.getWorldDirection(f);const w=Math.atan2(f.x,f.z);
  for(let k=0;k<12;k++){const a=w+rnd(-.7,.7),r=rnd(...o.r),X=c.x+Math.sin(a)*r,Z=c.z+Math.cos(a)*r;if(!inView(X,Z)||!stand(X,Z))continue;if(!unseen(X,Z))return null;
   const[n,m]=side(X,Z);for(const s of Math.random()<.5?[1,-1]:[-1,1])for(let q=.2;q<3.2;q+=.12){const A=X+n*s*q,B=Z+m*s*q;if(!stand(A,B))break;if(sees(A,B)){const E_=[A+n*s*.06,B+m*s*.06];if(!inView(...E_)||!clearOf(...E_))break;return{H:[X,Z],P:E_}}}
   return null}return null}
 // somewhere else to vanish: better if the way there leads across the open, so that you see her run
 const free=(X,Z,X2,Z2)=>{const L=Math.hypot(X2-X,Z2-Z),n=Math.ceil(L/.3)||1;let g=env.ground(X,Z);for(let i=1;i<=n;i++){const a=X+(X2-X)*i/n,b=Z+(Z2-Z)*i/n,h=env.ground(a,b);if(env.top(a,b)>h+.3||Math.abs(h-g)>.3)return false;g=h}return true};
 function flee(){const L=[],from=o.from?.();for(let k=0;k<160;k++){const a=rnd(0,6.283),r=rnd(3,o.run??10),X=x+Math.sin(a)*r,Z=z+Math.cos(a)*r;if(!stand(X,Z)||!free(x,z,X,Z))continue;const far=from?Math.hypot(X-from.x,Z-from.z)-Math.hypot(x-from.x,z-from.z):0;if(far<-1)continue;L.push([far*.12+(inView((x+X)/2,(z+Z)/2,.95)?1:0)-r*.05,X,Z])}L.sort((a,b)=>b[0]-a[0]);
  for(const[,X,Z]of L.slice(0,10))if(!inView(X,Z,1.05)||unseen(X,Z))return[X,Z];return null}
 const go=(L,sp,n,then)=>{path=[...L];go.sp=sp;go.then=then;env.clip(n,n==='Run'?1.1:.8);st='move'},aim=()=>{const p=o.from?.()??eye();yaw=Math.atan2(p.x-x,p.z-z)};
 const run=(R,n=0)=>go([R],o.fast??5.6,'Run',()=>{const g=env.ground(x,z);if(n<4&&inView(x,z,1)&&env.sees(x,g+1.4,z)){const Q=flee();if(Q)return run(Q,n+1)}end()});
 const end=()=>{st='off';env.show(false);o.done?.(hid)};
 return{get st(){return st},get at(){return[x,z]},get seen(){return seen},
  start(q){o=q;const s=find();if(!s)return false;({P,H}=s);[x,z]=H;aim();seen=hid=0;env.put(x,z,yaw,true);env.show(true);T0=0;go([P],.85,'Walk',()=>{st='peek';aim();env.clip('Idle');T0=0});return true},
  off(){if(st!=='off'){st='off';env.show(false)}},
  tick(d){if(st==='off')return;T0+=d;const vis=inView(x,z,.92)&&open(x,env.ground(x,z)+1.5,z);if(vis)seen+=d;const from=o.from?.(),near=from&&Math.hypot(from.x-x,from.z-z)<(o.near??0);
   if(st==='move'){const[X,Z]=path[0],L=Math.hypot(X-x,Z-z),s=go.sp*d;if(L<=s){[x,z]=path.shift();if(!path.length)go.then()}else{x+=(X-x)/L*s;z+=(Z-z)/L*s;const w=go.sp<1.2&&T0<9?yaw:Math.atan2(X-x,Z-z);yaw+=Math.atan2(Math.sin(w-yaw),Math.cos(w-yaw))*(1-Math.exp(-d*12))}}
   else if(st==='peek'){aim();env.look(true);if(near||st==='peek'&&seen>(o.hold??2.4)||T0>(o.wait??12)){hid=seen>.5?1:0;env.look(false);const R=o.calm?null:flee();if(R&&hid){o.start?.();run(R)}else{const back=()=>go([H],o.calm?1.1:2.2,o.calm?'Walk':'Run',()=>{st='wait';T0=0;env.clip('Idle')});back()}}}
   else if(st==='wait'&&(T0>1.2||!vis))return end();
   env.put(x,z,yaw)}}}
