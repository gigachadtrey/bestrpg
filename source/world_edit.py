f='world.js'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
r("import {loadArea,LOOK} from './area.js';","import {loadArea,LOOK} from './area.js';import {LINES} from './lines.js';import {GEAR,ITEMS,PRICE,MAX,fresh} from './goods.js';")
r("const PACE={hero:{Walk:.95,Run:3.08},casual:{Walk:.95,Run:3.08},dax:{Walk:1.15,Run:3.43},mom:{Walk:.85,Run:3}}","const PACE={hero:{Walk:1.32,Run:3.08},casual:{Walk:1.32,Run:3.08},dax:{Walk:1.32,Run:3.43},mom:{Walk:.63,Run:3},wolf:{Run:5.5}},WALK=1.75,RUN=4.2")
r("areas={},get=n=>areas[n]??=loadArea(n).then(","areas={},get=n=>areas[n]??=(n==='trail'?Promise.resolve(E.road):loadArea(n)).then(")
# --- talking, with voices
r("const r=line.ok;line=null;E.sfx('pick',.6);r()}","const r=line.ok;line=null;E.hush();E.sfx('pick',.6);r()}")
r("function say(who,full,pick){","function say(who,full,pick,id){const voiced=id&&E.voice(id,full);")
r("line={full,n:0,ok,pick,blip:0}","line={full,n:0,ok,pick,blip:0,voiced}")
r("async function talk(lines,who){const keep=mode;mode='talk';for(const[n,s]of lines){const a=n===heroN?me:n==='Dax'?dax:who;","async function talk(lines,who){const keep=mode;mode='talk';E.voicePreload(lines);for(const[n,s]of lines){const a=n==='Hero'?me:n==='Dax'?dax:who;")
r("await say(n,s);if(a&&a!==me&&a.acts.Talk)rest(a)}","await say(n==='Hero'?heroN:n,s,null,n);if(a&&a!==me&&a.acts.Talk)rest(a)}")
r("line.blip<0){line.blip=.075;","line.blip<0&&!line.voiced){line.blip=.075;")
r("n===heroN?.88","n===heroN?.88")
# --- pace, walking
r("a.kind==='mom'||v<1.75?'Walk':'Run'","a.kind==='mom'||v<2.3?'Walk':'Run'")
i=s.index(" const VILLAGE=["); j=s.index(" async function crowd(){")
s=s[:i]+''' const fl=n=>()=>{const q=LINES.folk[n],k=F.done&&q.done?'done':F.geared&&q.geared?'geared':'now',id=n+k,again=F.said?.[id];(F.said??={})[id]=1;return again&&q[k+'2']||q[k]};
 // places people stroll between; route() finds the way round walls, flower beds and stalls
 const W={inn:[9.6,16.3],home:[-9.6,16.6],west:[-24,16.8],east:[23,16.4],south:[0,9.6],pw:[-7.6,1.2],pe:[8.2,.6],stall:[-6.6,-7.6],forge:[9.6,-9.4],bs:[-1.0,-12.6],bn:[-1.2,-30.2],gate:[.6,-35.2],mill:[-5.4,-29.6],tower:[6.4,12.6],alley:[12.4,3.4]};
 const VILLAGE=[
  {g:'mom',skin:'mom_1',name:'Innkeeper',at:[-3.25,-1.95],yaw:0,area:'inn'},
  {g:'vendor',k:'casual',skin:'vendor_1',name:'Peddler',at:[3.35,-.15],yaw:1.5,area:'inn'},
  {g:'vendor',k:'casual',name:'Fruit seller',at:[-5.6,-10.2],yaw:.5},
  {g:'elder',k:'casual',name:'Old Brannoch',at:[3.9,1.9],yaw:-2.2,size:.98},
  {g:'casual',skin:'casual_3',name:'Smith',at:[12.84,-11.73],yaw:-1.083,size:1.04,fixed:true},
  {g:'mom',skin:'mom_2',name:'Miller',walk:['west','home','bs','mill','east'],v:1.05},
  {g:'kid',k:'casual',name:'Pip',size:.72,walk:['bn','bs','gate','mill'],v:1.5},
  {g:'kid',k:'casual',skin:'kid_1',name:'Bo',size:.69,walk:['stall','pw','tower','forge','south'],v:2.5},
  {g:'gal',k:'mom',name:'Lina',size:.98,walk:['alley','inn','south','pe'],v:1.1},
  {g:'gal',k:'mom',skin:'gal_1',name:'Tess',size:.96,walk:['pw','south','pe','bs'],v:.9},
  {g:'gal',k:'mom',skin:'gal_2',name:'Marta',size:1.0,walk:['home','inn','stall','west'],v:1.1},
  {g:'casual',skin:'casual_1',name:'Rusk',walk:['east','inn','tower','south'],v:1.25},
  {g:'casual',skin:'casual_2',name:'Joren',size:1.02,walk:['forge','pe','bs','bn'],v:1.2},
  {g:'elder',k:'casual',skin:'elder_1',name:'Ansel',size:.96,walk:['stall','bs','gate','pw'],v:.85}];
'''+s[j:]
r("else if(A.name==='town'&&F.done){put(dax,-3.9,1.7,2.0);rest(dax,0)}}","else if(A.name==='town'&&F.done){put(dax,-3.9,1.7,2.0);rest(dax,0)}finds()}")
r("a.q.say().map(s=>[a.name,s])","fl(a.name)()")
# --- places
i=s.index(" const PLACES={"); j=s.index(" const refresh=()=>{")
s=s[:i]+''' // ------------------------------------------------------------ things to find. Loose ones lie in the open and glint; hidden ones are inside something you search
 const CROWNS=n=>({gold:n}),FIND={
  table:{area:'house',x:.18,z:.80,y:.785,item:'Tonic',r:1.15,at:[.62,1.42],t:'A Tonic, next to your breakfast. Mom thinks of everything.'},
  cabinet:{area:'house',hid:1,item:'Ether',t:'Behind the good plates, there is a bottle of Ether.'},
  books:{area:'house',hid:1,...CROWNS(30),t:'A few crowns fall out from between the pages.'},
  bridge:{area:'town',x:-2.6,z:-21.0,item:'Tonic',t:'Somebody dropped a Tonic by the bridge.'},
  inn:{area:'town',x:18.9,z:14.4,item:'Salts',t:'A pouch of Salts, half hidden beside the inn.'},
  under:{area:'inn',x:-2.35,z:2.75,item:'Tonic',t:'A Tonic that rolled under the tables. Nobody seems to be missing it.'},
  mill:{area:'town',x:6.6,z:-31.2,...CROWNS(60),t:'A coin purse, lying in the grass behind the boiler.'},
  crates:{area:'town',hid:1,...CROWNS(40),t:'Under the empty sacks, somebody has forgotten their coins.'},
  cart:{area:'trail',hid:1,item:'Ether',n:2,t:'The wolves took the food, but two bottles of Ether are still packed in straw.'},
  bend:{area:'trail',x:0,z:-38.5,road:1.5,item:'Tonic',t:'A Tonic, half buried in the snow.'},
  drop:{area:'trail',x:0,z:-73,road:-1.4,...CROWNS(90),t:"A traveler's purse, frozen to the ground. It comes loose with a crack."},
  lamp:{area:'trail',x:0,z:-85,road:1.5,item:'Tonic',n:2,t:'Two Tonics, left at the foot of the lantern. Somebody meant to come back for them.'}};
 let loose_=[];const mat=(c,o={})=>new T.MeshLambertMaterial({color:c,...o});
 function trinket(q){const g=new T.Group(),add=(ge,m,y)=>{const o=new T.Mesh(ge,m);o.position.y=y;g.add(o)};if(q.gold||q.item==='Salts'){const c=q.gold?0x8a5a34:0xcfc6b4;add(new T.SphereGeometry(.10,10,7).scale(1,.85,1),mat(c),.08);add(new T.CylinderGeometry(.06,.035,.06,8),mat(c),.18);add(new T.TorusGeometry(.038,.012,5,10).rotateX(Math.PI/2),mat(q.gold?0xffd25a:0xb0413a),.155)}
  else{const c=q.item==='Tonic'?0x46c47c:0x5a8cf0;add(new T.CylinderGeometry(.062,.070,.13,10),mat(c,{emissive:c,emissiveIntensity:.35}),.066);add(new T.CylinderGeometry(.026,.060,.045,10),mat(c,{emissive:c,emissiveIntensity:.35}),.152);add(new T.CylinderGeometry(.026,.026,.05,8),mat(0xe8f4ff),.19);add(new T.CylinderGeometry(.023,.023,.035,8),mat(0x9a6a3c),.225)}
  const s=new T.Sprite(new T.SpriteMaterial({map:E.glow,color:q.gold?0xffe08a:0xd8fff0,transparent:true,depthWrite:false,blending:T.AdditiveBlending,fog:false}));s.position.y=.30;g.add(s);g.glint=s;return g}
 function finds(){loose_.forEach(l=>S.remove(l.g));loose_=[];for(const[id,q]of Object.entries(FIND)){if(q.hid||q.area!==A.name||F.got[id])continue;if(q.road!==undefined&&!q.x){const P=A.info.path,k=P.findIndex(p=>p[1]<=q.z);q.x=P[k][0]+q.road}const g=trinket(q),y=q.y??A.height(q.x,q.z);g.position.set(q.x,y,q.z);g.rotation.y=2;if(!q.y)g.scale.setScalar(1.35);S.add(g);loose_.push({id,q,g})}}
 async function take(id){const q=FIND[id];F.got[id]=1;if(q.gold)F.gold+=q.gold;else F.bag[q.item]+=q.n??1;const l=loose_.find(l=>l.id===id);if(l){S.remove(l.g);loose_=loose_.filter(x=>x!==l)}E.sfx('item');save();refresh();await talk([['',`${q.t} (${q.gold?q.gold+' crowns':(q.n>1?q.n+' ':'')+q.item+(q.n>1&&q.item!=='Salts'?'s':'')})`]])}
 const search=(id,empty,first)=>async()=>{if(F.got[id])return talk(empty.map(x=>['',x]));if(first)await talk([['',first]]);await take(id)};
 const PLACES={
  house:()=>[
   D(1.25,-2.75,1.0,F.met?'Go outside':'Answer the door',leave),
   D(3.95,-2.35,.95,F.asked&&!F.geared?'Put on your coat':'Wardrobe',wardrobe),
   D(3.0,-2.75,.6,'Sword',look1('Your sword. Two blades, one handle, and one very patient smith.'),()=>!F.geared),
   D(-2.75,-1.7,.95,'Bed',bed),
   D(-2.7,-2.45,.7,'Portrait',look1("You and Mom at the harvest fair. You're holding a fish for some reason.")),
   D(-3.95,2.3,.9,'Bookshelf',search('books',['"The Forks of the Old Shrine". The first page shows a tuning fork as tall as a tower.'],'"The Forks of the Old Shrine". The first page shows a tuning fork as tall as a tower.')),
   D(-3.35,.15,.95,'Fireplace',look1('The fire is nice and warm. The clock above it runs four minutes fast.')),
   D(-.35,1.75,.75,'Breakfast',look1('Warm bread and porridge. There\\'s a note: "Eat something before you go."')),
   D(-.55,-2.75,.6,'Window',()=>talk(F.met?[['',"It's a bright morning. The mountain looks really close from here."]]:[['','Somebody with green hair is standing at the door. He looks impatient.']])),
   D(3.75,-1.35,.85,'Cabinet',search('cabinet',['Plates, cups, and a lot of jars.'])),
   D(3.7,2.45,.8,'Barrel',look1("It's full of pickles. You close the lid quickly.")),
   D(3.2,.14,.9,'Talk to Mom',mom)],
  town:()=>[
   D(-13,13.7,1.0,'Go inside',()=>go('house',1.25,-2.3,0)),
   ...(follows()?[]:[{who:()=>dax,r:1.5,label:'Talk to Dax',go:daxTalk}]),
   ...people(),
   D(11.35,-10.95,1.25,'Weapon shop',shop),
   D(17.7,13.2,1.25,'Crates',search('crates',['Empty crates and flour sacks.'])),
   D(0,-.1,1.1,'Fountain',look1('A bronze tuning fork, taller than a door, with a pale crystal between its arms.',F.done?"It's ringing, so low that you can feel it in your teeth.":'It used to ring. Now it just sits there.')),
   D(9.6,-11.9,.9,'Bell tower',look1("The clock says ten. It's been saying ten for years.")),
   D(4.6,-27.0,1.0,'Copper boiler',look1('It uses the river to make hot water for the village. Nobody really knows how it works.')),
   D(-9.4,-15.4,1.0,'Blue door',look1("It's locked. Somebody inside is practicing the trumpet.")),D(12.6,13.35,1.0,'Go into the inn',()=>go('inn')),D(-28.4,13.7,.9,'Green door',look1("It's locked. It smells like fresh paint.")),D(27.3,13.1,.9,'Door',look1("It's locked. A cat stares at you from the window.")),
   D(13.0,22.6,1.3,'Vegetable patch',look1('Rows of cabbages, almost ready to pick.','The scarecrow has a crow sitting on its arm. It is not doing a great job.')),
   D(3.2,-36.6,1.1,'Sign',look1('It says "Mountain road". Somebody wrote "WATCH OUT FOR WOLVES" under it in chalk.'))],
  inn:()=>[
   D(.6,-3.1,1.0,'Go outside',()=>go('town')),...people(),
   D(3.2,-2.5,.95,'Stairs',inn),
   D(4.9,-.35,1.0,'Fireplace',look1('A big copper kettle is bubbling over the fire. That must be where the inn got its name.')),
   D(-5.4,-.1,.95,'Room keys',look1('Ten hooks, nine keys. Nobody has seen the key to room four in years.')),
   D(-.75,1.05,1.15,'Table',look1('Somebody carved "Dax was here" into the wood. Twice.')),
   D(2.1,-3.0,.7,'Window',look1("You can see the bell tower from here. It still says ten.")),
   D(-5.3,2.75,.95,'Barrel',look1('Apple cider. It smells amazing.'))],
  trail:()=>[
   D(3.0,-3.5,1.0,'Warning sign',look1('"Old shrine, one hour." Something has chewed on the corner.')),
   D(A.info.path[6][0]-3.4,-22.4,1.6,'Broken cart',search('cart',['The supply cart. One of the wheels came off, and all the food is gone.'],'The supply cart. One of the wheels came off, and all the food is gone.')),
   D(A.info.spots[2][0],-98.6,2.5,'Shrine',shrine),
   ...(follows()?[{who:()=>dax,r:1.0,label:'Talk to Dax',go:()=>talk(F.done?LINES.dax.after:[LINES.dax.trail[quip++%3]],dax)}]:[])]};
 let quip=0;const people=()=>folk.filter(a=>a.name!=='Smith').map(a=>({who:()=>a,r:a.name==='Innkeeper'?2.5:1.35,label:'Talk to '+(/ker$|er$|^S/.test(a.name)?'the '+a.name.toLowerCase():a.name),go:()=>chat(a)}));
'''+s[j:]
r("const refresh=()=>{spots=PLACES[A.name]()};","const refresh=()=>{spots=[...PLACES[A.name](),...loose_.map(l=>D(...(l.q.at??[l.q.x,l.q.z]),l.q.r??1.05,'Pick up',()=>take(l.id)))]};")
# --- story talk
i=s.index("await talk(F.done?[['Mom','There you are."); j=s.index(";m.rest='Stir';m.yaw=Math.PI/2;rest(m)}",i)
s=s[:i]+"const L=LINES.mom;await talk(F.done?L.after:F.geared?(F.mg?L.geared2:(F.mg=1,L.geared)):F.asked?L.asked:F.met?L.met:L.first,m);"+s[j:]
r("'Your vest, folded. It looks smaller than it did this morning.':'Coats, scarves, one very itchy jumper. Your long coat hangs at the front.'","'Your everyday clothes, folded up.':'Coats, scarves, and one really itchy sweater. Your long coat is at the front.'")
r("await dark(0,.6);mode='walk';refresh();E.sfx('item');await talk([['','You put on the long coat and sling the fork sword across your back.']]);setGoal('Meet Dax outside')}",
"""const m=me.pos,w=tall();shot=()=>[V(m.x-.55,1.5,m.z+(w?3.0:2.35)),V(m.x-.02,w?1.05:1.12,m.z)];camera(0,true);E.play(me,'coatTug',{once:true,fade:0});dark(0,.6);await E.wait(.62);E.sfx('swing',.28,.8);await E.wait(.36);E.sfx('swing',.22,.9);await E.wait(2.75);rest(me,.3);await E.wait(.25);shot=null;E.sfx('item');refresh();await talk([['','You put on your coat and strap the sword to your back.']]);setGoal('Meet Dax outside')}""")
i=s.index("  if(F.done)return talk([['Dax','I told everyone"); j=s.index(" async function shrine(){")
s=s[:i]+'''  if(F.done){const k=F.dd?'done2':'done';F.dd=1;return talk(LINES.dax[k],dax)}return talk(LINES.dax.wait,dax)}
 async function meet(){mode='talk';face(dax,me);face(me,dax);frameTwo(dax);await E.wait(.5);await talk(LINES.dax.meet,dax);F.met=F.asked=true;save();setGoal('Get your coat from the wardrobe at home');refresh()}
'''+s[j:]
r("'The crystal is dull. Claw marks run all the way round the stone.'","'The crystal is dark. There are claw marks all over the stone.'")
r("'The crystal rings, and the sound rolls down the valley. Head home?',['Walk down to the village','Stay a while']","'The crystal is ringing, and you can hear it all the way down the valley. Head home?',['Walk down to the village','Stay a while']")
r("await talk([['Dax','Is it over? Tell me that it is over. My knees have resigned.'],[heroN,'It is over. Look at the crystal.']],dax)","await talk(LINES.ending1,dax)")
i=s.index("await talk([['','The shrine rings, low and clear."); j=s.index(",dax);setGoal('Go home and tell Mom')",i); s=s[:i]+"await talk(LINES.ending2"+s[j:]
# bed, inn, shop, bag
r(" async function shrine(){",""" const heal=()=>{F.hp={hero:[...MAX.hero],dax:[...MAX.dax]}};
 async function nap(){mode='talk';busy=true;await dark(1,.7);E.sfx('heal',.6);heal();await E.wait(1.3);save();await dark(0,.9);busy=false;mode='walk';E.say('You feel rested. HP and MP restored.',2.5)}
 async function bed(){if(!F.geared)return talk([['',"You're up now. You make the bed, sort of."]]);if(await ask('','Lie down for a while? This restores HP and MP.',['Rest','Not now'])===0)await nap()}
 async function inn(){if(await ask('','The rooms are upstairs. Rest for a while? This restores HP and MP.',['Rest','Not now'])===0)await nap()}
 // ------------------------------------------------------------ menus: bag, gear and shop share one panel
 const pan=el('div',{id:'bag',hidden:true});document.body.append(pan);let panOff=null;
 function panel(draw){return new Promise(ok=>{mode='menu';act.hidden=true;let at=0;const redo=()=>{const q=draw(redo);pan.replaceChildren(el('div',{className:'win'},...q));const b=btns();(b[Math.min(at,b.length-1)]??b[0])?.focus({preventScroll:true})},btns=()=>[...pan.querySelectorAll('button:not(:disabled)')];pan.onclick=e=>{const b=e.target.closest('button');if(b)at=btns().indexOf(b);if(e.target===pan)panOff()};panOff=()=>{panOff=null;pan.hidden=true;pan.replaceChildren();mode='walk';E.sfx('back');ok()};pan.hidden=false;redo()})}
 const row=(t,sm,tip,go,off)=>{const b=el('button',{onclick:go,disabled:!!off},el('span',{textContent:t}),el('small',{textContent:sm??''}));if(tip)b.append(el('em',{textContent:tip}));return b},H2=t=>el('h2',{textContent:t}),NM=k=>k==='hero'?heroN:'Dax';
 const hdr=t=>el('h1',{},t,el('small',{textContent:F.gold+' crowns'})),ks=()=>F.geared?['hero','dax']:['hero'];
 // C: the party. Who is with you and how they are, what is in the bag, and who carries which weapon
 let tab='party';async function bag(){if(mode!=='walk'||busy)return;E.sfx('pick');E.hush();let use=null;if(!F.geared&&tab==='gear')tab='party';
  const face_=k=>`models/face_${k==='dax'?'dax':F.geared?'hero':'casual'}.webp`,atk=k=>Math.round((k==='hero'?78:70)*GEAR[k][F.gear[k]].k);
  const card=(k,go,off,note)=>{const[h,m]=F.hp[k],[H,M]=MAX[k],b=el('button',{className:'card',onclick:go,disabled:!!off},el('img',{src:face_(k),alt:'',width:92,height:112}));const line=(t,v,mx,c)=>{const u=el('u'),q=el('span',{className:'bar'},u);u.style.transform=`scaleX(${v/mx})`;q.style.setProperty('--c',c);return el('span',{className:'st'},el('small',{textContent:t}),q,el('i',{textContent:v+'/'+mx}))};
   b.append(el('span',{className:'inf'},el('b',{textContent:NM(k)}),el('small',{textContent:k==='hero'?'Swordsman':'Martial artist'}),line('HP',h,H,h<H*.3?'#ff9a5c':'#e9e2d2'),line('MP',m,M,'#8fb8e8'),el('em',{textContent:note??(F.geared?`Attack ${atk(k)}. ${GEAR[k][F.gear[k]].n}`:'No weapon yet')})));return b};
  await panel(redo=>{const go=t=>()=>{tab=t;use=null;E.sfx('move');redo('tab')},T_=(t,n)=>{const b=el('button',{textContent:n,onclick:go(t)});b.setAttribute('aria-pressed',tab===t);return b},L=[hdr('Party'),el('div',{className:'tabs'},T_('party','Party'),T_('items','Items'),...(F.geared?[T_('gear','Gear')]:[]))];
   if(tab==='party')L.push(el('div',{className:'who'},...ks().map(k=>card(k,go(F.geared?'gear':'items')))),el('p',{className:'at'},el('small',{textContent:HOME[A.name]}),goalT||'Nothing to do right now'));
   if(tab==='items'){if(use){const i=use==='Tonic'?0:1;L.push(H2(`Use ${use} on`),el('div',{className:'who'},...ks().map(k=>card(k,()=>{F.bag[use]--;F.hp[k][i]=Math.min(MAX[k][i],F.hp[k][i]+(i?24:280));E.sfx('heal',.6);if(!F.bag[use])use=null;save();redo()},F.hp[k][i]>=MAX[k][i],F.hp[k][i]>=MAX[k][i]?(i?'MP is full':'HP is full'):ITEMS[use]))),row('Back','','',()=>{use=null;E.sfx('back');redo()}))}
    else for(const n in ITEMS)L.push(row(n,'×'+F.bag[n],ITEMS[n]+(n==='Salts'?'. Only works in a fight':''),()=>{use=n;E.sfx('pick');redo()},!F.bag[n]||n==='Salts'))}
   if(tab==='gear')for(const k of ks()){L.push(H2(NM(k)));for(const i of F.own[k]){const g=GEAR[k][i],on=F.gear[k]===i;L.push(row(g.n,on?'Equipped':'Equip',g.t,()=>{F.gear[k]=i;E.sfx('guard',.7);save();redo()},on))}if(F.own[k].length<GEAR[k].length)L.push(el('p',{className:'hint',textContent:k==='hero'?'The smith by the plaza sells better weapons.':'The smith has something for fists, too.'}))}
   L.push(row('Close','','',()=>panOff()));return L})}
 async function shop(){const a=folk.find(a=>a.name==='Smith');me.yaw=Math.atan2(a.pos.x-me.pos.x,a.pos.z-me.pos.z);frameTwo(a);if(F.shop!==(F.geared?2:1)){F.shop=F.geared?2:1;await talk(fl('Smith')(),a)}else{const l=LINES.folk.Smith.again[0];E.voice(...l)}shot=null;E.sfx('pick');
  await panel(redo=>{const L=[hdr('Weapon shop'),H2('Weapons')],buy=(g,go)=>()=>{F.gold-=g;go();E.sfx('item');save();redo()};for(const k of['hero','dax'])GEAR[k].forEach((g,i)=>{if(!i)return;const own=F.own[k].includes(i);L.push(row(`${g.n} (${NM(k)})`,own?'Yours':g.g+' crowns',g.t,buy(g.g,()=>{F.own[k].push(i);F.gear[k]=i}),own||F.gold<g.g))});L.push(H2('Supplies'));for(const n in PRICE)L.push(row(n,PRICE[n]+' crowns',`${ITEMS[n]}. You have ${F.bag[n]}.`,buy(PRICE[n],()=>F.bag[n]++),F.gold<PRICE[n]));L.push(H2(' '),row('Leave','X','',()=>panOff()));return L})}
 async function shrine(){""")
# --- moving between places
r("async function enter(n,x,z,yaw){const a=await get(n);if(A)A.root.visible=false;A=a;","async function enter(n,x,z,yaw){const a=await get(n);if(A)A.root.visible=false;A=a;S.add(A.root);A.root.position.set(0,0,0);A.root.rotation.y=0;A.root.updateMatrixWorld(true);")
r("n==='town'&&z>13&&x<-11?2.45:yaw","n==='town'&&z>11&&z<16&&yaw===0?(x<0?2.45:-2.6):yaw")
r("if(A.dyn.homedoor)A.dyn.homedoor.rotation.y=0;\n","hinge(A.dyn.homedoor,0);hinge(A.dyn.inndoor,0);\n")
i=s.index(" async function go(n,x,z,yaw){"); j=s.index(" function weather(){")
s=s[:i]+''' // ------------------------------------------------------------ doors. He takes the handle, the door swings, and he walks through it
 let auto=null;const to=(x,z,sp=1.45)=>new Promise(ok=>auto={x,z,sp,ok});
 // room: where the door is inside (middle x, wall z). town: the same door from outside, and which moving leaf it is
 const PORT={house:{x:1.25,w:-3.3,tx:-13,tw:12.8,leaf:'homedoor'},inn:{x:.6,w:-3.7,tx:12.6,tw:12.4,leaf:'inndoor'}};
 // the village doors open inward, into the dark of the hall: squash the leaf into the plane of the frame as it turns
 const HM=new T.Matrix4(),HR=new T.Matrix4();function hinge(d,q){if(!d)return;d.matrixAutoUpdate=false;d.open=q;HR.makeRotationY(q*1.42);d.matrix.makeTranslation(d.position.x,d.position.y,d.position.z).multiply(HM.makeScale(1,1,.02)).multiply(HR);d.matrixWorldNeedsUpdate=true}
 const swingIn=(to_,s=.6)=>{const d=A.dyn.door,p=PORT[A.name],a=-d.rotation.y/1.5;return E.tween(s,q=>{const e=a+(to_-a)*q*q*(3-2*q);d.position.x=p.x-.47;d.position.z=p.w+.02;d.rotation.y=-1.5*e})},swingOut=(p,to_,s=.6)=>{const d=A.dyn[p.leaf],a=d.open??0;return E.tween(s,q=>hinge(d,a+(to_-a)*q*q*(3-2*q)))};
 const reach=()=>{const c=me.acts.Door?'Door':'Reach';E.play(me,c,{once:true,fade:.15});me.acts[c].timeScale=1.15};
 const porch=p=>{const w=tall(),c=[V(p.tx+(w?1.1:1.8),1.75,p.tw+(w?5.8:4.6)),V(p.tx+.05,1.12,p.tw+.7)];shot=()=>c};
 async function outDoor(){const p=PORT[A.name];busy=true;mode='talk';act.hidden=true;shakeT=0;await to(p.x+.37,p.w+.68);me.yaw=Math.PI;await E.wait(.16);reach();await E.wait(.40);E.sfx('door',.8);const w=swingIn(1,.75);await E.wait(.14);await Promise.race([to(p.x+.53,p.w+1.08,1.1),E.wait(.9)]);await w;rest(me);cap(areas.town?'':'Loading…');const go_=to(p.x,p.w+.58).then(()=>to(p.x,p.w-.45));await E.wait(.75);const k=dark(1,.42);await Promise.all([go_,k]);
  await enter('town',p.tx,p.tw-.65,0);if(!F.done){put(dax,p.tx+1.25,p.tw+2.9,-2.2);rest(dax,0)}cap('');hinge(A.dyn[p.leaf],1);me.lift=.45;porch(p);camera(0,true);E.music('town');dark(0,.5);await E.wait(.2);const g=to(p.tx,p.tw+1.95);await E.wait(1.05);E.sfx('door',.65,.9);await swingOut(p,0,.55);await g;me.lift=null;rest(me);save();shot=null;busy=false;mode='walk';if(!F.met)await meet();else{E.say(HOME.town,2);if(F.geared&&!F.ready&&!F.done){F.ready=true;face(dax,me);face(me,dax);frameTwo(dax);await talk(LINES.dax.ready,dax);save();quest()}}manual=t}
 async function inDoor(n){const p=PORT[n];get(n);busy=true;mode='talk';act.hidden=true;porch(p);await to(p.tx,p.tw+1.55);await to(p.tx+.02,p.tw+.62);me.yaw=Math.PI;await E.wait(.1);reach();await E.wait(.40);E.sfx('door',.8);await swingOut(p,1,.6);rest(me);me.lift=.45;const g=to(p.tx,p.tw-.7);await E.wait(.55);await Promise.all([g,dark(1,.4)]);me.lift=null;cap(areas[n]?'':'Loading…');
  await enter(n,p.x,p.w-.4,0);cap('');A.dyn.door.rotation.y=-1.5;camera(0,true);dark(0,.45);await E.wait(.15);await to(p.x,p.w+1.15);const w=swingIn(0,.55);E.sfx('door',.6,.9);await w;rest(me);save();busy=false;mode='walk';E.say(HOME[n],2)}
 async function go(n,x,z,yaw){if(busy)return;if(PORT[n])return inDoor(n);if(PORT[A.name])return outDoor();const back=n==='town'&&F.done&&!F.back;busy=true;mode='talk';act.hidden=true;await dark(1,.45);cap(areas[n]?'':'Loading…');await enter(n,x,z,yaw);cap('');if(back)return homecoming();save();E.music(n==='trail'?'mountain':'town');await dark(0,.5);mode='walk';busy=false;E.say(HOME[n],2)}
 function leave(){return go('town')}
'''+s[j:]
r("function enter_","function enter_",0)
# --- walk
i=s.index("  if(mode==='walk'&&l>.18){x/=l;y/=l;"); j=s.index("let nx=ox+wx*sp*d")
s=s[:i]+'''  if(auto){const q=auto,dx=q.x-me.pos.x,dz=q.z-me.pos.z,L=Math.hypot(dx,dz),st=q.sp*d;if(L<=st+.01){me.pos.x=q.x;me.pos.z=q.z;auto=null;q.ok()}else{me.pos.x+=dx/L*st;me.pos.z+=dz/L*st;me.yaw=Math.atan2(dx,dz)}foot(st);if(!auto&&mode==='talk'){me.v=0;me.stopAt=t}else pace(me,q.sp);return}
  if(me.stopAt!==undefined){if(t-me.stopAt>.06){me.stopAt=undefined;if(/walk|run/i.test(me.clip))rest(me,.2)}}
  if(mode==='walk'&&l>.18){x/=l;y/=l;const a=A.name==='house'?Math.PI:cy,fx=Math.sin(a),fz=Math.cos(a),wx=fx*y-fz*x,wz=fz*y+fx*x,fast=keys.has('shift')||joy.far,sp=fast?(A.name==='house'?2.9:RUN):A.name==='house'?1.6:WALK,ox=me.pos.x,oz=me.pos.z;if(fast)ran=true;else if(!ran&&!busy&&(strolled+=d)>3.2&&t>hintAt){ran=true;E.say(touch?'Push further to run':'Hold Shift to run',3.6)}'''+s[j:]
r("stepD+=v*d;if(stepD>(v>2?1.25:.62)){stepD=0;E.sfx((A.name==='trail'?'snow':'step')+Math.floor(Math.random()*3),A.name==='trail'?.5:.32)}","foot(v*d,v)")
r(" function walk(d){"," let ran=false,strolled=0,hintAt=0;const foot=(l,v=1)=>{stepD+=l;if(stepD>(v>2.3?1.25:.66)){stepD=0;E.sfx((A.name==='trail'?'snow':'step')+Math.floor(Math.random()*3),A.name==='trail'?.5:.32)}};\n function walk(d){")
r("if(mode!=='talk'||me.v>=.12)pace(me,v)}","if(mode!=='talk'&&mode!=='menu'||me.v>=.12)pace(me,v)}")
r("v=clamp((L-1.2)*2.6,1.2,5.2)","v=clamp((L-1.15)*2.4,1.15,me.v>2.3||L>3.4?5.2:2.1)")
r("function follow(d){if(!follows()||mode==='talk'&&shot)","function follow(d){if(!follows()||mode==='talk'&&shot||mode==='menu')")
# door shouts
r("""if(mode==='walk'&&knocks%2===0)E.say(['"Hello? I can hear you being asleep!"','"It is me! It is Dax! It is COLD!"','"I am going to knock in a rhythm now!"','"Any day now!"'][(knocks/2-1)%4],2.2)}""","if(mode==='walk'&&knocks%2===0&&!spokenBusy()){const l=LINES.shouts[(knocks/2-1)%4];E.voice(...l);E.say('\"'+l[1]+'\"',2.2)}}")
r(" function doors(d){"," const spokenBusy=()=>!!line;\n function doors(d){")
# --- camera zoom
r("let camL=1;function camera(","let camL=1,zoom=clamp(+E.store.get('zoom','1')||1,.65,2.4),quake=0;const zoomBy=k=>{zoom=clamp(zoom*k,.65,2.4);E.store.set('zoom',zoom.toFixed(2))};\n function camera(")
r("D=tall()?5.4:4.7,h=1.42","D=(tall()?5.4:4.7)*zoom,h=1.42+.10*Math.max(0,zoom-1)"); r("y=ty+D*Math.sin(cp)+.25","y=ty+D*Math.sin(cp+.09*Math.max(0,zoom-1))+.25*zoom")
r("cam.position.copy(view.p);cam.lookAt(view.l);cam.updateMatrixWorld()}","cam.position.copy(view.p);if(quake>.002){cam.position.x+=rand(-1,1)*quake;cam.position.y+=rand(-1,1)*quake;quake*=Math.exp(-d*8)}cam.lookAt(view.l);cam.updateMatrixWorld()}")
r("V(clamp(m.x*(w?.85:.42),-3.2,3.2),w?2.75:2.62,w?6.9:5.9+m.z*.12)","V(clamp(m.x*(w?.85:.42),-3.2,3.2),w?2.75:2.62,(w?6.9:5.9+m.z*.12)+clamp(zoom-1,-.35,.5)*2.2)")
# --- gate, ambush
r("talk([['','The mountain road. It would be a cold walk in a vest, and a short fight without a sword.']])","talk(LINES.cold)")
i=s.index(" async function ambush(n){"); j=s.index(" function save(){")
s=s[:i]+''' const snow=(x,y,z,n=10,k=1)=>{for(let i=0;i<n;i++){const s=new T.Sprite(new T.SpriteMaterial({map:E.glow,color:0xf4f6ff,transparent:true,depthWrite:false,opacity:.8})),a=rand(0,6.28),v=rand(.5,1.7)*k;s.position.set(x,y+.1,z);S.add(s);E.tween(rand(.5,.9),q=>{s.position.set(x+Math.cos(a)*v*q,y+.1+(1.3*q-1.6*q*q)*k*.7,z+Math.sin(a)*v*q);s.scale.setScalar((.16+.4*q)*k);s.material.opacity=.8*(1-q)}).then(()=>{S.remove(s);s.material.dispose()})}};
 // they notice you, growl, and one of them springs; the alpha stamps once instead, and the wolf beside it answers
 async function ambush(n){busy=true;mode='talk';act.hidden=true;goal.hidden=true;E.hush();const w=wolves.filter(a=>a.fight===n),c=A.info.spots[n],m=me.pos,L=w[0],P=L.pos;w.forEach(a=>face(a,me));me.yaw=Math.atan2(P.x-m.x,P.z-m.z);E.music(null);
  const dir=()=>{const d=V(m.x-P.x,0,m.z-P.z);return d.normalize()},low=(a,k,side,h=.75,ty=.75)=>()=>{const d=V(m.x-a.pos.x,0,m.z-a.pos.z).normalize(),x=a.pos.x+d.x*k-d.z*side,z=a.pos.z+d.z*k+d.x*side;return[V(x,Math.max(a.y+h,A.height(x,z)+.4),z),V(a.pos.x+d.x*.35,a.y+ty,a.pos.z+d.z*.35)]};
  if(n===2){const o=w[1];shot=low(L,tall()?5.2:3.9,1.35,.8,1.1);camera(0,true);E.sfx('growl',.6,.7);await E.wait(.75);E.play(L,'Stomp',{once:true,fade:.2});await E.wait(1.18);E.sfx('slam',1,.8);quake=.16;{const d=dir();snow(P.x+d.x*1.0,L.y,P.z+d.z*1.0,22,1.7)}await E.wait(.95);shot=low(o,tall()?3.4:2.5,-.95,.7,.75);camera(0,true);E.play(o,'Growl',{once:true,fade:.12});E.sfx('growl',1,1.05);await E.wait(1.5);shot=()=>{const d=dir();return[V(m.x+d.x*2.3+d.z*.9,me.y+1.9,m.z+d.z*2.3-d.x*.9),V(P.x,L.y+.8,P.z)]};camera(0,true);E.sfx('howl',.9,.8);await E.wait(.45)}
  else{shot=low(L,tall()?3.9:2.9,.95,.6,.72);camera(0,true);w.forEach((a,i)=>E.wait(i*.18).then(()=>{E.play(a,'Growl',{once:true,fade:.12});if(i<2)E.sfx('growl',.95,1+.12*i)}));await E.wait(1.35);
   shot=()=>{const d=dir();return[V(m.x+d.x*1.7+d.z*1.15,me.y+1.35,m.z+d.z*1.7-d.x*1.15),V((P.x+m.x)/2,me.y+.95,(P.z+m.z)/2)]};camera(0,true);E.play(L,'Lunge',{once:true,fade:.08});await E.wait(.50);E.sfx('growl',1,1.3);snow(P.x,L.y,P.z,12);const a=P.clone(),d=dir(),R=Math.max(0,Math.hypot(m.x-a.x,m.z-a.z)-1.25);await E.tween(.40,q=>{P.x=a.x-0+d.x*R*q;P.z=a.z+d.z*R*q})}
  E.sfx('special',.8,.8);E.sfx('swing',.7,.6);await E.swirl();mode='off';shot=null;act.hidden=goal.hidden=true;fade.style.opacity=0;fade.hidden=true;
  E.fight(n,async()=>{F.fights=n+1;if(n===E.FIGHTS.length-1)F.done=true;busy=false;mode='talk';fade.hidden=false;fade.style.opacity=1;E.enter();await enter('trail',c[0]+.2,c[2]+1.6,Math.PI);save();E.music('mountain');await dark(0,.6);mode='walk';if(F.done)await ending();else{const l=LINES.won[n][0];E.voice(...l);E.say('Dax: "'+l[1]+'"',3)}})}
'''+s[j:]
r("g=A.height(a.pos.x,a.pos.z);a.y+=","g=a.lift??A.height(a.pos.x,a.pos.z);a.y+=")
r("const g=a.lift??","const g=a.lift??")
# frame extras
r("walk(d);if(dax?.root.visible)follow(d);","walk(d);for(const l of loose_){l.g.rotation.y=t*.8;l.g.glint.material.opacity=.25+.45*Math.max(0,Math.sin(t*2.6+l.q.x))**3;l.g.glint.scale.setScalar(.35+.4*Math.max(0,Math.sin(t*2.6+l.q.x))**3)}duvet?.(d);if(dax?.root.visible)follow(d);")
# input
r("const k=e.key.toLowerCase(),b=[...box","const k0=e.key.toLowerCase(),k=k0==='z'?'enter':k0,b=[...box")
r("if(line?.pick&&line.n>=line.full.length){","if(mode==='menu'){const q=[...pan.querySelectorAll('button:not(:disabled)')],i=q.indexOf(document.activeElement);if(k==='escape'||k==='x'||k==='c'){if(!e.repeat)panOff?.();e.preventDefault()}else if(/^(arrowdown|arrowright|s|d)$/.test(k)){q[(i+1)%q.length]?.focus();E.sfx('move');e.preventDefault()}else if(/^(arrowup|arrowleft|w|a)$/.test(k)){q[(i-1+q.length)%q.length]?.focus();E.sfx('move');e.preventDefault()}else if((k==='enter'||k==='e'||k===' ')&&!e.repeat){(q[i]??q[0])?.click();e.preventDefault()}return}\n  if(k==='x'&&line){if(!e.repeat){if(line.pick&&line.n>=line.full.length)b.at(-1).click();else next()}e.preventDefault();return}if(k==='c'&&mode==='walk'){if(!e.repeat)bag();e.preventDefault();return}\n  if(line?.pick&&line.n>=line.full.length){")
r("else if((k==='e'||k===' '||k==='enter')&&i<0&&!e.repeat){b[0].focus();e.preventDefault()}return}","else if((k==='e'||k0==='z')&&i>=0&&!e.repeat){b[i].click();e.preventDefault()}else if((k==='e'||k===' '||k==='enter')&&i<0&&!e.repeat){b[0].focus();e.preventDefault()}return}")
r("[el('kbd',{textContent:'E'})]","[el('kbd',{textContent:'Z'})]")
r("joy={id:null,x:0,y:0}","joy={id:null,x:0,y:0,far:false}"); r("joy.id=null;joy.x=joy.y=0;swing=null;stick.hidden=true};","joy.id=null;joy.x=joy.y=0;joy.far=false;swing=null;stick.hidden=true;fingers.clear()};")
r("const l=Math.hypot(x,y);if(l>1){x/=l;y/=l}joy.x=x;","const l=Math.hypot(x,y);joy.far=l>(joy.far?1.25:1.5);if(l>1){x/=l;y/=l}stick.classList.toggle('far',joy.far);joy.x=x;")
r("{joy.id=null;joy.x=joy.y=0;stick.hidden=true}if(swing","{joy.id=null;joy.x=joy.y=0;joy.far=false;stick.hidden=true}fingers.delete(e.pointerId);pinch=0;if(swing")
r("cv.addEventListener('pointerdown',e=>{if(!on())return;if(line){next();return}","const fingers=new Map();let pinch=0;const gap=()=>{const[a,b]=[...fingers.values()];return Math.hypot(a[0]-b[0],a[1]-b[1])};cv.addEventListener('wheel',e=>{if(!on()||mode==='menu')return;e.preventDefault();zoomBy(Math.exp(clamp(e.deltaY*(e.deltaMode?30:1),-120,120)*.0014))},{passive:false});\n cv.addEventListener('pointerdown',e=>{if(!on())return;if(line){next();return}if(e.pointerType!=='mouse'){fingers.set(e.pointerId,[e.clientX,e.clientY]);if(fingers.size===2&&Math.hypot(joy.x,joy.y)<.3){pinch=gap();joy.id=null;joy.x=joy.y=0;swing=null;stick.hidden=true;return}}")
r("cv.addEventListener('pointermove',e=>{","cv.addEventListener('pointermove',e=>{if(fingers.has(e.pointerId)){fingers.set(e.pointerId,[e.clientX,e.clientY]);if(pinch&&fingers.size>=2){const g=gap();if(g>20){zoomBy(pinch/g);pinch=g}return}}")
r("'Walk with WASD or the arrow keys. E to use things.',5)","'WASD or arrow keys to walk. Z or E to use things, C for the menu.',5)")
r("const tip=()=>E.say(","document.getElementById('o-bag').onclick=()=>{if(mode==='menu')panOff?.();else bag()};const tip=()=>{hintAt=t+6;E.say("); r("Drag on the right to look around'","Drag on the right to look around'",0)
r("C for the menu.',5);","C for the menu.',5)};")
r("function frame(d){t+=d;if(mode==='off')return;","function frame(d){t+=d;if(mode==='off')return;const bb=$('o-bag');if(bb.hidden!==(mode!=='walk'))bb.hidden=mode!=='walk';")
r("hide(){mode='off';line=null;","hide(){mode='off';$('o-bag').hidden=true;auto=null;panOff=null;pan.hidden=true;E.hush();line=null;")
r("fade:+fade.style.opacity,","fade:+fade.style.opacity,zoom,v:me?.v,gold:F.gold,bag:{...F.bag},hp:F.hp,near_:!!near,")
r("  debug:{warp(","  get F(){return F},\n  debug:{bag,shop,zoomBy,go,ambush,get shot(){return shot},set shot(v){shot=v},get A(){return A},get me(){return me},get dax(){return dax},warp(")
# --- start
i=s.index("  async start(name,saved){"); 
s=s[:i]+'''  async start(name,saved){heroN=name;F={...fresh(),...(saved?.F??{})};for(const k of['bag','own','gear','hp','got'])F[k]=structuredClone(F[k]);if(me){drop(me);me=null}if(dax){drop(dax);dax=null}auto=null;duvet?.off();ran=false;strolled=0;mode='talk';line=null;busy=true;knocks=0;fade.hidden=false;fade.style.opacity=1;cap('Loading…');
   if(saved){const a=saved.at;await enter(...a);cap('');E.music(a[0]==='trail'?'mountain':'town');await dark(0,.8);mode='walk';busy=false;hintAt=t+3;E.say(HOME[a[0]],2);return}
   E.voicePreload([...LINES.shout1,...LINES.shout2,...LINES.shouts,...LINES.mom.first]);await enter('house',BED[0],BED[1],Math.PI/2);cap('');model('dax');get('town');
   // black, somebody at the door, then the room: he is dead asleep until the third knock
   const w=tall(),C=w?[[V(-.6,1.75,1.6),V(-3.2,.70,-1.55)],[V(-.2,1.75,2.5),V(-2.7,.95,-1.45)]]:[[V(-1.30,1.62,.35),V(-3.15,.66,-1.55)],[V(-.75,1.62,1.35),V(-2.75,1.0,-1.5)]];let ct=0,skip=false;shot=()=>{const e=clamp((ct-4.2)/3.6,0,1),q=e*e*(3-2*e);return[C[0][0].clone().lerp(C[1][0],q),C[0][1].clone().lerp(C[1][1],q)]};camera(0,true);cover();E.play(me,'Wake',{once:true,fade:0});const W=me.acts.Wake;W.timeScale=0;
   await E.wait(1.0);E.sfx('knock',.9);cap('Knock, knock, knock.');await E.wait(1.8);E.voice(...LINES.shout1[0]);cap('"'+LINES.shout1[0][1]+'"');await E.wait(1.7);cap('');W.timeScale=.35;await dark(0,1.5);await E.wait(.7);knockAt=t+30;
   E.sfx('bang',1);shakeT=.55;W.time=.5;W.timeScale=1.05;await E.wait(.32);E.voice(...LINES.shout2[0]);E.say('"'+LINES.shout2[0][1]+'"',2);skipOpen=()=>{skip=true};E.music('town');const T0=t;
   while(W.time<W.getClip().duration-.03&&!skip){ct=t-T0+.4;await E.wait(0)}skipOpen=null;if(skip){await dark(1,.2);E.play(me,'Idle',{fade:0});duvet?.off()}shot=null;rest(me,.3);if(skip){camera(0,true);await dark(0,.3)}knockAt=t+3;mode='walk';busy=false;quest();save();tip()}}}
'''
# blanket
r(" // ------------------------------------------------------------ every frame\n",''' // ------------------------------------------------------------ the quilt: lies over him while he sleeps, slides down as he sits up, stays rumpled at the foot of the bed
 const BED=[-2.67,-1.6];let duvet=null,skipOpen=null;
 function cover(){duvet?.off();const N=18,M=26,g=new T.PlaneGeometry(1,1,N,M),p=g.attributes.position,uv=g.attributes.uv,x0=-4.36,x1=-3.10,zt=-2.06,zb=-.60,B=['head','chest','spine','hips','thigh.L','thigh.R','shin.L','shin.R','foot.L','foot.R','hand.L','hand.R'].map(n=>me.bone(n)).filter(Boolean),R={head:0,chest:.17,spine:.16,hips:.17,thigh:.13,shin:.10,foot:.10,hand:.07},v=V(),pts=[];
  const m=new T.MeshLambertMaterial({color:0xd8d2d6,side:T.DoubleSide}),o=new T.Mesh(g,m),sh=new T.Mesh(new T.PlaneGeometry(1.20,1.46).rotateX(-Math.PI/2),new T.MeshLambertMaterial({color:0xe4dccf}));sh.position.set(-3.75,.672,-1.40);new T.TextureLoader().load('tex/art.jpg',t=>{t.colorSpace=T.SRGBColorSpace;t.flipY=false;m.map=t;m.color.set(0xffffff);m.needsUpdate=true});
  for(let j=0;j<=M;j++)for(let i=0;i<=N;i++)uv.setXY(j*(N+1)+i,(386.5+251*i/N)/1024,(258.5+251*j/M)/1024);S.add(o,sh);o.frustumCulled=false;let down=0;const H=new Float32Array((N+1)*(M+1)),H2=new Float32Array(H.length);
  duvet=d=>{const T_=(me.acts.Wake?.time??99)*30,want=me.clip!=='Wake'?1:clamp((T_-52)/26,0,1)*.42+clamp((T_-128)/34,0,1)*.58;down+=(want-down)*(1-Math.exp(-d*9));me.root.updateMatrixWorld(true);pts.length=0;for(const b of B){const n=b.name.replace(/[._]?[LR]$/,'');b.getWorldPosition(v);pts.push([v.x,v.y,v.z,R[n]??.1]);const c=b.children.find(c=>B.includes(c));if(c){const w=V();c.getWorldPosition(w);for(const q of[.33,.67])pts.push([v.x+(w.x-v.x)*q,v.y+(w.y-v.y)*q,v.z+(w.z-v.z)*q,(R[n]??.1)*.95])}}
   const top=zt+(zb-.34-zt)*down;for(let j=0;j<=M;j++)for(let i=0;i<=N;i++){const k=j*(N+1)+i,x=x0+(x1-x0)*i/N,q=j/M,z=top+(zb-top)*q;let h=.690+.012*Math.sin(x*9+z*5)+down*(.05+.055*Math.abs(Math.sin(q*13+x*3.1)))*(1-q*.6);if(down<.98)for(const[a,b,c,r]of pts){if(b>1.12)continue;const D=Math.hypot(x-a,z-c),f=b+r-Math.max(0,D-r*.35)**1.5*1.9;if(D<.5&&f>h)h=h+(f-h)*(1-down*.9)}const e=Math.min(i,N-i);if(e<1)h-=.13;H[k]=h}
   for(let n=0;n<2;n++){H2.set(H);for(let j=0;j<=M;j++)for(let i=1;i<N;i++){const k=j*(N+1)+i,a=j?k-N-1:k,b=j<M?k+N+1:k;H[k]=.4*H2[k]+.15*(H2[k-1]+H2[k+1]+H2[a]+H2[b])}}
   for(let j=0;j<=M;j++)for(let i=0;i<=N;i++){const k=j*(N+1)+i;p.setXYZ(k,x0+(x1-x0)*i/N,H[k],top+(zb-top)*j/M)}p.needsUpdate=true;g.computeVertexNormals();if(A?.name!=='house')duvet.off()};
  duvet.off=()=>{S.remove(o,sh);g.dispose();duvet=null};duvet(0)}
 // ------------------------------------------------------------ every frame
''')
r("const doIt=()=>{if(line)next();","const doIt=()=>{if(skipOpen){skipOpen();return}if(line)next();")
open(f,'w').write(s)
# ================================================================ second round
s=open(f).read()
# rooms: the house and the inn share camera and light rules
r("const tall=()=>innerWidth/innerHeight<.85;","const tall=()=>innerWidth/innerHeight<.85,IN=()=>A.name==='house'||A.name==='inn';")
for a,b in (("else if(A.name==='house'){const w=tall();","else if(IN()){const w=tall();"),("if(A.name==='house')return;const m=me.pos.clone().lerp(b.pos,.5)","if(IN()){const m=me.pos.clone().lerp(b.pos,.5),w=tall();shot=()=>[V(m.x*.82,1.95,Math.max(me.pos.z,b.pos.z)+(w?4.1:3.0)),V(m.x,w?.95:1.08,m.z)];return}const m=me.pos.clone().lerp(b.pos,.5)"),("const a=A.name==='house'?Math.PI:cy","const a=IN()?Math.PI:cy"),("fast?(A.name==='house'?2.9:RUN):A.name==='house'?1.6:WALK","fast?(IN()?2.9:RUN):IN()?1.6:WALK"),("if(A.name!=='house'&&t-manual>1.3)","if(!IN()&&t-manual>1.3)"),("L=A.name==='house'?1:","L=IN()?1:"),("A.name==='house'?0:cam.position.distanceTo","IN()?0:cam.position.distanceTo"),("wantDax=A.name!=='house'","wantDax=!IN()"),("dax&&A.name!=='house'&&F.geared","dax&&!IN()&&F.geared"),("if(A.name==='town')for(const q of VILLAGE){","for(const q of VILLAGE.filter(q=>(q.area??'town')===A.name)){"),("const HOME={house:'Home',","const HOME={house:'Home',inn:'The Copper Kettle',"),("const LIGHT={","const LIGHT={inn:{sky:0xffdcb4,ground:0x9a7258,k:2.4,sun:0xffc88a,s:.9,at:[2,3,5]},")): r(a,b)
r("p=V(clamp(m.x*(w?.85:.42),-3.2,3.2),","const X=A.name==='inn'?1.4:1;p=V(clamp(m.x*(w?.85:.42*X),-3.2*X,3.2*X),"); r("l=V(clamp(m.x*(w?.9:.62),-3.4,3.4),","l=V(clamp(m.x*(w?.9:.62),-3.4*X,3.4*X),")
r("SA=V(-Math.sin(Math.PI/12),0,-Math.cos(Math.PI/12)).normalize()","SA=V(-Math.sin(153*Math.PI/180),0,-Math.cos(153*Math.PI/180))")
# conversations with answers
i=s.index(" async function talk(lines,who){"); j=s.index(" async function ask(",i)
s=s[:i]+r''' // a conversation: plain lines, lines with answers, and questions that come back until you say goodbye (see lines.js)
 const DO={rest:()=>nap()};let camBy=null,speaker=null,partner=null;const cast=(n,who)=>n==='Hero'?me:n==='Dax'?dax:folk.find(a=>a.name===n)??who;
 async function conv(lines,who){E.voicePreload(lines);for(const[n,s,opts,again]of lines){const a=cast(n,who);speaker=n?a:null;camBy?.(n);if(a?.acts.Talk&&a!==me)E.play(a,'Talk',{fade:.2});
   if(!opts)await say(n==='Hero'?heroN:n,s,null,n);
   else{const L=[...opts];let q=s;for(;;){const i=await say(n,q,L.map(o=>o[0]),n),b=L[i][1],last=i===L.length-1;if(a&&a!==me&&a.acts.Talk)rest(a);if(typeof b==='string'){box.hidden=true;shot=null;await DO[b]();return true}if(await conv(b,who))return true;if(!again||last)break;L.splice(i,1);q=again;speaker=a;camBy?.(n)}}
   if(a&&a!==me&&a.acts.Talk)rest(a)}}
 async function talk(lines,who){const keep=mode;mode='talk';partner=who??null;await conv(lines,who);box.hidden=true;shot=null;partner=speaker=null;mode=keep==='talk'?'walk':keep}
'''+s[j:]
r("onclick:()=>{if(!line?.pick)return;line=null;","onclick:()=>{if(!line?.pick||line.open===undefined||t-line.open<.22)return;line=null;")
r("box.children[2].hidden=n<line.full.length||!line.pick}","const hid=n<line.full.length||!line.pick;if(!hid&&line.open===undefined){line.open=t;if(!touch)requestAnimationFrame(()=>box.querySelector('.ask button')?.focus({preventScroll:true}))}box.children[2].hidden=hid}")
# looking: the head and neck turn to whatever has his attention; people look back
r(" // ------------------------------------------------------------ every frame\n",r''' const gA=V(),gB=V(),gQ=new T.Quaternion(),gP=new T.Quaternion(),gE=new T.Euler(),eyes=a=>gB.set(a.pos.x,a.pos.y+(a.kind==='wolf'?.8*(a.size??1):1.52*(a.size??1)),a.pos.z);
 function gaze(a,d){const B=a.gz??=['neck','head'].map(n=>({b:a.bone(n),base:new T.Quaternion(),mine:new T.Quaternion(9,9,9,9)})).filter(q=>q.b);if(!B.length)return;for(const q of B){if(q.b.quaternion.equals(q.mine))q.b.quaternion.copy(q.base);else q.base.copy(q.b.quaternion)}
  let y=0,p=0;const g=a.look;if(g){const o=g.isVector3?g:eyes(g);B.at(-1).b.getWorldPosition(gA);const dx=o.x-gA.x,dz=o.z-gA.z,q=turn(a.root.rotation.y,Math.atan2(dx,dz));if(Math.abs(q)<2.1){y=clamp(q,-1.05,1.05);p=clamp(Math.atan2(o.y-gA.y-.06,Math.hypot(dx,dz)),-.75,.55)}}
  const k=1-Math.exp(-d*7);a.gy=(a.gy??0)+(y-(a.gy??0))*k;a.gp=(a.gp??0)+(p-(a.gp??0))*k;if(Math.abs(a.gy)+Math.abs(a.gp)<.004)return;const r0=a.root.rotation.y;
  B.forEach((q,i)=>{const w=i?.62:.38;gE.set(-a.gp*w,r0+a.gy*w,0,'YXZ');gQ.setFromEuler(gE);gE.set(0,-r0,0);gQ.multiply(gP.setFromEuler(gE));q.b.parent.getWorldQuaternion(gP);q.b.quaternion.premultiply(gP).premultiply(gQ).premultiply(gP.invert());q.mine.copy(q.b.quaternion)})}
 // what each thing's middle is, so that he looks at the thing and not at the floor in front of it
 const SEE={house:{'Go outside':[1.25,1.2,-3.3],'Answer the door':[1.25,1.2,-3.3],'Put on your coat':[3.95,1.2,-3],Wardrobe:[3.95,1.2,-3],Sword:[3,1.3,-3.2],Bed:[-3.75,.6,-1.6],Portrait:[-2.75,1.8,-3.27],Bookshelf:[-4.5,1.2,2.35],Fireplace:[-4.4,.45,.15],Breakfast:[-.35,.8,.65],Window:[-.55,1.6,-3.3],Cabinet:[4.45,.5,-1.35],Barrel:[4.2,.8,2.85]},
  inn:{'Go outside':[.6,1.2,-3.7],Stairs:[4.4,1.3,-3.2],Fireplace:[5.8,.85,-.35],'Room keys':[-6.15,1.75,-.2],Table:[-.75,.8,1.05],Window:[2.1,1.7,-3.7],Barrel:[-5.75,.8,3]},
  town:{'Go inside':[-13,1.6,12.8],'Go into the inn':[12.6,1.6,12.4],Fountain:[0,2.7,0],Crates:[17.9,.5,13.3],'Bell tower':[9.6,5.5,-15],'Copper boiler':[6.2,1.8,-28.6],'Blue door':[-10.2,1.4,-15.9],'Green door':[-28.4,1.5,12.6],Door:[27.3,1.5,12.3],'Vegetable patch':[13.5,1.4,24.3],Sign:[3.2,1.6,-37.2]},trail:{}};
 const aim=s=>{const w=s.who?.();if(w)return w;const p=SEE[A.name]?.[s.label];if(p)return V(...p);const l=loose_.find(l=>l.q.t&&s.id===l.id);if(l)return l.g.position.clone();const f=A.name==='trail'&&s.label==='Shrine'?A.info.spots[2]:null;return f?V(f[0],A.height(f[0],f[2])+2.0,f[2]-3.2):V(s.x,A.height(s.x,s.z)+1.0,s.z)};
 // turn on the spot, small steps, then look; the camera comes round to see what he sees
 async function attend(s){const g=aim(s),q=g.isVector3?g:g.pos,dx=q.x-me.pos.x,dz=q.z-me.pos.z;if(Math.hypot(dx,dz)>.12)me.yaw=Math.atan2(dx,dz);me.look=g;busy=true;mode='talk';const n=Math.abs(turn(me.root.rotation.y,me.yaw));if(n>.45){E.play(me,clip(me,'Walk'),{fade:.12,speed:.9});await E.wait(.16+n*.13);rest(me,.2)}await E.wait(.10);
  if(g.isVector3&&!/^(Go |Answer|Put on)/.test(s.label))lookShot(g);busy=false;mode='walk';return s.go()}
 function lookShot(g){const m=me.pos,w=tall();if(IN()){const x=(m.x+g.x)/2,z=Math.max(m.z,g.z);shot=()=>[V(x*.84,Math.max(1.85,g.y+.75),z+(w?3.6:2.75)),V(x*.4+g.x*.6,(g.y+1.15)/2,(m.z+g.z)/2)];return}
  let dx=g.x-m.x,dz=g.z-m.z;const l=Math.hypot(dx,dz)||1;dx/=l;dz/=l;let best=[1e9];for(const s of[1,-1])for(const k of[1,.7]){const x=m.x-dx*(w?2.7:2.1)*k-dz*s*1.05*k,z=m.z-dz*(w?2.7:2.1)*k+dx*s*1.05*k,o=(A.dist(x,z)<.25?50:0)+(clear(m.x,me.y+1.4,m.z,x,me.y+1.8,z)<.98?20:0)+(1-k)*4+(s<0?1:0);if(o<best[0])best=[o,x,z]}if(best[0]>=20)return;
  const y=me.y+(g.y-me.y>2.5?1.25:1.8),e=Math.min(1,2.4/l);shot=()=>[V(best[1],Math.max(y,A.height(best[1],best[2])+.4),best[2]),V(m.x+(g.x-m.x)*e*.75,me.y+1.2+(g.y-me.y-1.2)*.55,m.z+(g.z-m.z)*e*.75)]}
 function heads(){const talk_=mode==='talk';me.look=talk_?(speaker&&speaker!==me?speaker:partner??me.look):near?near.g??=aim(near):null;if(!talk_&&!near)me.look=null;const seen=(a,r)=>Math.hypot(a.pos.x-me.pos.x,a.pos.z-me.pos.z)<r;for(const a of folk)a.look=a.go?null:talk_&&speaker&&speaker!==a&&seen(a,6)?speaker:seen(a,talk_?5:2.8)?me:null;if(dax)dax.look=talk_&&speaker&&speaker!==dax&&seen(dax,6)?speaker:dax.v<.12&&seen(dax,4)?me:null;for(const a of wolves)a.look=null}
 // ------------------------------------------------------------ signposts on the screen: the way home, and where the quest wants him
 const marks=[0,1].map(i=>{const e=el('div',{className:'mark'+(i?' q':''),hidden:true},el('b'),el('i'));document.body.append(e);return e}),mV=V();
 function signs(){const L=[null,null];if(mode==='walk'&&!busy){if(A.name==='town'){const home=F.asked&&!F.geared||F.done&&!F.told;L[home?1:0]=['Home',-13,3.6,12.8];if(F.geared&&!F.done)L[1]=['North gate',0,3.2,-39.6]}else if(A.name==='trail'&&!F.done){const p=A.info.spots[F.fights??0];if(p)L[1]=[(F.fights??0)<2?'Wolves':'Shrine',p[0],p[1]+2.4,p[2]]}}
  L.forEach((q,i)=>{const e=marks[i],D_=q?Math.hypot(q[1]-me.pos.x,q[3]-me.pos.z):0;if(!q||D_<(i?4:9)){e.hidden=true;return}e.hidden=false;mV.set(q[1],q[2],q[3]).project(cam);let x=mV.x,y=mV.y;const back=mV.z>1;if(back){x=-x;y=-y}const X=1-96/innerWidth,top=1-(tall()?230:170)/innerHeight*1,bot=-1+(tall()?430:210)/innerHeight,out=back||Math.abs(x)>X||y>top||y<bot;if(back){const k=X/Math.max(Math.abs(x),.001);x*=k;y=-.2}x=clamp(x,-X,X);y=clamp(y,bot,top);e.style.transform=`translate(${((x*.5+.5)*innerWidth).toFixed(1)}px,${((.5-y*.5)*innerHeight).toFixed(1)}px)`;const s=q[0]+' '+Math.round(D_)+' m';if(e.firstChild.textContent!==s)e.firstChild.textContent=s;e.dataset.at=!out?'down':x>=X-.01?'right':x<=-X+.01?'left':'down'})}
 // ------------------------------------------------------------ coming home after the alpha: down the road together, and the village is waiting
 const send=(a,x,z,v=1.4)=>new Promise(ok=>{a.go?.ok();a.go={x,z,v,ok}}),march=(a,d)=>{const q=a.go,x=q.x-a.pos.x,z=q.z-a.pos.z,l=Math.hypot(x,z);if(l<=q.v*d+.01){a.pos.x=q.x;a.pos.z=q.z;a.go=null;pace(a,0);q.ok();return}a.pos.x+=x/l*q.v*d;a.pos.z+=z/l*q.v*d;a.yaw=Math.atan2(x,z);pace(a,q.v)};
 async function homecoming(){busy=true;mode='talk';act.hidden=true;goal.hidden=true;const w=tall(),W=n=>folk.find(a=>a.name===n),pip=W('Pip'),smith=W('Smith'),old=W('Old Brannoch'),mil=W('Miller');folk.forEach(a=>a.hold=1);
  put(me,.55,-38.2,0);put(dax,-.65,-38.0,0);rest(me,0);rest(dax,0);E.music('town');E.sfx('flawless',.8);let q0=t;shot=()=>[V(2.6,3.6+(t-q0)*.12,-43.4+(t-q0)*.5),V(-.6,2.0,-26)];camera(0,true);const a=to(.35,-29.6,1.25),b=send(dax,-.85,-29.4,1.25);await dark(0,1.1);await E.wait(2.1);
  shot=()=>[V(me.pos.x+(w?.4:1.5),me.y+1.5,me.pos.z+(w?4.2:3.1)),V((me.pos.x+dax.pos.x)/2,me.y+1.18,me.pos.z)];camera(0,true);partner=dax;await conv(LINES.home1,dax);box.hidden=true;await dark(1,.4);auto?.ok();auto=null;dax.go?.ok();dax.go=null;
  const set=(p,x,z,y)=>{if(p){put(p,x,z,y);p.home=y;rest(p,0)}};put(me,-1.0,-11.2,0);put(dax,-2.2,-11.0,0);rest(me,0);rest(dax,0);set(smith,.35,-6.0,Math.PI);set(old,-3.7,-6.3,2.7);set(mil,-4.6,-7.4,2.2);set(pip,-1.5,-4.9,Math.PI);
  const crowd_=()=>[V(w?-.4:.75,2.0,w?-13.4:-12.2),V(-1.65,.98,-6.6)],us=()=>[V(w?-.9:.55,1.55,w?-4.6:-5.7),V(-1.6,1.18,-8.8)];shot=crowd_;camera(0,true);const g=to(-1.0,-8.9,1.4),h=send(dax,-2.2,-8.8,1.4);dark(0,.5);await E.wait(.5);send(pip,-1.55,-7.5,2.6).then(()=>pip.yaw=Math.PI);camBy=n=>{const s=n==='Hero'||n==='Dax'?us:crowd_;if(shot!==s){shot=s;camera(0,true)}};partner=null;await Promise.all([conv(LINES.home2,pip),g,h]);await conv(LINES.home3.slice(0,1),smith);camBy=null;box.hidden=true;
  await dark(1,.4);for(const p of folk){p.go=null;const v=VILLAGE.find(v=>v.name===p.name),at=v.at??W[v.walk[0]];put(p,...at,v.yaw??0);p.home=v.yaw;p.i=1;p.hold=0;rest(p,0)}face(me,dax);face(dax,me);me.root.rotation.y=me.yaw;dax.root.rotation.y=dax.yaw;shot=null;frameTwo(dax);if(!shot)shot=us;camera(0,true);await dark(0,.5);partner=dax;await conv(LINES.home3.slice(1),dax);box.hidden=true;partner=speaker=null;
  F.back=true;shot=null;(async()=>{for(const[x,z]of[[-4.9,-6.2],[-5.0,0],[-3.9,1.7]])await send(dax,x,z,1.5);dax.yaw=2})();busy=false;mode='walk';manual=t;save();refresh();quest();E.say('Your house has the blue roof. Follow the Home marker.',4)}
 // ------------------------------------------------------------ every frame
''')
r("E.blend(a,d);a.mx.update(d)}","E.blend(a,d);a.mx.update(d);gaze(a,d)}")
r("for(const a of folk)stroll(a,d);","heads();for(const a of[dax,...folk])if(a){if(a.go)march(a,d);else if(a!==dax)stroll(a,d)}")
r("if(!q?.path||a.hold)return a.hold&&pace(a,0);","if(!q?.path||a.hold)return a.hold&&a.v>=.12&&pace(a,0);")
r("camera(d);if(dax?.root.visible){const ax","camera(d);signs();if(dax?.root.visible){const ax")
i=s.index(" const doIt=()=>{"); j=s.index("\n",i)
s=s[:i]+" const doIt=()=>{if(skipOpen){skipOpen();return}if(line)next();else if(mode==='walk'&&near&&!busy){const s=near;act.hidden=true;near=null;E.sfx('pick',.7);attend(s)}};"+s[j:]
r("hide(){mode='off';","hide(){mode='off';marks.forEach(e=>e.hidden=true);camBy=speaker=partner=null;")
r("E.sfx('special',.8,.8);E.sfx('swing',.7,.6);await E.swirl()","marks.forEach(e=>e.hidden=true);E.sfx('special',.8,.8);E.sfx('swing',.7,.6);await E.swirl()")
r("'Pick up',()=>take(l.id))","'Pick up',()=>take(l.id)),id:l.id})") if 0 else None
r("...loose_.map(l=>D(...(l.q.at??[l.q.x,l.q.z]),l.q.r??1.05,'Pick up',()=>take(l.id)))","...loose_.map(l=>({...D(...(l.q.at??[l.q.x,l.q.z]),l.q.r??1.05,'Pick up',()=>take(l.id)),id:l.id}))")
r("debug:{bag,","debug:{homecoming,attend,conv,LINES,")
open(f,'w').write(s)
c=open('style.css').read()
if '.mark{' not in c: open('style.css','a').write('''.mark{position:fixed;left:0;top:0;pointer-events:none;z-index:0;color:#fff;font-size:17px;font-weight:700;text-shadow:0 1px 3px #000,0 0 2px #000}.mark b{position:absolute;transform:translate(-50%,-100%);white-space:nowrap;padding:1px 9px;background:#1b1623b0;border-radius:4px;bottom:10px}.mark b{transform:translateX(-50%)}.mark.q{color:#ffd56a}.mark i{position:absolute;width:0;height:0;left:-7px;top:-6px;border:7px solid transparent;border-top:9px solid currentColor;border-bottom:0}.mark[data-at=right] b{left:auto;right:-6px;transform:none}.mark[data-at=left] b{left:-6px;transform:none}.mark[data-at=right] i{left:0;border:7px solid transparent;border-left:9px solid currentColor;border-right:0}.mark[data-at=left] i{left:-9px;border:7px solid transparent;border-right:9px solid currentColor;border-left:0}
''')

# ================================================================ third round: the walk home, Mom, the stranger
s=open(f).read()
i=s.index(" async function shrine(){"); j=s.index(" async function ending(){",i)
s=s[:i]+" async function shrine(){return look1(F.done?'The crystal is ringing. You can feel it through your boots.':'The crystal is dark. There are claw marks all over the stone.')()}\n"+s[j:]
r("dax);setGoal('Go home and tell Mom');refresh()}","dax);quest();refresh();save()}")
i=s.index("setGoal(F.done?(F.told?"); j=s.index(":F.geared?",i)
s=s[:i]+"setGoal(F.done?(!F.back?'Walk back down to the village':!F.told?'Go home and tell Mom':!F.mage?'Meet the stranger behind the inn':F.mage==='follow'?'Follow Sable':'')"+s[j:]
r("mode='walk';E.say(HOME[n],2)}\n async function go(","mode='walk';if(n==='house'&&F.done&&!F.told)return supper();E.say(HOME[n],2)}\n async function go(")
r("async function mom(){const m=folk[0];","async function mom(){if(F.done&&!F.told)return supper();const m=folk[0];")
r("dax&&!IN()&&F.geared&&!(F.done&&A.name==='town')","dax&&!IN()&&F.geared&&!F.mage&&!(F.done&&A.name==='town')")
r("wantDax=!IN()","wantDax=!IN()&&!(F.mage&&A.name==='trail')")
r("mom:{Walk:.63,","mage:{Walk:1.19,Run:2.52},mom:{Walk:.63,")
r("n==='Dax'?dax:folk.find","n==='Dax'?dax:n==='???'||n==='Sable'?mage:folk.find")
r("const DO={rest:()=>nap()};","const DO={rest:()=>nap(),follow:()=>follow_(LINES.alleyYes),refuse:()=>conv(LINES.alleyNo,mage),fine:()=>follow_(LINES.fine)};let mage=null;")
r("async function crowd(){","async function crowd(){if(mage){drop(mage);mage=null}lead=null;")
r("finds()}\n","if(A.name==='town'&&F.told&&(!F.mage||F.mage==='follow')||A.name==='trail'&&F.mage){await robed(F.mage?0:1);if(!F.mage)put(mage,...ALLEY,-Math.PI/2);else if(A.name==='town'){put(mage,15.6,3.4,-Math.PI/2);guide(0,-38.6)}else if(F.mage==='follow'){put(mage,.5,-2.6,Math.PI);guide(A.info.spots[2][0]+1.1,A.info.spots[2][2]+2.6)}else put(mage,A.info.spots[2][0]+1.1,A.info.spots[2][2]+2.6,Math.PI);rest(mage,0)}finds()}\n")
r("...people(),\n   D(11.35","...people(),...(mage&&!F.mage?[{who:()=>mage,r:2.1,label:'Talk to the stranger',go:alley}]:[]),\n   D(11.35")
# directions
i=s.index(" async function chat(a){"); j=s.index("\n",i)
s=s[:i]+r''' // after the fight anybody can be asked the way: to the inn, and (they do look at you a bit) to your own house
 const ways=n=>{const w=LINES.ask[n],o=[];if(!w||!F.back)return[];if(F.told&&!F.mage)o.push(["Where's the inn?",w.inn]);o.push(["Where's my house?",w.home],["That's all, thanks.",[]]);return[[n,w.more[0][1],o,w.more[0][1]]]};
 async function chat(a){a.yaw=Math.atan2(me.pos.x-a.pos.x,me.pos.z-a.pos.z);face(me,a);a.hold=1;frameTwo(a);await talk([...fl(a.name)(),...ways(a.name)],a);a.hold=0;if(a.home!==undefined)a.yaw=a.home}'''+s[j:]
r("L.splice(i,1);q=again;","L.splice(i,1);if(L.length<2)break;q=again;")
r("F.dd=1;return talk(LINES.dax[k],dax)}","F.dd=1;return talk([...(F.told?[]:LINES.dax[k]),...ways('Dax')],dax)}")
r("await talk(fl('Smith')(),a)}else{const","await talk([...fl('Smith')(),...ways('Smith')],a)}else if(F.back)await talk(ways('Smith'),a);else{const")
# the stranger
r(" // ------------------------------------------------------------ coming home after the alpha",r''' // ------------------------------------------------------------ the stranger. hood: 1 up, 0 down on the shoulders
 const ALLEY=[17.2,3.4];let lead=null;async function robed(h){if(mage)drop(mage);mage=person(await model('mage'),'mage',{name:h?'???':'Sable'});mage.hood=h;return mage}
 function hoodPose(a){const u=1-a.hood,H=a.hb??=Object.fromEntries(['hood','shade','fringe','cowl'].map(n=>{const b=a.bone(n);return[n,{b,q:b.quaternion.clone()}]})),k=(n,v)=>H[n].b.scale.setScalar(Math.max(v,.001)),up=(a,b,x)=>{const q=clamp((x-a)/(b-a),0,1);return q*q*(3-2*q)};
  k('hood',u>.97?0:1-.42*up(.35,1,u));k('shade',u>.5?0:1-.16*up(0,.5,u));k('fringe',u<.04?0:.80+.20*up(.1,.65,u));k('cowl',u<.7?0:up(.6,1,u));
  const r0=a.root.rotation.y,b=H.hood.b;b.quaternion.copy(H.hood.q);gE.set(-2.0*up(.1,1,u),r0,0,'YXZ');gQ.setFromEuler(gE);gE.set(0,-r0,0);gQ.multiply(gP.setFromEuler(gE));b.parent.getWorldQuaternion(gP);b.quaternion.premultiply(gP).premultiply(gQ).premultiply(gP.invert())}
 // shortest way over the walking grid, half a metre at a time
 function route(x0,z0,x1,z1){const W=400,H=700,I=(x,z)=>Math.round(x*2)+200+(Math.round(z*2)+400)*W,from=new Int32Array(W*H).fill(-1),X=i=>(i%W-200)/2,Z=i=>(Math.floor(i/W)-400)/2,a=I(x0,z0),b=I(x1,z1),Q=[a];from[a]=a;for(let h=0;h<Q.length;h++){const i=Q[h];if(i===b)break;for(const[dx,dz]of[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]]){const j=i+dx+dz*W;if(j<0||j>=W*H||from[j]>=0||j!==b&&A.dist(X(j),Z(j))<.55||dx&&dz&&(A.dist(X(i+dx),Z(i+dx))<.4||A.dist(X(i+dz*W),Z(i+dz*W))<.4))continue;from[j]=i;Q.push(j)}}if(from[b]<0)return[[x1,z1]];const P=[];for(let i=b;i!==a;i=from[i])P.push([X(i),Z(i)]);P.reverse();
  const free=(p,q)=>{const n=Math.ceil(Math.hypot(q[0]-p[0],q[1]-p[1])/.25);for(let i=1;i<n;i++)if(A.dist(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n)<.5)return false;return true},O=[];let c=[x0,z0],k=0;while(k<P.length){let m=k;for(let j=Math.min(P.length-1,k+16);j>k;j--)if(free(c,P[j])){m=j;break}O.push(c=P[m]);k=m+1}return O}
 function guide(x,z){lead={P:route(mage.pos.x,mage.pos.z,x,z),i:0,wait:false,n:0,far:0}}
 function leading(d){if(!lead||!mage||mage.go)return;const q=lead,L=Math.hypot(me.pos.x-mage.pos.x,me.pos.z-mage.pos.z);if(q.i>=q.P.length){pace(mage,0);face(mage,me);if(A.name==='trail'&&L<3.2&&mode==='walk'&&!busy)top();return}
  if(mode!=='walk'&&mode!=='menu'||q.wait&&L>4.2||L>7.5){q.wait=true;pace(mage,0);if(L<14)face(mage,me);return}q.wait=false;const p=q.P[q.i],x=p[0]-mage.pos.x,z=p[1]-mage.pos.z,l=Math.hypot(x,z),v=me.v>2.3&&L<4.5?3.6:L<2.2?2.0:1.6;if(l<=v*d+.05){q.i++;return}mage.pos.x+=x/l*v*d;mage.pos.z+=z/l*v*d;mage.yaw=Math.atan2(x,z);pace(mage,v);q.far+=v*d;
  if(A.name==='trail'&&q.n<LINES.lead.length&&q.far>[3,34,72][q.n]){const l=LINES.lead[q.n++];E.voice(...l);E.say('Sable: "'+l[1]+'"',3.2)}}
 async function follow_(l){await conv(l,mage);F.mage='follow';box.hidden=true;shot=null;guide(0,-38.6);save();quest();refresh()}
 // behind the inn: she waits with her back to the crates, then the hood comes off
 async function alley(){busy=true;mode='talk';act.hidden=true;partner=mage;const w=tall();await to(15.45,3.42,1.3);face(me,mage);face(mage,me);const wide=()=>[V(w?13.4:14.1,1.75,w?3.7:4.05),V(16.9,1.22,3.35)],near_=()=>[V(w?15.55:15.95,1.56,2.95),V(17.2,1.45,3.42)];shot=wide;camera(0,true);await E.wait(.3);await conv(LINES.alley1,mage);box.hidden=true;shot=near_;camera(0,true);await E.wait(.25);
  E.play(mage,'Unhood',{once:true,fade:.2});await E.wait(.72);E.sfx('swing',.25,.6);await E.tween(.95,q=>mage.hood=1-q);mage.hood=0;await E.wait(1.35);rest(mage,.3);await E.wait(.25);camBy=n=>{const s=n==='Sable'?near_:wide;if(shot!==s){shot=s;camera(0,true)}};await conv(LINES.alley2,mage);await conv(LINES.alley3,mage);camBy=null;box.hidden=true;partner=speaker=null;shot=null;busy=false;mode='walk'}
 async function top(){busy=true;mode='talk';lead=null;F.mage='top';face(mage,me);face(me,mage);frameTwo(mage);partner=mage;await E.wait(.4);await conv(LINES.top,mage);box.hidden=true;partner=speaker=null;E.sfx('special',.6,.6);await dark(1,1.4);cap('To be continued');await E.wait(3.2);cap('');save();shot=null;camera(0,true);await dark(0,1);busy=false;mode='walk';quest();refresh()}
 // home again: Mom drops everything
 async function supper(){busy=true;mode='talk';act.hidden=true;goal.hidden=true;const m=folk[0],w=tall();m.rest=null;partner=m;m.yaw=Math.PI/2;const wide=()=>[V(w?1.2:.2,1.95,w?3.4:2.2),V(1.75,1.08,-1.6)];shot=()=>[V(w?2.3:1.6,1.75,w?3.6:2.6),V(3.5,1.15,.1)];camera(0,true);await conv(LINES.mom.done.slice(0,2),m);box.hidden=true;shot=wide;camera(0,true);await to(1.3,-1.75,1.2);send(m,2.35,-1.45,1.3).then(()=>{face(m,me);face(me,m)});await E.wait(1.0);camBy=()=>{face(me,m);if(!m.go)face(m,me)};await conv(LINES.mom.done.slice(2),m);camBy=null;box.hidden=true;await dark(1,.7);cap('One big bowl of soup later…');E.sfx('heal',.6);heal();await E.wait(1.9);cap('');
  m.go=null;put(me,-1.05,1.62,1.45);put(m,.35,1.78,-1.65);rest(me,0);rest(m,0);shot=()=>[V(-.35,1.7,w?5.6:4.5),V(-.35,1.12,1.5)];camera(0,true);await dark(0,.7);await conv(LINES.mom.done2,m);box.hidden=true;partner=speaker=null;F.told=true;shot=null;busy=false;mode='walk';save();quest();refresh();E.say('HP and MP restored',2);await E.wait(.4);if(folk[0]===m){await send(m,1.5,1.9,1.2);await send(m,2.7,1.2,1.2);await send(m,3.62,.14,1.2);if(folk[0]===m){m.rest='Stir';m.yaw=Math.PI/2;rest(m)}}}
 // ------------------------------------------------------------ coming home after the alpha''')
# she cuts in while the two of them talk
i=s.index("await conv(LINES.home3.slice(1),dax);"); j=s.index("F.back=true;shot=null;",i)
s=s[:i]+r'''await conv(LINES.home3.slice(1),dax);box.hidden=true;await robed(1);put(mage,1.25,-9.35,-Math.PI/2);rest(mage,0);E.sfx('special',.5,.55);const turnTo=()=>{for(const a of[me,dax])face(a,mage)};shot=()=>[V(w?-3.6:-2.7,1.85,w?-10.3:-10.35),V(.7,1.15,-9.2)];turnTo();camera(0,true);partner=mage;camBy=turnTo;await E.wait(.7);await conv(LINES.robe1.slice(0,3),mage);const far=route(1.25,-9.35,12.4,3.4);let run_=true;(async()=>{for(const p of far){if(!run_)break;await send(mage,...p,3.7)}})();await conv(LINES.robe1.slice(3),mage);box.hidden=true;await E.wait(1.5);camBy=null;face(me,dax);face(dax,me);shot=null;frameTwo(dax);if(!shot)shot=us;camera(0,true);run_=false;mage.go=null;drop(mage);mage=null;partner=dax;await conv(LINES.robe2,dax);box.hidden=true;partner=speaker=null;
  '''+s[j:]
r("for(const a of[dax,...folk])if(a){if(a.go)march(a,d);","leading(d);for(const a of[dax,mage,...folk])if(a){if(a.go)march(a,d);else if(a===mage){}"); 
r("...folk,...wolves]){const g=","...folk,...(mage?[mage]:[]),...wolves]){const g=")
r("gaze(a,d)}a.root","gaze(a,d);if(a===mage)hoodPose(a)}a.root")
r("if(dax)dax.look=","if(mage)mage.look=seen(mage,6)&&!mage.go&&mage.v<.12?me:null;if(dax)dax.look=")
r("L[home?1:0]=['Home',-13,3.6,12.8];","L[home?1:0]=['Home',-13,3.6,12.8];if(F.told&&!F.mage)L[1]=['Behind the inn',17.2,2.4,3.4];if(F.mage==='follow'&&mage)L[1]=['Sable',mage.pos.x,mage.y+2.1,mage.pos.z];")
r("}else if(A.name==='trail'&&!F.done){","}else if(A.name==='trail'&&F.done){if(F.mage==='follow'&&mage)L[1]=['Sable',mage.pos.x,mage.y+2.1,mage.pos.z];else if(!F.back)L[1]=['Village',0,2.6,2.6]}else if(A.name==='trail'){")
r("const home=F.asked&&!F.geared||F.done&&!F.told;","const home=F.asked&&!F.geared||F.done&&!F.told;")
r("F[k]=structuredClone(F[k]);","F[k]=structuredClone(F[k]);if(F.told)F.back=true;")
r("debug:{homecoming,","debug:{cut(){camera(0,true)},get people(){return folk},homecoming,supper,alley,robed,route,get mage(){return mage},get lead(){return lead},")
r("n==='Pip'?1.5:","n==='Pip'?1.5:n==='Sable'||n==='???'?1.2:")
open(f,'w').write(s)
c=open('style.css').read()
if '.tabs' not in c: open('style.css','a').write('''#bag .tabs{display:flex;gap:6px;margin:10px 0 8px}#bag .tabs button{display:block;width:auto;flex:1;text-align:center;border-bottom:3px solid #ffffff30}#bag .tabs [aria-pressed=true]{background:#ffffff1c;border-bottom-color:#ffd56a;color:#ffe9a8}#bag .card{display:grid;grid-template-columns:92px 1fr;gap:12px;text-align:left;padding:8px;background:#ffffff12;border-radius:4px;align-items:start}#bag .card:disabled{opacity:.75}#bag .card img{border-radius:3px;background:linear-gradient(#56688c,#2b2e46);object-fit:cover;display:block}#bag .inf{display:grid;gap:3px;min-width:0}#bag .inf>b{font-size:20px;line-height:1.1}#bag .card em{grid-column:auto}#bag .st{display:grid;grid-template-columns:26px 1fr auto;gap:7px;align-items:center;font-size:15px}#bag .st i{font-style:normal;font-variant-numeric:tabular-nums}#bag .bar{display:block;height:8px;background:#0008;border-radius:2px;overflow:hidden}#bag .bar u{display:block;height:100%;background:var(--c);transform-origin:left}#bag .at{margin:14px 2px 10px;display:grid}#bag .at small,#bag .hint{opacity:.75;font-size:15px}#bag .hint{margin:4px 12px}
@media(max-width:640px){#bag .card{grid-template-columns:76px 1fr}#bag .card img{width:76px;height:92px}}
''')

# ================================================================ fourth round: a village that walks about
s=open(f).read()
r("const a=person(await model(q.g),q.g,{name:q.name,size:q.size??1});a.mat.map=await skin(q.skin);a.mat.needsUpdate=true;","const a=person(await model(q.g),q.k??q.g,{name:q.name,size:q.size??1});if(q.skin){a.mat.map=await skin(q.skin);a.mat.needsUpdate=true}")
r("const p=q.path?.[0]??q.at;","const p=q.at??W[q.walk[Math.floor(Math.random()*q.walk.length)]];")
i=s.index(" function stroll(a,d){"); j=s.index("\n",i)
s=s[:i]+r''' // strolling: pick somewhere, walk there round the obstacles, stand a while (and chat, if somebody else is standing there), go on
 function stroll(a,d){const q=a.q;if(!q?.walk||a.hold){if(a.hold)a.P=null;return a.hold&&a.v>=.12&&pace(a,0)}
  if(a.wait>0){a.wait-=d;if(a.v>=.12)pace(a,0);if(!a.chat&&a.wait<a.wait0-.6){a.chat=1;const b=folk.find(b=>b!==a&&(b.wait>0||b.q?.at)&&Math.hypot(b.pos.x-a.pos.x,b.pos.z-a.pos.z)<2.4);if(b){face(a,b);if(!b.q.fixed&&b.wait>0)face(b,a);a.pal=b;if(a.acts.Talk)E.play(a,'Talk',{fade:.25});a.wait=a.wait0=a.wait+3;setTimeout(()=>{},0)}}if(a.pal&&a.wait<.6){a.pal=null;rest(a,.3)}return}
  if(!a.P?.length){const o=q.walk.filter(n=>Math.hypot(W[n][0]-a.pos.x,W[n][1]-a.pos.z)>4),n=o[Math.floor(Math.random()*o.length)]??q.walk[0],s=1.2;a.P=route(a.pos.x,a.pos.z,W[n][0]+rand(-s,s),W[n][1]+rand(-s,s)).slice();a.stuck=0;a.chat=0}
  const p=a.P[0],x=p[0]-a.pos.x,z=p[1]-a.pos.z,l=Math.hypot(x,z)||1;if(l<.35){a.P.shift();if(!a.P.length)a.wait=a.wait0=rand(2,7);return}
  let ux=x/l,uz=z/l,v=q.v;for(const b of[me,dax,...folk]){if(!b||b===a||!b.root.visible)continue;const ex=b.pos.x-a.pos.x,ez=b.pos.z-a.pos.z,r=Math.hypot(ex,ez);if(r<1.3&&ex*ux+ez*uz>.1){const k=(1.3-r)*1.6,sx=-uz,sz=ux,sg=ex*sx+ez*sz>0?-1:1;ux+=sx*sg*k;uz+=sz*sg*k;if(r<.7)v*=.35}}
  const m=Math.hypot(ux,uz),ox=a.pos.x,oz=a.pos.z;slide(a,ox+ux/m*v*d,oz+uz/m*v*d,.22);const got=Math.hypot(a.pos.x-ox,a.pos.z-oz)/Math.max(d,.001);a.stuck=got<v*.4?a.stuck+d:Math.max(0,a.stuck-d);if(a.stuck>.8){a.P=null;a.wait=a.wait0=rand(.8,2);return}a.yaw=Math.atan2(ux,uz);pace(a,Math.max(got,.3))}'''+s[j:]
r("setTimeout(()=>{},0)","") if s.count("setTimeout(()=>{},0)")==1 else None
r("p.i=1;p.hold=0;","p.P=null;p.wait=0;p.hold=0;")
r("a.yaw=a.home}","a.yaw=a.home;a.P=null;a.pal=null;if(a.q?.walk)a.wait=a.wait0=1.5}")
open(f,'w').write(s)

s=open(f).read(); s=s.replace("then(()=>{mode='walk';fade.hidden=true","then(()=>{mode='walk';busy=false;fade.hidden=true"); open(f,'w').write(s)

# ================================================================ fifth round
s=open(f).read()
r("const p=q.at??W[q.walk[Math.floor(Math.random()*q.walk.length)]];","const p=q.at??spot_(q);")
r(" const fl=n=>()=>",""" // nobody starts on top of somebody else
 const spot_=q=>{const o=q.walk.slice().sort(()=>Math.random()-.5);for(let k=0;k<40;k++){const n=W[o[k%o.length]],x=n[0]+rand(-1.5,1.5),z=n[1]+rand(-1.5,1.5);if(A.dist(x,z)>.4&&![me,dax,...folk].some(b=>b&&Math.hypot(b.pos.x-x,b.pos.z-z)<1.6))return[x,z]}return W[o[0]]};
 const fl=n=>()=>""")
r("if(r<1.3&&ex*ux+ez*uz>.1){","if(r<.62){const k=(.62-r)*Math.min(1,d*6)/(r||1);slide(a,a.pos.x-(r?ex:.01)*k,a.pos.z-(r?ez:.02)*k,.22)}if(r<1.3&&ex*ux+ez*uz>.1){")
open(f,'w').write(s)
c=open('style.css').read()
if '#goal{top:62px' not in c: open('style.css','a').write("@media(max-width:640px){#goal{top:62px;max-width:calc(100% - 24px)}body:has(#goal:not([hidden])) #say{top:150px}}\n")

s=open(f).read()
i=s.index(" async function homecoming(){"); j=s.index(" // ---",i); h=s[i:j]
h=h.replace("W=n=>folk.find(a=>a.name===n),pip=W('Pip'),smith=W('Smith'),old=W('Old Brannoch'),mil=W('Miller');folk.forEach(a=>a.hold=1);","who=n=>folk.find(a=>a.name===n),pip=who('Pip'),smith=who('Smith'),old=who('Old Brannoch'),mil=who('Miller');folk.forEach(a=>{a.hold=1;a.off=![pip,smith,old,mil].includes(a);if(a.off)a.root.visible=false});")
h=h.replace("p.go=null;const v=","p.go=null;p.root.visible=true;const v=")
s=s[:i]+h+s[j:]
open(f,'w').write(s)
c=open('style.css').read()
if 'max-width:1100px' not in c: open('style.css','a').write("@media(min-width:641px) and (max-width:1100px){body:has(#goal:not([hidden])) #say:not(.low){top:84px}}\n")

# ================================================================ sixth round: nobody stands in the picture
s=open(f).read()
r("  camera(d);signs();if(dax?.root.visible){","""  camera(d);signs();if(shot&&mode==='talk'){const c=cam.position,X=[me,partner,speaker,lead&&mage].filter(Boolean);for(const a of[...folk,...(dax&&(dax.root.visible||dax.gone)?[dax]:[])]){if(a.off)continue;if(X.includes(a)){if(a.gone){a.gone=false;a.root.visible=true;if(a.sh)a.sh.visible=true}continue}let bad=Math.hypot(a.pos.x-c.x,a.pos.z-c.z)<1.7;for(const q of X){const vx=q.pos.x-c.x,vz=q.pos.z-c.z,L=vx*vx+vz*vz||1,k=((a.pos.x-c.x)*vx+(a.pos.z-c.z)*vz)/L;if(k>0&&k<.93&&Math.abs((a.pos.x-c.x)*vz-(a.pos.z-c.z)*vx)/Math.sqrt(L)<.55)bad=true}if(bad&&!scenic&&!a.gone){a.gone=true;a.root.visible=false;if(a.sh)a.sh.visible=false}}}else for(const a of[...folk,dax])if(a?.gone){a.gone=false;a.root.visible=true;if(a.sh)a.sh.visible=true}
  if(dax?.root.visible){""")
r(" let auto=null;"," let auto=null,scenic=false;")
i=s.index(" async function homecoming(){"); j=s.index(" // ---",i); h=s[i:j]
h=h.replace("busy=true;mode='talk';","busy=true;scenic=true;mode='talk';",1).replace("set(smith,.35,-6.0,Math.PI)","set(smith,1.15,-8.8,-Math.PI/2)").replace("box.hidden=true;await robed(1);","box.hidden=true;scenic=false;await robed(1);")
s=s[:i]+h+s[j:]
r("D(-9.4,-15.4,1.0,'Blue door'","D(-9.4,-15.4,1.6,'Blue door'"); r("x:-2.6,z:-21.0,item:'Tonic',","x:-2.6,z:-21.0,item:'Tonic',r:1.45,")
r("name:'Old Brannoch',at:[3.9,1.9],yaw:-2.2","name:'Old Brannoch',at:[3.5,2.3],yaw:-2.4")
r("[-3.9,1.7]])await send","[-3.4,3.2]])await send"); r("put(dax,-3.9,1.7,2.0)","put(dax,-3.4,3.2,2.0)")
r("[[-4.9,-6.2],[-5.0,0],","[[-5.6,-6.6],[-6.4,0],")
open(f,'w').write(s)

c=open('style.css').read()
if '/*r6*/' not in c: open('style.css','a').write("/*r6*/#say{z-index:3}body:has(#hud:not([hidden])) #say.low{bottom:210px}@media(max-width:640px){body:has(#hud:not([hidden])) #say.low{bottom:310px}}\n")
