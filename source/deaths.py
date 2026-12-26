"""What every enemy sounds like when it is beaten: one sound per kind. python3 source/deaths.py outdir"""
import os,re
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sfx.py')).read(); a=src.index('# --- air and contact'); v=src.index('def voice('); exec(src[:a]+src[v:src.index('g1=voice(')])
ONLY=False; rg=np.random.default_rng(22); I=np.interp
def shape(s,*k): return I(t_(s)/s,[q[0] for q in k],[q[1] for q in k])
_pl=lambda f,s=.5:modes((f,f*1.48,f*2.09,f*2.93,f*4.1),(.16,.11,.08,.05,.03),(1,.7,.55,.4,.25),s)
fall=lambda f=110,g=1.:lay((thump(f,36,.5,.12),0,g),(body(.3,900,.08),0,.8*g))
# wolf: a yelp that breaks and runs out into a long whimper, then the body on the ground
yp=voice(lambda q:I(q,[0,.10,.4,1],[440,800,540,240]),.55,.0,.02,((700,4,1),(1500,6,.7),(2900,7,.3)),.1)*shape(.55,(0,0),(.06,1),(.5,.6),(1,0))
wh=voice(lambda q:I(q,[0,.3,1],[470,430,190]),1.3,.03,.03,((620,4,1),(1400,6,.6)),.16)*shape(1.3,(0,0),(.12,.8),(.5,.5),(1,0))
out('d_wolf',room(lay((yp,0,.9),(wh,.42,.6),(fall(),1.35,.9)),.7,.3),.80,.15)
# hornet: the wings race, stutter and die, and something light and dry drops
s=1.5; t=t_(s); f=I(t,[0,.15,.5,1.1,1.5],[150,255,170,70,28])*(1+.08*np.sin(2*np.pi*19*t)); p=np.cumsum(f)/SR; z=sum(np.sin(2*np.pi*p*k)/k**.8 for k in range(1,14)); st=np.where(t<.5,1,(np.sin(2*np.pi*(9+3*t)*t)>-.2)*1.); st=filt(st,None,120)
out('d_hornet',room(lay((drive(filt(z*st,150,4600),1.7)*I(t,[0,.04,.6,1.25,1.5],[.3,1,.8,.35,0]),0,1),(crack(.05,900,.012),1.32,1.1),(crack(.04,1500,.008),1.44,.6),(thump(150,60,.2,.05),1.32,.7)),.35,.2),.66)
# grasshopper: one last chirp that slides down and runs dry, and the legs folding
s=1.2; t=t_(s); r=np.cumsum(I(t,[0,1.2],[30,7]))/SR; c=np.exp(-(r%1)*5); fc=I(t,[0,1.2],[4300,1500]); ph=2*np.pi*np.cumsum(fc)/SR
out('d_hopper',room(lay((filt((np.sin(ph+2.5*np.sin(2*np.pi*170*t))+.5*np.sin(1.5*ph)+.4*noise(s))*c,900,9000)*I(t,[0,.03,.7,1.2],[0,1,.6,0]),0,1),*[(crack(.04,1400,.008),.95+.07*i,1.2-.25*i) for i in range(4)],(thump(160,60,.2,.05),1.0,.8)),.35,.22),.56)
# slime: it swells, bursts, and the pieces rain down
s=.45; t=t_(s); sw=gl(150,420,s,-2)*I(t,[0,.4,.45],[.1,.9,0]); s2=.7; bl=sweep(noise(s2),I(t_(s2),[0,.05,.25,.7],[400,2600,700,260]),1.4)*shape(s2,(0,0),(.03,1),(.3,.4),(1,0))
out('d_slime',room(lay((sw,0,.45),(bl,.40,1.7),(thump(170,44,.4,.09),.40,1.2),*[(gl(rg.uniform(260,520),rg.uniform(120,240),.10,4)*env(.10,.003,.03),.62+.085*i+rg.random()*.04,.55*.88**i) for i in range(9)],*[(body(.08,1700,.014),.63+.09*i,.5*.88**i) for i in range(8)]),.4,.25),.80)
# ghost: a wail that rises, thins out and is gone
s=2.0; t=t_(s); w=sum(np.sin(2*np.pi*np.cumsum(f*(1+.03*np.sin(2*np.pi*5.6*t+i))*I(t,[0,.3,2.],[.8,1.1,1.9]))/SR+i)/(1+i*.6) for i,f in enumerate((233,247,349,494,740)))
out('d_ghost',room((w*.34+sweep(noise(s),I(t,[0,.4,2.],[500,1500,5200]),5)*1.6)*I(t,[0,.12,.5,2.],[0,1,.7,0])**1.3,1.3,.6,200,8000),.70)
# scorpion: a rattling hiss, the shell cracks, and the claws drop one after the other
s=1.0; hs=sweep(noise(s),I(t_(s),[0,.2,1],[2600,5200,1500]),1.6)*shape(s,(0,0),(.1,1),(.6,.6),(1,0))*(1+.5*np.sign(np.sin(2*np.pi*27*t_(s)))); sh=lambda f:lay((modes((f,f*1.7,f*2.6),(.03,.022,.012),(1,.7,.4),.2),0,1),(crack(.05,900,.010),0,1.2))
out('d_scorpion',room(lay((hs,0,.8),(sh(420),.55,1.2),(sh(560),.64,.8),(fall(120),.95,1.),(sh(380),1.12,.8),(sh(460),1.27,.55)),.45,.25),.82)
# cobra: the hiss goes out like air out of a tyre, and the coils slump
s=1.5; hs=sweep(noise(s),I(t_(s),[0,.1,1.5],[4200,6800,900]),1.5)*shape(s,(0,0),(.05,1),(.5,.55),(1,0))*(1+.35*np.sin(2*np.pi*I(t_(s),[0,1.5],[26,8])*t_(s)))
out('d_cobra',room(lay((hs,0,1.2),(body(.35,700,.09),1.05,.9),(thump(120,46,.35,.08),1.05,.9),(body(.3,600,.07),1.28,.6)),.4,.22),.64)
# the big ones under the sand: a roar that sinks, and the ground taking them back
def roar(a,b,s,form,r=.10,br=.25): return drive(voice(lambda q:I(q,[0,.15,1],[a,a*1.25,b]),s,.015,r,form,br)*shape(s,(0,0),(.08,1),(.55,.7),(1,0)),2.2)
sand=lambda s:filt(noise(s),300,5200)*shape(s,(0,0),(.2,1),(1,0))*(1+.6*np.clip(filt(rg.normal(size=n_(s)),None,18)*26,-1,1.5))
out('d_worm',room(lay((roar(120,44,1.8,((300,3,1),(700,4,.8),(1500,5,.35))),0,1),(fall(95,1.4),1.45,1.1),(sand(1.3),1.45,1.0)),1.0,.35),.88,.2)
out('d_antlion',room(lay((roar(165,52,1.7,((480,3,1),(1150,4,.9),(2500,5,.5)),.13),0,1),*[(sh(300+60*i),.25+.13*i,.7) for i in range(4)],(fall(95,1.4),1.40,1.1),(sand(1.6),1.35,1.0)),1.0,.35),.88,.2)
# goblin: a squawk, a grumble, flat on its back, and the club rolls away
gb=voice(lambda q:I(q,[0,.12,.45,1],[210,390,300,120]),.75,.02,.05,((780,4,1),(1350,5,.8),(2600,6,.4)),.12)*shape(.75,(0,0),(.05,1),(.6,.6),(1,0)); wd=lambda f:modes((f,f*1.72,f*2.61),(.05,.035,.022),(1,.7,.45),.3)
out('d_goblin',room(lay((gb,0,1),(fall(125),.72,1),(wd(320),.86,.6),(wd(345),1.02,.42),(wd(330),1.14,.28),(wd(350),1.22,.18)),.6,.3),.80)
# golem: the crystal splits, then a landslide of blocks and glass
gls=lambda f,g=1.:modes((f,f*1.51,f*2.27,f*3.4),(.30,.22,.14,.08),(1,.7,.5,.3),.9)*g; blk=lambda:lay((thump(rg.uniform(90,150),40,.35,.07),0,1.1),(body(.2,rg.uniform(900,2200),.04),0,1.2),(modes((rg.uniform(280,500),rg.uniform(600,1000)),(.04,.03),(1,.6),.2),0,.4))
out('d_golem',room(lay((crack(.08,1500,.02),0,1.4),(gls(1320),0,.8),(gls(1870),.09,.6),(gls(990),.2,.7),(roar(70,34,1.6,((220,3,1),(520,4,.7))),.15,.8),*[(blk(),.75+.13*i+rg.random()*.05,1.2*.92**i) for i in range(12)],*[(gls(rg.uniform(1400,3600)),.9+.12*i+rg.random()*.06,.3*.9**i) for i in range(12)]),1.3,.4),.92,.2)
# knights: a hollow groan leaving the armour. The burnt one goes out like a coal in water
hol=lambda s,k=1.:sum(np.sin(2*np.pi*np.cumsum(f*k*(1+.02*np.sin(2*np.pi*4.6*t_(s)+i))*I(t_(s)/s,[0,.2,1],[1,1.08,.5]))/SR+i)/(1+i*.5) for i,f in enumerate((147,155.6,220,311,466)))*shape(s,(0,0),(.12,1),(.5,.6),(1,0))
parts=lambda a,n,g=1.:[(lay((_pl(rg.uniform(360,980),.6),0,.75),(body(.10,rg.uniform(900,2600),.02),0,.8)),a+.09*i+rg.random()*.05,g*.88**i) for i in range(n)]
out('d_knight',room(lay((hol(1.5),0,.5),(sweep(noise(1.5),I(t_(1.5),[0,.3,1.5],[600,1500,300]),5)*shape(1.5,(0,0),(.15,1),(1,0)),0,1.0),*parts(.22,10),(thump(110,40,.5,.12),.24,1)),.9,.38),.80)
s=1.8; ex=filt(noise(s),1200,9000)*shape(s,(0,0),(.03,1),(.35,.5),(1,0))*(1+.5*np.clip(filt(rg.normal(size=n_(s)),None,30)*20,-1,1.6))
out('d_fireknight',room(lay((hol(1.4,.84),0,.5),(ex,.18,.7),(sweep(noise(.9),I(t_(.9),[0,.2,.9],[300,1300,240]),1.2)*shape(.9,(0,0),(.15,1),(1,0)),.0,1.2),*parts(.3,10),(thump(105,38,.5,.12),.30,1.1)),.9,.36),.82)
# the sorcerer: a cry that is pulled backwards into nothing, and one low bell
s=2.0; t=t_(s); cr=voice(lambda q:I(q,[0,.3,.8,1],[180,330,520,760]),s,.05,.03,((600,4,1),(1200,5,.8),(2700,6,.5)),.3)*shape(s,(0,0),(.1,.6),(.85,1),(.93,0),(1,0)); suck=sweep(noise(s),np.geomspace(300,6000,n_(s)),2)*shape(s,(0,0),(.9,1),(.94,0),(1,0))
out('d_wizard',room(lay((cr,0,.8),(suck,0,1.1),(modes((98,196.5,293,412,560),(1.1,.8,.6,.4,.3),(1,.7,.5,.4,.25),2.2),1.85,1.3),(thump(110,34,.7,.2),1.85,1.1)),1.5,.45),.88,.3)
# the giant: a deep roar through an empty helmet, and a wagon load of plate coming down
hp=roar(92,38,2.4,((240,3,1),(560,4,.9),(1250,5,.4)),.08,.3); m=np.concatenate([hp,np.zeros(n_(.03))]); m[n_(.011):n_(.011)+len(hp)]+=.6*hp
out('d_giant',room(lay((m,0,1),(hol(2.2,.5),0,.5),*[(lay((_pl(rg.uniform(170,460),.8),0,1),(body(.16,1500,.04),0,1),(thump(120,38,.3,.07),0,.8)),.95+.14*i+rg.random()*.06,1.05*.92**i) for i in range(13)]),1.6,.45),.95,.3)
print({k:round(len(x)/SR,2) for k,x in B.items()})
