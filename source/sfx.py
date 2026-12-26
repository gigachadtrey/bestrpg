"""Every sound effect, built in layers and written as real .wav files. python3 source/sfx.py outdir"""
import numpy as np,sys,os,subprocess,mido,tempfile
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=44100; ONLY=len(sys.argv)>2; O=sys.argv[1]; os.makedirs(O,exist_ok=True); rg=np.random.default_rng(1); TMP=tempfile.mkdtemp(); SF='/usr/share/sounds/sf2/FluidR3_GM.sf2'
n_=lambda s:int(s*SR); t_=lambda s:np.arange(n_(s))/SR
def fit(x,n): y=np.zeros(n); y[:min(n,len(x))]=x[:n]; return y
def lay(*L):     # (sound, start seconds, gain)
    n=max(n_(a)+len(x) for x,a,_ in L); y=np.zeros(n)
    for x,a,g in L: y[n_(a):n_(a)+len(x)]+=x*g
    return y
def filt(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi: x=sosfilt(butter(o,min(hi,21000),'low',fs=SR,output='sos'),x)
    return x
def env(s,a,d,p=1.): t=t_(s); return np.minimum(1,t/max(a,1e-4))**p*np.exp(-np.maximum(0,t-a)/d)
def noise(s): return rg.normal(size=n_(s))*.35
def sweep(x,f,q):      # band-pass whose centre follows f(t)
    lo=bd=0.; y=np.empty_like(x); g=2*np.sin(np.pi*np.minimum(np.asarray(f),7000)/SR); k=1/q
    for i in range(len(x)): lo+=g[i]*bd; h=x[i]-lo-k*bd; bd+=g[i]*h; y[i]=bd
    return y*k**.5
def gl(f0,f1,s,k=5.): t=t_(s); f=f1+(f0-f1)*np.exp(-t*k/s); return np.sin(2*np.pi*np.cumsum(f)/SR)
def modes(fs,ds,gs,s): t=t_(s); return sum(g*np.sin(2*np.pi*f*t+rg.random()*6)*np.exp(-t/d) for f,d,g in zip(fs,ds,gs))
def drive(x,k): return np.tanh(x*k)/np.tanh(k)
def room(x,s=.35,w=.25,lo=250,hi=7000):
    n=n_(s*2.2); ir=rg.normal(size=n)*np.exp(-np.arange(n)/SR/(s/2.6)); ir[:n_(.006)]=0; ir=filt(ir,lo,hi); ir/=np.sqrt((ir**2).sum()); y=np.concatenate([x,np.zeros(n)]); return y+w*fit(fftconvolve(x,ir),len(y))
def gm(prog,notes,s,drum=False):    # a real recorded instrument
    m=mido.MidiFile(ticks_per_beat=960); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=1000000)); c=9 if drum else 0; tr.append(mido.Message('program_change',program=prog,channel=c)); ev=[]
    for t,p,l,v in notes: ev+=[(t,1,p,v),(t+l,0,p,0)]
    last=0
    for t,on,p,v in sorted(ev): tr.append(mido.Message('note_on' if on else 'note_off',note=p,velocity=v,channel=c,time=int((t-last)*960))); last=t
    m.save(TMP+'/a.mid'); subprocess.run(['fluidsynth','-ni','-R','0','-C','0','-g','0.8','-r',str(SR),'-F',TMP+'/a.wav',SF,TMP+'/a.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    x=wavfile.read(TMP+'/a.wav')[1].astype(float).mean(1)/32768; x=fit(x,n_(s)); return x/(np.abs(x).max()+1e-9)
B={}
def out(k,x,peak=.9,fade=.03):
    x=filt(x,28); lowx=filt(x,None,170)      # keep the punch on small speakers: at most half the energy sits below 170 Hz
    for _ in range(6):
        F=np.abs(np.fft.rfft(x))**2; fr=np.fft.rfftfreq(len(x),1/SR)
        if F[fr<150].sum()/F.sum()<.5: break
        x=x-.22*filt(x,None,170)
    x=drive(x/np.abs(x).max(),1.3); q=np.where(np.abs(x)>np.abs(x).max()*.0025)[0][-1]+1; x=x[:q]; f=min(n_(fade),len(x)//2); x[-f:]*=np.linspace(1,0,f); x=x/np.abs(x).max()*peak; B[k]=x; w=f'{O}/{k}.wav'; wavfile.write(w,SR,(x*32767).astype(np.int16))
    if len(x)>.8*SR and k not in('punch','kick','slash','bite','ring'): subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-b:a','128k',w[:-3]+'mp3'],check=True); os.remove(w)      # long tails as mp3, short cues as wav so they start on time
def whoosh(s,f0,f1,f2,q=1.6,sharp=.5): t=t_(s)/s; a_=np.clip(t/sharp,0,1); b_=np.clip((t-sharp)/(1-sharp),0,1); f=np.where(t<sharp,f0+(f1-f0)*a_**1.5,f1+(f2-f1)*b_**.7); e=np.where(t<sharp,a_**2.4,(1-b_)**1.8); return sweep(noise(s),f,q)*e
def thump(f0,f1,s,d): return gl(f0,f1,s,9)*env(s,.002,d)
def crack(s=.05,lo=1500,d=.008): return filt(noise(s),lo)*env(s,.0005,d)
body=lambda s,hi,d:filt(noise(s),90,hi)*env(s,.001,d)
METAL=(1187,1874,2793,3661,4870,6120,7433)
# --- air and contact
out('swing',lay((whoosh(.30,260,1500,500,1.3),0,1),(whoosh(.24,900,3600,1400,2),.03,.35)),.62)
out('slice',lay((whoosh(.30,500,3400,1200,1.8,.42),0,1),(whoosh(.26,1800,6600,3000,3,.4),.02,.8),(modes((2310,3890,5210),(.10,.07,.05),(.05,.04,.03),.4)*np.minimum(1,t_(.4)/.05),.05,.6)),.70)
punch=lay((thump(190,52,.30,.07),0,1.1),(drive(body(.16,2600,.028),3),0,.75),(crack(.04,2200,.006),0,.8),(body(.10,700,.05),.004,.8))
out('punch',room(drive(punch,1.6),.18,.18),.92)
kick_=lay((thump(170,38,.50,.13),0,1.3),(drive(body(.22,1900,.045),3),0,.9),(crack(.05,1600,.010),0,.9),(gm(0,[(0,41,.4,120)],.5,True),0,.55),(whoosh(.18,700,2200,500,1.2,.2),.0,.25))
out('kick',room(drive(kick_,1.8),.30,.24),.95)
cut=lay((thump(210,60,.26,.06),0,.9),(drive(filt(noise(.20),1400)*env(.20,.001,.038),2.4),0,.75),(sweep(noise(.24),np.linspace(6800,1700,n_(.24)),1.8)*env(.24,.002,.06),.006,.9),(modes(METAL,(.22,.18,.14,.10,.08,.06,.04),(.20,.18,.15,.12,.10,.07,.05),.7),0,.55),(body(.12,900,.05),0,.8))
out('slash',room(drive(cut,1.7),.30,.22),.95)
boomd=gm(116,[(0,38,1.2,127),(0.004,45,1,110)],1.6)
out('slam',room(drive(lay((thump(130,28,1.3,.36),0,1.4),(boomd,0,.9),(drive(body(.7,1300,.15),3),0,.8),(crack(.06,1200,.014),0,1),(filt(noise(1.2),200,3200)*env(1.2,.05,.30)*(rg.random(n_(1.2))>.72),.05,.7)),2.0),.8,.35),.98)
# --- timing and feedback
def chime(ns,step,d,s=1.4): return lay(*[(modes((f,f*2.004,f*2.99,f*4.2,f*5.43),(d,d*.6,d*.42,d*.25,d*.16),(1,.42,.22,.12,.07),s),i*step,1) for i,f in enumerate(ns)])
out('ring',room(lay((chime((1568,2349),.035,.40),0,.8),(crack(.03,5000,.005),0,.25)),.7,.3,600,11000),.55)
out('flawless',room(lay((chime((1175,1568,1976,2349,3136),.055,.55,1.8),0,.8),(gm(9,[(0,98,.5,110),(.22,103,.8,110)],1.6),0,.3)),1.1,.35,500,11000),.62)
out('special',room(lay((sweep(noise(.9),np.geomspace(240,5200,n_(.9)),2.5)*np.linspace(0,1,n_(.9))**2,0,1.),(gl(90,340,.9,-1.2)*np.linspace(0,1,n_(.9))**2*.0,0,0),(chime((587,880,1175,1760),.02,.8,2),.86,.55),(boomd,.86,.8),(gm(0,[(0,49,1.5,105)],2,True),.86,.45)),1.0,.3),.85)
out('parry',room(lay((modes((1420,2230,3170,4110,5630,7240),(.55,.42,.32,.2,.13,.08),(1,.8,.6,.45,.3,.2),1.4),0,.9),(modes((1433,2251,3202),(.5,.4,.3),(.5,.4,.3),1.4),.006,.7),(crack(.05,2600,.010),0,1.6),(thump(320,110,.14,.035),0,.7)),.6,.28,700,12000),.80)
out('guard',room(lay((modes((640,1010,1630,2440),(.12,.09,.07,.05),(1,.8,.5,.3),.4),0,.7),(body(.12,1500,.03),0,1),(whoosh(.16,400,1300,500,1.4),0,.5)),.25,.2),.6)
# --- wolves
def voice(f0,s,vib=0,rough=0,form=((520,5,1),(980,7,.7),(2300,8,.25)),br=.05):
    t=t_(s); f=f0(t/s)*(1+vib*np.sin(2*np.pi*5.4*t+np.sin(3*t)))*(1+rough*filt(rg.normal(size=len(t)),None,90)*3.); ph=np.cumsum(f)/SR; x=sum(np.sin(2*np.pi*k*ph)/k**.85 for k in range(1,26) if k*np.max(f)<15000)+noise(s)*br*12
    y=0
    for F,q,g in form: w=F/SR*2*np.pi; y=y+sweep(x,np.full(len(t),float(F)),q)*g
    return y/np.abs(y).max()
g1=voice(lambda q:np.interp(q,[0,.18,.55,.85,1],[250,470,505,430,300]),2.1,.012,.004); e=np.interp(t_(2.1)/2.1,[0,.10,.30,.70,1],[0,.7,1,.8,0]); g2=voice(lambda q:np.interp(q,[0,.25,.6,1],[210,372,398,250]),1.8,.014,.004)*np.interp(t_(1.8)/1.8,[0,.2,.6,1],[0,.8,.7,0])
out('howl',room(lay((g1*e,0,1),(g2,.22,.40)),1.8,.5,250,4500),.72,.2)
gr=voice(lambda q:np.interp(q,[0,.3,1],[62,78,54]),.8,.0,.10,((330,3,1),(760,4,.8),(1650,5,.4)),.25)*np.interp(t_(.8)/.8,[0,.15,.6,1],[0,1,.8,0])*(.65+.35*np.sign(np.sin(2*np.pi*31*t_(.8)))*1.)
out('growl',room(drive(filt(gr,60,5200),2.2),.3,.18),.62,.08)
# --- the stone door on the mountain: the whole ground growls, and rock is dragged over rock
def grind():
    s=3.6; t=t_(s); e=np.interp(t/s,[0,.06,.16,.45,.72,.93,1],[0,.35,1,.8,1,.55,0]); y=np.zeros(n_(s))
    g=np.cumsum(rg.exponential(.017,400)); g=g[g<s-.2]      # the grains that catch and let go, a few dozen every second
    for a in g: k=rg.uniform(.35,1); d=rg.uniform(.010,.045); f=rg.uniform(260,900); y[n_(a):n_(a)+n_(.16)]+=k*(modes((f,f*1.63,f*2.37,f*3.6),(d,d*.8,d*.5,d*.3),(1,.8,.55,.3),.16)+1.6*filt(noise(.16),300,3800)*np.exp(-t_(.16)/d))[:len(y[n_(a):n_(a)+n_(.16)])]
    drag=filt(rg.normal(size=len(t)),170,1500)*(1+.9*np.clip(filt(rg.normal(size=len(t)),None,14)*30,-1,1.6)); hiss=filt(rg.normal(size=len(t)),1500,5200)*(1+.8*np.clip(filt(rg.normal(size=len(t)),None,22)*26,-1,1.5))
    return drive((y/np.abs(y).max()*1.0+drag/np.abs(drag).max()*1.1+hiss/np.abs(hiss).max()*.28)*e,1.7)
def quake_():
    s=4.6; t=t_(s); e=np.interp(t/s,[0,.12,.3,.7,1],[0,.7,1,.85,0]); b=filt(rg.normal(size=len(t)),30,130)*(1+.6*np.clip(filt(rg.normal(size=len(t)),None,7)*40,-1,1.2)); m=filt(rg.normal(size=len(t)),110,420)*(1+.8*np.clip(filt(rg.normal(size=len(t)),None,11)*32,-1,1.4))
    return drive((b/np.abs(b).max()+.55*m/np.abs(m).max()+.35*np.sin(2*np.pi*np.cumsum(46+5*np.sin(2*np.pi*.7*t))/SR))*e,1.9)
def stone(): out('scrape',room(grind(),.9,.32,150,4000),.9,.25); out('rumble',room(quake_(),1.2,.3,90,1600),.9,.4)
if ONLY: stone(); sys.exit()
snap=lambda:lay((crack(.03,2600,.004),0,1),(modes((1900,2900,4100),(.012,.01,.008),(.6,.5,.4),.08),0,1))
sn=voice(lambda q:np.interp(q,[0,.25,1],[150,210,96]),.34,0,.12,((520,3,1),(1200,4,.9),(2500,5,.5)),.3)*np.interp(t_(.34)/.34,[0,.1,.5,1],[0,1,.7,0])
out('bite',room(drive(lay((sn,0,.8),(snap(),.05,1.1),(snap(),.075,.7),(thump(170,48,.3,.08),.055,1.1),(drive(body(.16,2200,.035),3),.055,.8)),1.8),.25,.2),.95)
yp=voice(lambda q:np.interp(q,[0,.12,.4,1],[420,760,520,250]),.55,.0,.02,((700,4,1),(1500,6,.7),(2900,7,.3)),.1)*np.interp(t_(.55)/.55,[0,.06,.5,1],[0,1,.6,0])
out('yelp',room(yp,.35,.2),.55); out('die',room(lay((yp,0,.8),(voice(lambda q:np.interp(q,[0,1],[190,62]),1.2,0,.08,((420,3,1),(900,4,.7)),.25)*np.interp(t_(1.2)/1.2,[0,.1,1],[0,1,0]),.35,.8),(thump(110,36,.5,.12),1.15,.9),(body(.3,900,.08),1.15,.7)),.7,.3),.80,.15)
# --- magic
def flame(s,a,d,hi=2600): x=filt(noise(s),70,hi)*(1+.8*filt(rg.normal(size=n_(s)),None,18)*12); cr=(rg.random(n_(s))>.9988)*rg.normal(size=n_(s))*2.4; return (x+filt(cr,900,7000)*1.4)*env(s,a,d,1.4)
out('fire',room(lay((flame(1.1,.12,.34),0,1.2),(sweep(noise(.7),np.geomspace(260,2100,n_(.7)),1.2)*np.interp(t_(.7)/.7,[0,.6,1],[0,1,0]),0,.9),(thump(95,40,.6,.18),.05,.6)),.5,.2),.80,.15)
out('boom',room(drive(lay((thump(140,30,1.1,.26),0,1.5),(flame(1.3,.006,.30,3800),0,1.6),(drive(body(.4,2400,.07),3),0,.9),(boomd,0,.6)),2.0),.9,.3),.97,.2)
def zap(s,dens,d): im=(rg.random(n_(s))>1-dens)*rg.normal(size=n_(s))*3; return (filt(im,1400,12000)+.6*np.sign(np.sin(2*np.pi*np.cumsum(90+60*rg.random(n_(s)))/SR))*filt(noise(s),2500))*env(s,.002,d)
out('spark',room(lay((zap(.5,.02,.16),0,1),(modes((3100,4700,6900),(.05,.04,.03),(.4,.3,.2),.3),.02,.4)),.3,.18),.6)
out('thunder',room(drive(lay((zap(.25,.10,.05),0,1.8),(crack(.12,900,.03),.004,2),(thump(120,26,1.6,.40),.02,1.4),(filt(noise(2.4),30,340)*env(2.4,.03,.65)*(1+filt(rg.normal(size=n_(2.4)),None,9)*18),.03,3.0),(drive(body(.6,3000,.12),3),.02,1)),2.1),1.7,.4,80,3500),.98,.4)
def glass(s,n,lo,hi,d): return lay(*[(modes((f,f*1.51,f*2.27),(d,d*.6,d*.3),(1,.5,.3),.5),rg.random()**1.6*s,rg.uniform(.2,1)) for f in rg.uniform(lo,hi,n)])
out('ice',room(lay((glass(.8,26,1700,5200,.10),0,.6),(sweep(noise(.9),np.geomspace(1200,5200,n_(.9)),4)*np.interp(t_(.9)/.9,[0,.5,1],[0,1,0]),0,.6)),.9,.35,600,11000),.55)
out('shatter',room(lay((glass(.35,46,1500,7200,.06),0,.8),(crack(.10,2200,.02),0,2.),(thump(180,50,.3,.07),0,1.),(drive(body(.2,3200,.05),2),0,.7)),.5,.28,500,12000),.88)
out('pray',room(lay((gm(52,[(0,62,1.6,80),(0,69,1.6,80),(.1,74,1.5,80)],2.2),0,.8),(chime((1175,1480,1760),.14,.7,1.6),.1,.18)),1.4,.4),.50,.4)
out('heal',room(lay((gm(46,[(i*.055,p,1.2,96) for i,p in enumerate((62,66,69,74,78,81,86,90))],2.0),0,.8),(chime((1480,1760,2349,2960),.09,.6,1.6),.25,.3),(gm(89,[(0,74,1.4,80),(0,78,1.4,80)],2),0,.35)),1.2,.35),.70,.4)
out('item',room(lay((gm(11,[(0,79,.2,100),(.07,83,.2,100),(.14,86,.5,110)],1.0),0,.8),(filt(noise(.14),2500)*env(.14,.01,.04),0,.3)),.6,.28),.55)
# --- people and menus
out('hurt',room(drive(lay((thump(150,50,.24,.06),0,1),(body(.16,1200,.05),0,1)),1.5),.2,.15),.7); out('down',room(lay((thump(115,34,.5,.12),0,1),(body(.3,800,.08),0,1),(thump(95,34,.4,.10),.20,.6),(body(.25,1600,.05),.20,.5)),.4,.25),.8)
tick=lambda f,d,g=.3:lay((modes((f,f*2.01,f*3.2),(d,d*.5,d*.25),(1,.3,.12),.25),0,1),(crack(.012,3500,.002),0,g))
out('move',tick(1240,.018),.22); out('pick',lay((tick(988,.03),0,.8),(tick(1480,.06),.045,1)),.38); out('back',lay((tick(880,.03),0,1),(tick(620,.05),.045,.8)),.34); out('ready',room(lay((tick(1175,.05),0,.8),(tick(1760,.12),.08,1)),.4,.2),.42); out('talk',tick(520,.016,.15),.20)
# --- the house and the road
wood=lambda f,g=1.:lay((modes((f,f*1.72,f*2.61,f*4.1),(.050,.035,.022,.012),(1,.7,.45,.25),.3),0,g),(body(.05,2400,.010),0,.9*g),(thump(f*.9,f*.5,.12,.03),0,.8*g))
out('knock',room(lay((wood(215),0,1),(wood(222),.17,.92),(wood(210),.34,1.05)),.45,.30,150,4000),.9); 0 and out('bang',room(lay((wood(150),0,1.2),(wood(158),.14,1.1),(wood(148),.28,1.25),(modes((92,143,231),(.12,.09,.07),(1,.7,.5),.5),.28,.6)),.6,.35,100,3500),.95)
if 0: out('rattle',room(lay(*[(wood(260+rg.uniform(-40,60),rg.uniform(.4,1)),i*.052,1) for i in range(7)],*[(modes((2100,3300),(.02,.015),(1,.6),.08),i*.052+.02,.22) for i in range(7)]),.3,.2),.5)
# the castle: a step in empty armor, a breath with nobody behind it, a suit of armor coming apart, and water
_pl=lambda f,s=.5:modes((f,f*1.48,f*2.09,f*2.93,f*4.1),(.16,.11,.08,.05,.03),(1,.7,.55,.4,.25),s)
for i in range(3): out(f'boot{i}',room(lay((thump(105-6*i,48,.13,.035),0,1.0),(body(.08,1500+260*i,.014),0,.75),(_pl(640+90*i,.45),.004,.30),(_pl(1180-130*i,.4),.038+.007*i,.16),(modes((3100+300*i,4300,5600),(.03,.022,.015),(1,.6,.4),.2),.045+.01*i,.10)),.22,.16,120,6500),.42)
out('clank',room(lay((_pl(520),0,.7),(_pl(710),.055,.55),(body(.10,1800,.022),0,1),(body(.08,2600,.016),.055,.7),(thump(120,60,.12,.03),0,.7)),.5,.35),.62)
_t=t_(1.9); _e=np.minimum(1,_t/.45)**1.5*np.exp(-np.maximum(0,_t-.6)/.42); _v=sum(np.sin(2*np.pi*np.cumsum(f*(1+.022*np.sin(2*np.pi*5.1*_t+i))*np.interp(_t,[0,.5,1.9],[.82,1.06,.70]))/SR+i)/(1+i*.6) for i,f in enumerate((196,207.6,293.7,415.3,622)))
out('ghost',room((_v*.32+sweep(noise(1.9),np.interp(_t,[0,.5,1.9],[500,1700,380]),5)*1.5)*_e,1.1,.55,160,6500),.72)
out('collapse',room(lay(*[(_pl(rg.uniform(380,980),.6),.02+.09*i+rg.random()*.05,.75*.88**i) for i in range(11)],*[(body(.10,rg.uniform(900,2600),.02),.02+.10*i,.8*.86**i) for i in range(9)],(thump(110,40,.5,.12),0,1.0)),.8,.35),.80)
_t=t_(1.1); out('water',room(lay((sweep(noise(1.1),np.interp(_t,[0,.18,1.1],[380,2300,420]),1.1)*np.minimum(1,_t/.10)*np.exp(-np.maximum(0,_t-.16)/.24),0,1.5),(thump(150,46,.4,.10),.06,.9),*[(gl(rg.uniform(500,900),rg.uniform(1100,1900),.07,3)*env(.07,.004,.02),.20+.07*i,.22) for i in range(9)]),.5,.28),.78)
cre=voice(lambda q:np.interp(q,[0,.4,1],[180,240,205]),.7,0,.05,((900,9,1),(1700,12,.7),(2900,12,.4)),.05)*np.interp(t_(.7)/.7,[0,.2,.8,1],[0,.7,.5,0]); out('door',room(lay((modes((1700,2600),(.02,.02),(1,.6),.1),0,.4),(cre,.06,.30),(wood(140),.80,.9)),.5,.3),.6)
for i in range(3): out(f'step{i}',lay((body(.09,900+200*i,.018),0,1),(thump(130,70,.08,.02),0,.6),(filt(noise(.08),2500,7000)*env(.08,.01,.02),.01,.14)),.30); out(f'snow{i}',filt(noise(.17),500,5200)*env(.17,.03,.035)*(1+.9*np.sign(filt(rg.normal(size=n_(.17)),None,130))),.30)
print('files',len(B),'KB',sum(os.path.getsize(f'{O}/{f}') for f in os.listdir(O))//1024)
for k,x in B.items(): F=np.abs(np.fft.rfft(x))**2; fr=np.fft.rfftfreq(len(x),1/SR); print(k,'%.2fs'%(len(x)/SR),'centre %d'%((F*fr).sum()/F.sum()),'low%%%d'%(100*F[fr<150].sum()/F.sum()),end=' | ')
# the crystal: everything stops with one hard glassy stroke, then the picture melts
out('freeze',room(lay((glass(.10,30,1900,6800,.09),0,.7),(chime([98,103,110],.004,1.1,2.2),0,.8),(thump(95,38,.7,.20),0,1.1)),.9,.40,200,11000),.86)
_t=t_(5.2); _w=sum(np.sin(2*np.pi*np.cumsum(f*(1+.035*np.sin(2*np.pi*(.55+.18*i)*_t+i)*np.minimum(1,_t/2.2))*(1-.32*(_t/5.2)**2))/SR+i)/(1+i*.35) for i,f in enumerate((110,164.8,220,277.2,329.6,440))); _n=filt(noise(5.2),180,1400)*(.5+.5*np.sin(2*np.pi*.9*_t))
out('melt',room((_w*.35+_n*.8)*np.minimum(1,_t/1.0)*np.clip((5.2-_t)/1.3,0,1)**1.2,1.0,.35,120,6000),.62)

# out in the fields: wings, a leg drawn over a wing, and a great deal of jelly
_t=t_(1.1); _f=np.interp(_t,[0,.25,.6,1.1],[118,152,140,104])*(1+.05*np.sin(2*np.pi*7*_t)); _p=np.cumsum(_f)/SR; _z=sum(np.sin(2*np.pi*_p*k)/k**.8 for k in range(1,14)); out('buzz',room(drive(filt(_z*(1+.35*np.sin(2*np.pi*31*_t)),140,4200),1.6)*np.interp(_t,[0,.12,.75,1.1],[0,1,.8,0]),.25,.15),.50)
_t=t_(1.0); _g=((_t*21)%1); _c=np.exp(-_g*5)*(np.floor(_t*21)%7<5); out('chirp',room(filt((np.sin(2*np.pi*3650*_t+2.5*np.sin(2*np.pi*182*_t))+.6*np.sin(2*np.pi*5200*_t)+.5*noise(1.0))*_c*np.interp(_t,[0,.05,.8,1.],[0,1,.8,0]),2200,9000),.3,.22),.34)
_t=t_(.8); out('squish',room(lay((sweep(noise(.8),np.interp(_t,[0,.10,.28,.8],[260,1500,420,240]),1.6)*np.interp(_t,[0,.03,.2,.8],[0,1,.45,0]),0,1.6),(thump(120,42,.4,.10),.02,1.0),*[(gl(rg.uniform(260,460),rg.uniform(700,1100),.09,3)*env(.09,.005,.03),.10+.09*i,.35) for i in range(5)]),.3,.2),.78)
# a coin on a stone floor
_c=lambda g,d=.16:lay((modes((3150,5230,7480,9900),(d,d*.8,d*.5,d*.3),(1,.8,.5,.3),.9),0,g),(crack(.01,4200,.002),0,g*.5))
out('coin',room(lay((_c(1.,.30),0,1),(_c(.8,.24),.34,.8),(_c(.6,.2),.58,.62),(_c(.5,.16),.74,.5),*[(_c(.3,.07),.84+.75*(1-.86**i),.42*.95**i) for i in range(16)]),1.0,.38,700,14000),.70)
# a cobra: a rush of air that opens fast, wavers and dies away
_t=t_(1.15); _n=noise(1.15); out('hiss',room((sweep(_n,np.interp(_t,[0,.12,.5,1.15],[3200,6200,5400,3800]),1.5)+.5*filt(_n,4500,11000))*np.interp(_t,[0,.05,.22,.75,1.15],[0,1,.75,.5,0])*(1+.22*np.sin(2*np.pi*23*_t)),.25,.14,900,12000),.50)
# a horse: a whinny that starts high, falls and shakes, and a snort at the end; and one hoof on dry ground
_t=t_(1.35); _f=np.interp(_t,[0,.10,.30,.80,1.35],[620,1180,1040,620,330])*(1+np.interp(_t,[0,.15,.4,1.2],[0,.02,.10,.13])*np.sin(2*np.pi*np.cumsum(np.interp(_t,[0,1.35],[13,8.5]))/SR)); _p=2*np.pi*np.cumsum(_f)/SR
_v=sum(np.sin(_p*k_)*g_ for k_,g_ in((1,1.),(2,.75),(3,.55),(4,.30),(5,.2),(6,.12)))+.5*noise(1.35); _v=drive(_v*.6,1.7); out('neigh',room(lay((filt(sweep(_v,np.interp(_t,[0,.3,1.35],[1500,2300,1200]),1.2)+.45*_v,300,7500)*np.interp(_t,[0,.05,.35,1.0,1.35],[0,1,.9,.45,0]),0,1),(filt(noise(.35),250,3200)*env(.35,.03,.10)*(1+.8*np.sign(np.sin(2*np.pi*31*t_(.35)))),1.22,.9)),.5,.22),.55)
out('hoof',lay((thump(150,58,.22,.05),0,1.),(filt(crack(.03,2600,.006),400,5000),0,.5),(filt(noise(.12),300,2200)*env(.12,.004,.03),.01,.5)),.62)
stone()
