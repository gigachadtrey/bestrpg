// What can be bought, carried, found and learned. Weapon k multiplies the damage of every hit; g is the price in gold.
export const GEAR={hero:[{n:'Fork sword',k:1,t:'Two blades, one handle'},{n:'Tempered fork',k:1.15,g:240,t:'15% more damage'},{n:'Silver tines',k:1.3,g:560,t:'30% more damage'},{n:"King's sword",k:1.08,secret:true,t:'8% more damage. Half the time, you jump in front of a friend. Time the block or take the hit'}],
 dax:[{n:'Old hand wraps',k:1,t:'Mostly tape'},{n:'Studded wraps',k:1.15,g:200,t:'15% more damage'},{n:'Iron knuckles',k:1.3,g:480,t:'30% more damage'},{n:'Sunsteel gloves',k:1.5,g:760,sun:true,t:'50% more damage. Heavier than they look'}],
 sable:[{n:'Wooden staff',k:1,t:'A branch with a drop of blue glass in it'},{n:'Shadow Staff',k:1.4,secret:true,t:'40% more damage. Whoever holds it can cast Umbra'}]};
// armor, from the shop in Sunwell. d: how much of a hit gets through. F.arms: what they own, F.arm: what they wear
export const ARMOR={hero:[{n:'Coat',d:1},{n:'Scale vest',d:.88,g:180,t:'Takes 12% off every hit'},{n:'Sunplate',d:.76,g:460,t:'Takes 24% off every hit'}],
 dax:[{n:'Shirt',d:1},{n:'Padded jacket',d:.90,g:150,t:'Takes 10% off every hit'},{n:'Hardwood guard',d:.78,g:420,t:'Takes 22% off every hit'}],
 sable:[{n:'Robe',d:1},{n:'Silk lining',d:.90,g:160,t:'Takes 10% off every hit'},{n:'Moonthread robe',d:.77,g:500,t:'Takes 23% off every hit'}]};
export const ITEMS={Tonic:'Restores 55 HP',Ether:'Restores 24 MP',Sunpetal:'Wakes a knocked-out friend with 50% HP',"Mom's stew":'Restores all HP and MP of one person',"Mom's bread":'Restores 40 HP and 10 MP'},EFFECT={Tonic:[55,0],Ether:[0,24],"Mom's stew":[9999,999],"Mom's bread":[40,10]},FOOD=["Mom's stew","Mom's bread"],PRICE={Tonic:40,Ether:80,Sunpetal:100};
// ---- levels. Everybody has their own XP (F.xps); F.xp only counts what was won in total. level l becomes l+1 at 30*l*(l+1): 60, 180, 360, 600, 900, 1260...
export const need=l=>l<1?0:30*l*(l+1),level=x=>{let l=1;while(l<20&&(x??0)>=need(l))l++;return l};
// Zaria's XP starts with her first fight together: until then she is a little behind him
export const xpOf=(F,k)=>F?.xps?.[k]??(F?.xps?Math.round((F.xps.hero??0)*.8):F?.xp??0);
const BASE={hero:[120,40,15],dax:[130,28,14],sable:[120,60,10]};
export const stats=(k,x)=>{const n=level(x)-1,[h,m,a]=BASE[k];return{hp:Math.round(h*(1+.06*n)),mp:m+2*n,atk:Math.round(a*(1+.05*n)),mag:(k==='sable'?1.2:1)*(1+.06*n)}};
export const maxOf=(F,k)=>{const s=stats(k,xpOf(F,k));return[s.hp,s.mp]};
// ---- skills. t: special or magic, lv: the level that teaches it. to: one enemy, all enemies, a friend, or yourself
export const SKILLS=[
 {n:'X-Slash',who:'hero',t:'special',lv:1,mp:8,to:'foe',tip:'Two crossing cuts, a ring on each'},{n:'Volt',who:'hero',t:'magic',lv:1,mp:9,pow:30,el:'volt',to:'foe',tip:"Lightning. Knocks the target's turn back"},{n:'Mend',who:'hero',t:'magic',lv:4,mp:10,heal:50,to:'ally',tip:'Restores HP'},{n:'Rime',who:'hero',t:'magic',lv:7,mp:6,pow:25,el:'ice',to:'foe',tip:'Ice. Slows the target'},{n:'Tine Breaker',who:'hero',t:'special',lv:5,mp:11,to:'foe',tip:'One heavy cut that weakens the target\'s attacks'},
 {n:'Counter',who:'dax',t:'special',lv:1,mp:4,to:'self',tip:'If an enemy goes for him next, hit the ring to dodge, then two more to hit back'},{n:'Comet Kick',who:'dax',t:'special',lv:2,mp:7,to:'foe',tip:'A spinning leap into one enemy'},{n:'Low Sweep',who:'dax',t:'special',lv:4,mp:9,to:'all',tip:'Trips every enemy and sets their turns back'},{n:'Second Wind',who:'dax',t:'special',lv:7,mp:8,heal:45,to:'self',tip:'Shakes it off and gets some HP back'},
 {n:'Siphon',who:'sable',t:'special',lv:1,mp:0,to:'foe',tip:'A jab with the staff that pulls out MP'},{n:'Tide',who:'sable',t:'magic',lv:1,mp:7,pow:29,el:'water',to:'foe',tip:'A dense ball of water. A soaked target takes more from Volt'},{n:'Soothe',who:'sable',t:'magic',lv:1,mp:9,heal:46,to:'ally',tip:'Restores HP'},{n:'Downpour',who:'sable',t:'magic',lv:6,mp:15,pow:23,el:'water',to:'all',tip:'Water on every enemy at once'}];
// two people, two full turn bars, one skill. mps: what each of the two pays
export const DUALS=[
 {n:'Thunder Fist',pair:['hero','dax'],t:'dual',mps:[8,6],mp:14,pow:36,el:'volt',to:'foe',tip:'Lightning goes into his fist, then he leaps at one enemy with a huge electric punch. Hit the ring or it misses'},
 {n:'Geyser Kick',pair:['dax','sable'],t:'dual',mps:[7,8],mp:15,pow:34,el:'water',to:'foe',tip:'She shoots him up on a jet of water and he comes down feet first. Hit the ring or it misses. The splash hits everyone else'},
 {n:'Healing Light',pair:['hero','sable'],t:'dual',mps:[9,9],mp:18,heal:58,to:'party',tip:'A prayer for two that heals the whole team'},
 {n:'Thunderstorm',pair:['hero','sable'],t:'dual',mps:[9,8],mp:17,pow:48,el:'volt',to:'foe',tip:'Water and lightning at the same time. One enemy takes extra damage, and sparks jump to all the others'}];
export const EMBER={n:'Ember',t:'magic',mp:8,pow:36,el:'fire',to:'foe',tip:'Fire. Ghosts and wolves both hate it'};
// Radiance: from the one light scroll in Sunwell. Undead: ghosts, ghost knights, the giant and the sorcerer
export const LIGHT={n:'Radiance',t:'magic',mp:11,pow:34,el:'light',to:'foe',tip:'Light. Hits the undead almost twice as hard'},SCROLL=600;
// Umbra: only while Zaria holds the staff of the sorcerer in the tower
export const UMBRA={n:'Umbra',who:'sable',t:'magic',mp:16,pow:64,el:'shadow',to:'foe',from:'From the Shadow Staff',tip:'Heavy shadow damage to one enemy, and it hits softer for 3 turns'};
// Lifesteal: from the crystal on the mountain, only while he and Max are alone up there (F.steal = his level when he learned it). It gets 2 MP dearer with every level after that
export const stealOf=F=>({n:'Lifesteal',who:'hero',t:'special',el:'blood',mp:30+2*Math.max(0,level(xpOf(F,'hero'))-F.steal),to:'foe',from:'From the crystal',tip:'Five cuts with tricky timing. Hit all five and you get all the damage back as HP. Costs 2 MP more each time you level up'});
export const skills=(F,k,t)=>[...SKILLS.filter(s=>s.who===k&&(!t||s.t===t)&&s.lv<=level(xpOf(F,k))),...(F?.fire===k&&t!=='special'?[EMBER]:[]),...(F?.light===k&&t!=='special'?[LIGHT]:[]),...(k==='sable'&&t!=='special'&&GEAR.sable[F?.gear?.sable]?.secret?[UMBRA]:[]),...(F?.steal&&k==='hero'&&t!=='magic'?[stealOf(F)]:[])];
// what kind of skill it is: [name, colour, picture on a 24 x 24 grid]
export const KINDS={sword:['Sword','#d8dff0','<path d="M21 3l-1 5-9 9-4-4 9-9zM5 12l7 7-1.6 1.6-7-7zM6.2 16.2l1.6 1.6-3.6 3.6-1.6-1.6z"/>'],
 fist:['Martial arts','#ffb66e','<rect x="4" y="5" width="3.5" height="8" rx="1.7"/><rect x="8.1" y="4" width="3.5" height="8" rx="1.7"/><rect x="12.2" y="4" width="3.5" height="8" rx="1.7"/><rect x="16.3" y="5" width="3.5" height="9" rx="1.7"/><path d="M4 14.2c0-1 .8-1.4 1.7-1.4h7.6c2.6 0 2.6 3.4 0 3.4h-2v.9h8.5v-2.3c0 2.6-.7 4-2.3 5V22H7.500v-2.400C5.200 18.500 4 16.700 4 14.200z"/>'],
 volt:['Lightning','#ffe45c','<path d="M13.500 2 4.500 13.500h6L8.500 22l10.500-12.500h-6.500z"/>'],
 ice:['Ice','#a8ecff','<path fill="none" stroke="currentColor" stroke-width="1.900" stroke-linecap="round" d="M12 2v20M3.300 7l17.400 10M20.700 7 3.300 17M9.500 3.800 12 6.200l2.500-2.400M9.500 20.200 12 17.800l2.500 2.400M3.600 10.200 7 9.300 6.100 5.900M20.400 13.800l-3.400.9.900 3.400M3.600 13.800l3.400.9-.9 3.400M20.400 10.200 17 9.300l.9-3.400"/>'],
 water:['Water','#63a8ff','<path d="M12 2c4 5.500 7 9 7 13a7 7 0 0 1-14 0c0-4 3-7.500 7-13z"/>'],
 fire:['Fire','#ff7a45','<path d="M12.500 2c.5 4.200 6 6.300 6 12.200a6.500 6.500 0 0 1-13 0c0-3.300 2.200-4.700 2.500-7.700 1.900 1 2.900 2.400 3 4.200 1.900-2.200 2.200-5.200 1.500-8.700z"/>'],
 light:['Light','#fff3b0','<path d="M12 1.500l1.600 5.200h-3.200zM12 22.500l1.600-5.200h-3.200zM1.500 12l5.200-1.600v3.200zM22.500 12l-5.200-1.600v3.200zM4.600 4.600l4.200 2.200-2 2zM19.400 19.400l-4.200-2.200 2-2zM19.400 4.600l-2.200 4.200-2-2zM4.600 19.400l2.200-4.200 2 2z"/><circle cx="12" cy="12" r="3.600"/>'],
 blood:['Life drain','#ff5566','<path fill-rule="evenodd" d="M12 21.500C5 16.500 2.500 13 2.500 9A5 5 0 0 1 12 6.700 5 5 0 0 1 21.500 9c0 4-2.500 7.500-9.500 12.500zM10.700 8.500v4.200H8l4 4.600 4-4.600h-2.700V8.500z"/>'],
 shadow:['Shadow','#b48cff','<path d="M14.500 2.200A10 10 0 1 0 21.800 15.500 8.200 8.200 0 0 1 14.500 2.200z"/><path d="M17.500 5l.8 2.200 2.200.8-2.200.8-.8 2.200-.8-2.200-2.200-.8 2.200-.8z"/>'],
 heal:['Healing','#7cf0a0','<path d="M9 4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v5h5a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1h-5v5a1 1 0 0 1-1 1h-4a1 1 0 0 1-1-1v-5H4a1 1 0 0 1-1-1v-4a1 1 0 0 1 1-1h5z"/>'],
 drain:['Drain','#d69bff','<path fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" d="M12 12a2 2 0 0 1 4 0 4 4 0 0 1-8 0 6 6 0 0 1 12 0 8 8 0 0 1-16 0 9.500 9.500 0 0 1 3-7"/>']};
export const kindOf=s=>s.el??(s.heal?'heal':s.n==='Siphon'?'drain':s.who==='dax'?'fist':'sword');
export const learned=(a,b,ids)=>SKILLS.filter(s=>s.lv>a&&s.lv<=b&&ids.includes(s.who));
// who is really walking with him: Max from the day they set off until they are back in the village, all three after the crystal. While Zaria only shows the way she is a guest
export const party=F=>!F.geared?['hero']:F.mage==='away'?['hero','dax','sable']:F.back||F.told||F.mage?['hero']:['hero','dax'];
export const fresh=()=>({bag:{Tonic:1,Ether:0,Sunpetal:0,"Mom's stew":0,"Mom's bread":0},gold:60,xp:0,xps:{hero:0,dax:0},own:{hero:[0],dax:[0],sable:[0]},gear:{hero:0,dax:0,sable:0},arms:{hero:[0],dax:[0],sable:[0]},arm:{hero:0,dax:0,sable:0},hp:{hero:maxOf(null,'hero'),dax:maxOf(null,'dax'),sable:maxOf(null,'sable')},got:{},taught:0});
// games saved before there were levels: the XP the wolves would have given
export function upgrade(F){for(const k in ITEMS)F.bag[k]??=0;F.xp??=[0,60,180,420][F.fights??0]??420;F.arms??={};F.arm??={};F.xps??={hero:F.xp,dax:F.xp,sable:F.xp};for(const k of['hero','dax','sable']){F.own[k]??=[0];F.gear[k]??=0;F.arms[k]??=[0];F.arm[k]??=0;const M=maxOf(F,k);F.hp[k]=F.hp[k]?F.hp[k].map((v,i)=>Math.min(v,M[i])):[...M]}return F}
// the names of the places, as the menu and the save files show them
export const HOME={house:'Home',inn:'The Copper Kettle',town:'Fernwick village',trail:'The mountain road',map:'The world map',beach:'A strange beach',court:'The ruined castle',peak:'The mountain trail',crypt:'Under the mountain',oasis:'Sunwell',hut:'The old house',castle:'Inside the castle',bridge:'The bridge',forest:'The quiet forest'};
