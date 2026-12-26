// What lies behind the door at the end of a chase course. The next course is moved so that it begins right behind the doorway: you look into it while
// you fight in front of it, and you run on into it. k: which hall, 0 the gallery's, 1 the cellar's, 3 the maze's
let undo=null;const DOOR=178.35;
export function shutNext(){undo?.();undo=null}export const nextOpen=()=>!!undo;
export async function openNext(A,k,get){shutNext();if(!A?.dyn||!(k===0||k===1||k===3))return;const flight=A.name==='flight';if(flight===(k===3))return;
 // where the doorway is, seen from the area you are in
 const end=flight?A.info.lanes[k].p.at(-1):null,door=flight?[end[0],end[1],88-DOOR]:[A.info.hall[0],0,A.info.hall[2]-.35],exit=flight?A.dyn['exit'+k]:A.dyn.exit;
 if(k===0){const g=A.dyn.act1,p=A.info.lanes[1].p[0];g.position.set(door[0]-p[0],door[1]-p[1],door[2]-p[2]);g.visible=true;exit.visible=A.dyn.entry1.visible=false;undo=()=>{A.dyn.entry1.visible=true;g.position.set(0,0,0);g.visible=false;exit.visible=true};return}
 const mine={};undo=()=>{mine.off=true};let N;try{N=await get(k===1?'laby':'flight')}catch(e){console.warn('next room',e);return}if(mine.off||N===A)return;const r=N.root,p=k===1?[-12,0,8+(N.info.half??3.2)]:N.info.lanes[2].p[0];
 const seen=[];if(k===3)for(let i=0;i<4;i++){const g=N.dyn['act'+i];seen.push([g,g.visible]);g.visible=i===2}
 A.root.add(r);r.rotation.set(0,0,0);r.position.set(door[0]-p[0],door[1]-p[1],door[2]-p[2]);r.visible=true;exit.visible=false;const en=k===3?N.dyn.entry2:null;if(en)en.visible=false;N.tick?.(0);
 undo=()=>{exit.visible=true;if(en)en.visible=true;for(const[g,v]of seen)g.visible=v;if(r.parent===A.root){A.root.remove(r);r.visible=false;r.position.set(0,0,0)}}}
