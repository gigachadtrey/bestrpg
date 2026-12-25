// The king's sword, made to sit in Owen's sword hand: the blade runs along +y, the pommel is just below 0. It takes the place of the fork sword while it is equipped
import * as T from 'three';
const M=(c,e=0,f=false)=>new T.MeshLambertMaterial({color:c,emissive:e,flatShading:f});
export function kingSword(){
 const g=new T.Group(),steel=M(0xdfe6f4,0x20242e,true),gold=M(0xe2aa3e,0x3a2404,true),blue=M(0x24407e,0x060c1c),ruby=M(0xd01c38,0x5a0412,true),add=(ge,m,x=0,y=0,z=0)=>{const o=new T.Mesh(ge,m);o.position.set(x,y,z);o.frustumCulled=false;g.add(o);return o};
 // blade: a long diamond section, straight for most of its length and then coming to a point; a gold line runs down the lower half
 const W=.050,D=.013,R=[[.115,.92],[.16,1],[.70,.90],[1.04,.72],[1.225,.02]],P=[],face=(...q)=>{for(const i of[0,1,2,0,2,3])P.push(...q[i])};
 for(let i=0;i<R.length-1;i++)for(let k=0;k<4;k++){const c=(r,j)=>{const a=j*Math.PI/2;return[Math.sin(a)*D*r[1],r[0],Math.cos(a)*W*r[1]]};face(c(R[i],k),c(R[i],k+1),c(R[i+1],k+1),c(R[i+1],k))}
 const b=new T.BufferGeometry();b.setAttribute('position',new T.Float32BufferAttribute(P,3));b.computeVertexNormals();add(b,steel);add(new T.BoxGeometry(.030,.46,.010),gold,0,.36,0);
 // guard with two horns that turn up, a ruby in the middle, blue grip with gold rings, and a small crown for a pommel
 add(new T.BoxGeometry(.044,.040,.23),gold,0,.092,0);for(const s of[-1,1]){add(new T.ConeGeometry(.024,.10,6),gold,0,.135,s*.118).rotation.x=s*.42;add(new T.OctahedronGeometry(.017),gold,0,.075,s*.125)}
 for(const s of[-1,1])add(new T.OctahedronGeometry(.026),ruby,s*.018,.096,0);add(new T.CylinderGeometry(.017,.020,.24,10),blue,0,-.045,0);for(const y of[.045,-.045,-.135])add(new T.CylinderGeometry(.0225,.0225,.014,10),gold,0,y,0);
 add(new T.CylinderGeometry(.036,.024,.036,10),gold,0,-.176,0);for(let k=0;k<5;k++){const a=k*Math.PI*2/5,c=add(new T.ConeGeometry(.0115,.040,5),gold,Math.sin(a)*.028,-.210,Math.cos(a)*.028);c.rotation.x=Math.PI}add(new T.SphereGeometry(.019,10,8),ruby,0,-.200,0);
 g.steel=steel;return g}
