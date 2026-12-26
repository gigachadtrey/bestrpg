// The title screen's Options page, and the note that the whole game is on this device.
import {offline} from './offline.js';import {win} from './signin.js';
const el=(t,p={},...k)=>{const e=Object.assign(document.createElement(t),p);e.append(...k);return e};
// sections: [[title, rows]]. A row: {n, tip, get, set, list:[[value,label]]}, or {n, tip, get, set, range:true} for 0 to 100. tip may be a function
export function optionsPage({sections,sfx,watch}){return new Promise(ok=>{const rows=[];let shut=false;
 const back=el('button',{className:'go',textContent:'Back',onclick:()=>{sfx('back');end()}});
 const row=o=>{const id='op-'+rows.length,note=el('small',{id:id+'t'}),name=el('b',{id,textContent:o.n});let ctl,sync;
  if(o.range){const i=el('input',{type:'range',min:0,max:100,step:5}),v=el('output',{});i.setAttribute('aria-labelledby',id);i.oninput=()=>{o.set(+i.value);sync()};i.onchange=()=>o.try?.();ctl=el('span',{className:'vol'},i,v);sync=()=>{const n=o.get();i.value=n;i.style.setProperty('--v',n+'%');v.textContent=n?n+'%':'Off'};ctl.main=()=>i}
  else{const B=o.list.map(([k,t])=>{const b=el('button',{textContent:t,onclick:()=>{if(k===o.get())return;sfx('pick');o.set(k);all()}});b.k=k;return b});ctl=el('span',{className:'seg',role:'group'},...B);ctl.setAttribute('aria-labelledby',id);sync=()=>B.forEach(b=>b.setAttribute('aria-pressed',b.k===o.get()));ctl.main=()=>B.find(b=>b.k===o.get())??B[0];ctl.turn=d=>{const n=B[B.indexOf(ctl.main())+d];if(n){n.click();ctl.main().focus()}}}
  const r=el('div',{className:'r'+(o.list?.length>2?' wide':'')},el('span',{className:'n'},name,note),ctl);r.ctl=ctl;r.sync=()=>{note.textContent=typeof o.tip==='function'?o.tip():o.tip??'';sync()};rows.push(r);return r};
 const all=()=>rows.forEach(r=>r.sync()),box=el('div',{id:'options',role:'dialog',ariaModal:'true',ariaLabel:'Options'},el('div',{className:'win'},el('header',{},el('h1',{textContent:'Options'}),back),el('div',{className:'in'},...sections.map(([t,L])=>el('section',{},el('h2',{textContent:t}),...L.map(row))))));
 const un=watch?.(all),end=()=>{if(shut)return;shut=true;removeEventListener('keydown',key,true);un?.();box.remove();ok()};
 const key=e=>{if(e.ctrlKey||e.metaKey||e.altKey)return;e.stopImmediatePropagation();const k=e.key.length===1?e.key.toLowerCase():e.key,a=document.activeElement,i=rows.findIndex(r=>r.contains(a)),go=n=>{const L=[back,...rows.map(r=>r.ctl.main())];const t=L[(n+L.length)%L.length];t.focus();t.scrollIntoView({block:'nearest'});sfx('move')};
  if(k==='Escape'||k==='x'){e.preventDefault();if(!e.repeat){sfx('back');end()}}else if(k==='ArrowDown'||k==='s'){e.preventDefault();go(i+2)}else if(k==='ArrowUp'||k==='w'){e.preventDefault();go(i)}
  else if(/^(ArrowLeft|ArrowRight|a|d)$/.test(k)){if(i<0||!rows[i].ctl.turn){if(i>=0&&k.length===1){const n=rows[i].ctl.main();n.value=+n.value+(k==='a'?-5:5);n.oninput()}return}e.preventDefault();rows[i].ctl.turn(/Left|^a$/.test(k)?-1:1)}
  else if(k==='z'){e.preventDefault();if(!e.repeat&&a?.tagName==='BUTTON')a.click()}else if(e.repeat&&(k==='Enter'||k===' '))e.preventDefault()};
 addEventListener('keydown',key,true);document.body.append(box);all();back.focus({preventScroll:true})})}

// said once, the first time the player walks into another room or place after the last file has arrived
export const savedBox=({sfx})=>new Promise(ok=>{const b=win('Ready to play offline',sfx,()=>{un();ok()}),go=el('button',{className:'go',textContent:'Keep playing',onclick:()=>{sfx('pick');b.end()}}),add=el('button',{textContent:'Add to Home Screen',onclick:()=>{sfx('pick');offline.ask?.()}}),how=el('p'),draw=()=>{add.hidden=!offline.ask;how.textContent=offline.there||offline.ask?'':offline.how+(offline.ios?' That icon keeps its own copy, so leave it open with internet once.':'');how.hidden=!how.textContent},un=offline.on(draw);
 draw();b.w.append(el('h2',{textContent:'Ready to play offline'}),el('p',{textContent:'The assets are done downloading. You can now play the game without an internet connection.'}),how,el('div',{className:'yn'},go,add));go.focus({preventScroll:true});sfx('ready')});
