// Riding. The horse is hired in Sunwell, waits on the map wherever he gets off, and walks home by itself when he goes in somewhere.
// F.horse: [x, z, yaw] while it is out on the map. F.riding: he is on it
import * as T from 'three';
const V=(x,y,z)=>new T.Vector3(x,y,z),qa=new T.Quaternion(),qb=new T.Quaternion(),qr=new T.Quaternion(),va=V(),vb=V(),vc=V(),off=V();
export function makeHorse(X){let h=null,k=0,want=0,seen=null,hoof=0;
 const on=()=>!!X.F.riding;
 // turns a bone so that it points where we want, in the space of the rider. w: how much of the pose is used
 function aim(a,b,c,x,y,z,w){const B=a.bone(b),C=a.bone(c);if(!B||!C)return;B.updateWorldMatrix(true,true);B.getWorldPosition(va);C.getWorldPosition(vb).sub(va).normalize();vc.set(x,y,z).normalize().applyQuaternion(a.root.quaternion);qa.setFromUnitVectors(vb,vc);qr.identity().slerp(qa,w);B.getWorldQuaternion(qb);qb.premultiply(qr);B.parent.getWorldQuaternion(qa).invert();B.quaternion.copy(qa.multiply(qb))}
 function pose(a,w){if(w<.01)return;for(const[s,n]of[[1,'L'],[-1,'R']]){aim(a,'thigh.'+n,'shin.'+n,.62*s,-.50,.74,w);aim(a,'shin.'+n,'foot.'+n,-.10*s,-1,-.30,w);aim(a,'foot.'+n,'toe.'+n,.18*s,-.22,1,w);aim(a,'upperarm.'+n,'forearm.'+n,.24*s,-.92,.34,w);aim(a,'forearm.'+n,'hand.'+n,-.24*s,.02,1,w)}
  for(let i=0;i<5;i++)for(const n of['L','R']){const c=a.bone(`coat${i}0.${n}`);if(!c)break;c.updateWorldMatrix(true,false);c.getWorldPosition(va).sub(a.root.position);vc.copy(va).applyQuaternion(qa.copy(a.root.quaternion).invert());const l=Math.hypot(vc.x,vc.z)||1;aim(a,`coat${i}0.${n}`,`coat${i}1.${n}`,vc.x/l*.9,-.62,vc.z/l*.9-.25,w)}}
 async function bring(){if(h){X.drop(h);h=null}const A=X.A;if(A.name!=='map'&&X.F.horse){X.F.horse=null;X.F.riding=0;k=want=0}const town=A.name==='oasis',f=X.F.horse;if(!town&&!(A.name==='map'&&f))return;
  h=X.person(await X.model('horse'),'horse',{name:'Horse',size:town?1:.42});h.root.scale.setScalar(h.size);if(town)X.put(h,8.75,18.9,Math.PI);else X.put(h,...f);X.play(h,'Idle',{fade:0});h.y=h.pos.y;seen=A;if(on()){k=want=1;X.me.pos.x=h.pos.x;X.me.pos.z=h.pos.z;X.me.yaw=X.me.root.rotation.y=h.yaw}}
 const pals=v=>{for(const a of[X.dax,X.mage])if(a){a.root.visible=v;if(a.sh)a.sh.visible=v}};
 function mount(){const{me,F}=X;if(!h)return;F.riding=1;want=1;me.yaw=h.yaw;off.copy(me.pos).sub(h.pos);k=0;E('swing',.4,.8);E('step0',.7,.6);X.music('ride');X.refresh();X.save()}
 function dismount(){const{me,F,A}=X;if(!h)return;F.riding=0;want=0;k=0;const s=Math.sin(h.yaw),c=Math.cos(h.yaw);F.horse=[+h.pos.x.toFixed(2),+h.pos.z.toFixed(2),+h.yaw.toFixed(2)];let p=[h.pos.x+c*.52,h.pos.z-s*.52];if(A.dist(...p)<.2)p=[h.pos.x-c*.52,h.pos.z+s*.52];X.put(me,...p,h.yaw);X.rest(me,.2);for(const[a,i]of[[X.dax,1],[X.mage,2]])if(a)X.put(a,p[0]-s*.5*i+c*.3*(i-1),p[1]-c*.5*i-s*.3*(i-1),h.yaw);pals(true);X.play(h,'Idle',{fade:.25});h.v=0;E('step1',.6,.7);X.music('map');X.refresh();X.save()}
 const E=(...q)=>X.sfx(...q);
 // called after everybody has moved: the horse goes where he goes, and he sits where the saddle is
 function tick(d){if(!h||seen!==X.A)return;const{me}=X;k+=(want-k)*(1-Math.exp(-d*9));if(want-k<.01&&want)k=1;
  if(on()){pals(false);if(k<1){me.pos.x=h.pos.x;me.pos.z=h.pos.z;me.yaw=h.yaw}h.pos.x=me.pos.x;h.pos.z=me.pos.z;h.yaw=me.yaw;const v=X.mode==='walk'?me.v||0:0,n=v<.2?'Idle':v<3.6?'Walk':'Run';if(h.clip!==n&&h.clip!=='Raise'||h.clip==='Raise'&&(h.raise-=d)<0)X.play(h,n,{fade:.22,speed:1});if(n!=='Idle'&&h.acts[n])h.acts[n].timeScale=n==='Walk'?v/1.55:Math.min(1.35,v/6.4);
   if(v>.2&&(hoof+=v*d)>(n==='Run'?.62:.50)){hoof=0;E('hoof',n==='Run'?.5:.3,.9+Math.random()*.2);if(n==='Run'&&Math.random()<.5)X.puff(h.pos.x,h.y+.05,h.pos.z,.28,h.pos.x>35?0xd8b888:0xb8c8a0)}X.F.horse=[+h.pos.x.toFixed(2),+h.pos.z.toFixed(2),+h.yaw.toFixed(2)]}
  h.y+=(X.A.height(h.pos.x,h.pos.z)-h.y)*(1-Math.exp(-d*14));h.pos.y=h.y;h.root.rotation.y+=X.turn(h.root.rotation.y,h.yaw)*(1-Math.exp(-d*(on()?8:11)));X.blend(h,d);h.mx.update(d);
  const s=.60+.40*X.A.sun(h.pos.x,h.pos.z);h.sh.position.set(h.pos.x,h.y+.02,h.pos.z);h.sh.scale.set(1.3*h.size,2.9*h.size,1);h.sh.rotation.z=h.root.rotation.y;h.mat.color.copy(h.base).multiplyScalar(s);
  if(on()){h.root.updateMatrixWorld(true);const b=h.bone('hips');b.getWorldPosition(va);const z=h.size,yaw=h.root.rotation.y;const y=va.y+(.335-.90)*z;me.root.rotation.y=yaw;me.root.position.set(h.pos.x-Math.sin(yaw)*.02*z,y,h.pos.z-Math.cos(yaw)*.02*z);if(k<1){me.root.position.x+=off.x*(1-k);me.root.position.z+=off.z*(1-k);me.root.position.y=h.y+(y-h.y)*k+Math.sin(k*Math.PI)*.22}me.root.updateMatrixWorld(true);pose(me,k);me.sh.position.y=-99}}
 return{bring,tick,mount,dismount,get on(){return on()},get h(){return h},rear(){if(h&&h.clip!=='Raise'){h.raise=2;X.play(h,'Raise',{once:true,fade:.12});E('neigh',.9)}}}}
