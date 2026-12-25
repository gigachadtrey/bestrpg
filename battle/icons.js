// A picture for every thing that can be carried, worn or bought. Drawn here, so there is nothing to load. 48 x 48, light from the top left
const O='stroke="#17131c" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"',p=(d,f,x='')=>`<path d="${d}" fill="${f}" ${O} ${x}/>`,q=(d,f,x='')=>`<path d="${d}" fill="${f}" ${x}/>`,c=(x,y,r,f,s=O)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" ${s}/>`,l=(d,s,w)=>`<path d="${d}" fill="none" stroke="${s}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
const HI='#ffffff',sword=(a,b,g,h,gem='')=>p('M41 5l-2 9-19 19-6-6L33 8z',a)+q('M41 5L17 30l-3-3L33 8z',b)+p('M10 25l13 13-3 3L7 28z',g)+p('M12 32l4 4-7 7-4-4z',h)+c(6,42,3.2,g)+gem;
const fork=(a,b,g,h)=>p('M43 8l-3 8-19 18-4-4L36 11z',a)+p('M37 3l-1 8-19 19-4-4L30 7z',b)+p('M9 25l14 14-3 3L6 28z',g)+p('M11 33l4 4-6 6-4-4z',h);
const staff=(w,orb,gl,x='')=>p('M7 45l-3-3L29 15l3 3z',w)+p('M28 19c-4-6-1-14 6-15 6-1 10 3 10 8 0 6-6 10-11 7l2-4c3 1 5-1 5-4 0-2-2-4-5-3-4 1-5 6-3 9z',w)+c(35,12,4.6,orb)+c(33.6,10.6,1.4,gl,'')+x;
const glove=(m,k,b,x='')=>p('M13 45V31l-4-8c-1-3 2-5 4-3l3 4V11c0-4 5-4 5 0V8c0-4 6-4 6 0v2c0-3 6-3 6 1v3c0-3 5-3 5 1v15c0 4-3 6-4 8v7z',m)+l('M21 11v11M27 10v12M33 13v10',k,1.6)+p('M12 36h23v9H12z',b)+x;
const vest=(m,s,x='')=>p('M15 5l5 4h8l5-4 9 6-3 11-4-1v23H13V21l-4 1L6 11z',m)+q('M15 5l5 4v34h-7V21l-4 1L6 11z',s,'opacity=".45"')+l('M20 9c1 4 7 4 8 0',"#17131c",1.8)+x;
const robe=(m,s,x='')=>p('M17 4h14l6 5 6 17-6 3-3-7 5 23H9l5-23-3 7-6-3 6-17z',m)+q('M17 4l-6 5-6 17 6 3 3-7-5 23h9l3-30z',s,'opacity=".4"')+l('M18 4l6 11 6-11',"#17131c",1.8)+x;
const bottle=(m,s,k)=>p('M19 12h10v7c6 3 9 8 9 14 0 7-5 12-14 12S10 40 10 33c0-6 3-11 9-14z','#dfe9f2')+q('M12.500 30h23c1 8-3 13-11.500 13S11.500 38 12.500 30z',m)+q('M12.500 30h23l-.6-2.500H13.100z',s)+p('M18 5h12v8H18z',k)+l('M16 27c1-2 2-3.500 4-4.500',HI,2.4);
const scroll=(m,sym)=>p('M10 9h28v30H10z','#f0dfb6')+q('M10 9h7v30h-7z','#d6bd86')+p('M7 5h34v7H7zM7 36h34v7H7z',m)+c(7,8.500,3,'#c99a4a')+c(41,8.500,3,'#c99a4a')+c(7,39.500,3,'#c99a4a')+c(41,39.500,3,'#c99a4a')+sym;
const fruit=(m,s,d,leaf=true)=>p(d,m)+s+l('M24 13c0-4 1-6 3-8','#5a3a1e',2.8)+(leaf?p('M26 9c3-5 9-5 12-3-2 5-8 6-12 3z','#5fae45'):'');
const I={
 'Fork sword':fork('#aeb9cc','#e4eaf4','#8a6a3c','#5a3524'),'Tempered fork':fork('#c98a5c','#f3c79a','#6b7488','#3a4058'),'Silver tines':fork('#cfe3f6','#ffffff','#c9a24a','#31508a'),
 "King's sword":sword('#cbd6ea','#f6f9ff','#e6b93f','#2f56a8',c(15.5,33,2.4,'#d8283c')),
 'Old hand wraps':glove('#e2cfa8','#a88f62','#c9b078'),'Studded wraps':glove('#a9683c','#6c3d20','#7c4826',[17,23.5,29.5].map(x=>c(x,40.5,2,'#e9eef6')).join('')),'Iron knuckles':glove('#7a4a30','#4c2b1a','#5c3622',p('M13 20h24v7H13z','#c3ccda')+l('M20 20v7M26 20v7M32 20v7','#6d7688',1.6)),'Sunsteel gloves':glove('#e0a03a','#9c5f18','#b4481f',c(24,29,5,'#fff0a8')+l('M24 21.500v1M24 35.500v1M17 29h-.5M31 29h.5','#fff0a8',2)),
 'Wooden staff':staff('#8d5c34','#4aa8ff','#dff2ff'),'Shadow Staff':staff('#4b3a66','#a65cff','#f0dcff',l('M42 24l2 3M24 6l-3-2','#c99bff',2)),
 Coat:vest('#39465e','#1c2436'),'Scale vest':vest('#7d8ea6','#46546a',[18,25,32].flatMap((y,i)=>[16,22,28].map(x=>l(`M${x+i%2} ${y}c1 4 5 4 6 0`,'#33405a',1.6))).join('')),Sunplate:vest('#e9b444','#9c6a16',c(24,24,5.5,'#fff2b8')+l('M24 34v7M17 36l3-2M31 36l-3-2','#8a5a10',2)),
 Shirt:vest('#3f8a4c','#1f5230'),'Padded jacket':vest('#b8763f','#74451e',l('M13 24l22 8M13 32l22 8M35 21L13 30M35 30l-22 9','#6a3d1a',1.4)),'Hardwood guard':vest('#8f5c34','#5a361a',l('M20 14v30M28 14v30M13 27h22M13 36h22','#3e2412',1.8)),
 Robe:robe('#4a4270','#2a2448'),'Silk lining':robe('#e58ab0','#a94a78',l('M24 17v27','#fbd6e6',2.6)),'Moonthread robe':robe('#5f7fd6','#2e4496',p('M29 25a7 7 0 1 0 0 12 6 6 0 0 1 0-12z','#f6f2cf')),
 Tonic:bottle('#e2473c','#ff8a78','#a8743c'),Ether:bottle('#3d7df0','#8fc0ff','#a8743c'),
 Sunpetal:[0,60,120,180,240,300].map(a=>`<g transform="rotate(${a} 24 24)">${p('M24 22c-7-6-6-15 0-19 6 4 7 13 0 19z',a%120?'#ffc93c':'#ffe07a')}</g>`).join('')+c(24,24,5.6,'#e0662a')+c(22.5,22.5,1.6,'#ffd9a0',''),
 "Mom's stew":l('M17 13c-3-4 3-5 0-9M25 12c-3-4 3-5 0-9M33 13c-3-4 3-5 0-9','#e8edf6',2.4)+q('M7 24c0-9 34-9 34 0z','#b5622a',O)+c(18,21,2.6,'#e8a23c','')+c(29,20.500,2.6,'#7fae4a','')+p('M4 23h40c0 12-8 20-20 20S4 35 4 23z','#5d86c4')+q('M9 27c1 7 5 11 9 13','none','stroke="#a9c8f2" stroke-width="2.500" stroke-linecap="round"'),
 "Mom's bread":p('M6 27c0-10 9-15 19-15s18 5 18 14c0 7-4 11-19 11S6 34 6 27z','#c98642')+q('M10 24c2-6 8-9 15-9s13 3 14 7z','#e8b06a')+l('M17 17l-3 9M25 16l-3 10M33 18l-3 9','#7c4a1c',2.2),
 Apple:fruit('#dc3a34',l('M13 24c0-4 2-6 5-7','#ffb0a2',3),'M24 15c6-5 17-2 17 10 0 9-6 19-12 19-2 0-3-1-5-1s-3 1-5 1C13 44 7 34 7 25 7 13 18 10 24 15z'),
 Orange:fruit('#f58a24',l('M13 25c1-5 4-8 8-9','#ffd9a0',3)+c(30,33,.9,'#b85c0c','')+c(34,27,.9,'#b85c0c','')+c(26,38,.9,'#b85c0c',''),'M24 12a16 16 0 1 0 .1 0z'),
 Pear:fruit('#a9cc4a',l('M14 32c0-4 2-6 4-9','#eaf6b4',3),'M24 12c6 0 7 5 8 10 1 4 7 6 7 13 0 6-6 10-15 10S9 41 9 35c0-7 6-9 7-13 1-5 2-10 8-10z'),
 'Fire scroll':scroll('#b5392c',q('M25 14c1 5 8 8 8 14a8.500 8.500 0 0 1-17 0c0-4 3-6 3-10 3 1 4 4 4 6 2-3 3-6 2-10z','#f0592a')),'Light scroll':scroll('#3f63b8',c(24,24,4.6,'#f0b52a','')+l('M24 14.500v2M24 31.500v2M14.500 24h2M31.500 24h2M17.300 17.300l1.400 1.400M29.300 29.300l1.400 1.400M30.700 17.300l-1.400 1.400M18.700 29.300l-1.400 1.400','#f0b52a',2.6)),
 'Moon key':p('M22 26l3-3 17 17-3 3-3-3-3 3-4-4 3-3z','#c8d2e6')+p('M15 4a11.500 11.500 0 1 0 11 15 8.500 8.500 0 1 1-11-15z','#e6ecf8'),
 gold:c(24,24,19,'#d99a22')+c(24,23,15,'#ffd257','stroke="#a86c10" stroke-width="1.600"')+p('M16 29V17l5 5 3-7 3 7 5-5v12z','#e6a52a','stroke-width="1.200"')+l('M12 18c1-3 4-6 8-7','#fff3c0',2.6),
 weapon:sword('#aeb9cc','#e4eaf4','#c9a24a','#5a3524'),armor:p('M24 4l17 6c0 17-5 28-17 34C12 38 7 27 7 10z','#6f8fd0')+q('M24 4v40C12 38 7 27 7 10z','#a9c0ee')+l('M24 12v22M15 20h18','#ffe08a',3),
 supplies:p('M13 15c-6 8-8 14-8 19 0 7 5 10 19 10s19-3 19-10c0-5-2-11-8-19z','#a9743f')+p('M12 15h24l3-8-8 2-7-4-7 4-8-2z','#c9935a')+l('M12 15h24','#f0d08a',3)+l('M12 30c0-4 1-6 3-9','#dcae78',3)};
export const FOR={"King's sword":'hero'};
export const art=(n,cls='')=>{const e=document.createElement('i');e.className='art '+cls;e.setAttribute('aria-hidden','true');e.innerHTML=`<svg viewBox="0 0 48 48">${(I[n]??I.supplies).replace(/(\d)\.(\d)00\b/g,'$1.$2')}</svg>`;return e};
export const NAMES=Object.keys(I);
