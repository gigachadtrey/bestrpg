"""The bridge to the castle, a place of its own: a deep gorge with a river at the bottom and a waterfall upstream, old woods, a ruined gate, and the big castle on its hill in front of the mountains.
The bridge runs along +X, from the beach road to the castle. The deck and the shape of the castle come from arena.py, trees from forest.py and peak.py."""
from worldkit import *
OLD=lambda f,a,b:open(os.path.dirname(os.path.abspath(__file__))+'/'+f).read().split(a,1)[1].split(b,1)[0]
BL=10.714; K=1/.42; W=5.4; RISE=.95; FLAT=6.2; WET=-11.; TOP=-1.3; SUN=(-.55,-.42,.60); FY=45.      # FY: where the river falls into the gorge
dk=lambda x:RISE*float(ss(BL,FLAT,abs(x)))
C2=(132.,14.)                                  # the castle
xc=lambda y:8*np.sin(np.asarray(y,float)*.040)*ss(8,34,np.abs(y))
hw=lambda y:9.5+(3.4*(fbm(np.asarray(y,float),0*np.asarray(y,float)+3,.09)-.5)+1.4*(fbm(np.asarray(y,float),0*np.asarray(y,float)+31,.32)-.5))*ss(5,13,np.abs(y))
rd=lambda x:C2[1]*ss(30,115,np.asarray(x,float))+5*np.sin((np.asarray(x,float)-22)*.06)*ss(24,50,np.asarray(x,float))*ss(120,90,np.asarray(x,float))
def road(X,Y): return np.abs(np.asarray(Y,float)-np.where(np.asarray(X,float)>0,rd(X),-4*np.sin((np.asarray(X,float)+22)*.05)*ss(-24,-50,np.asarray(X,float))))
def P(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); r=road(X,Y); far=ss(5,26,r); z=(fbm(X,Y,.035)-.42)*9*far*ss(10,40,np.hypot(X,Y))+(fbm(X+9,Y,.30)-.5)*.40*ss(2.4,5,r); h=np.hypot(X-C2[0],(Y-C2[1])*.8); return z*(1-ss(70,40,h))+15*ss(66,24,h)
def inl(X,Y): return np.abs(np.asarray(X,float)-xc(Y))-hw(Y)      # metres from the edge of the gorge, positive on land
bed=lambda Y:np.where(np.asarray(Y,float)>FY,TOP-1.2,WET-1.5)
def H(X,Y):
    d=inl(X,Y); p=P(X,Y); e=ss(.15,.85,d); return p*e+(bed(Y)-.9*ss(-1,-6,d))*(1-e)
F0=lambda x,y:float(H(x,y))
def ground(X,Y):
    n=fbm(X,Y,.8)-.5; m=fbm(X+4,Y,.22)-.5; r=road(X,Y); d=inl(X,Y); path=ss(2.0+n*1.6,1.1+n*1.4,r)*(np.abs(X)>BL-1)*(.96-.3*ss(.0,.25,m)); rk=np.maximum(ss(1.6+n*2.2,.7+n*1.5,d),ss(.10,.30,m+n*.5)*.55*ss(3,6,r)); return np.maximum(path,ss(.17,.30,-m)*.35*ss(2,5,r)),rk*(1-path),0*n
EXT=(-66,-62,66,72); terrain(EXT,1.,H)
# ---- the walls of the gorge: layers of rock, with ledges and cracks
def wall(s):
    ys=np.arange(EXT[1],FY+3,.75); ts=np.linspace(0,1,19); Q=np.empty((len(ys),len(ts),3)); 
    for i,y in enumerate(ys):
        e=float(xc(y))+s*(float(hw(y))+1.05); zt=float(P(e,y))+.06
        for j,t in enumerate(ts):
            z=zt+(WET-1.7-zt)*t; b=z*.62+1.2*float(fbm(y,z,.05)); st=(b%1.); lay=float(ss(.0,.22,st)*ss(1.,.80,st)); cr=1-abs(2*float(fbm(y+90*s,z*.22,.42))-1); o=t*2.9-.75*lay*ss(0,.10,t)-1.35*(cr-.6)*ss(0,.12,t)+.5*(float(fbm(y*1.7,z*1.7+40*s,.7))-.5)
            Q[i,j]=(e-s*o,y+.35*(float(fbm(z,y,.8))-.5)*ss(0,.1,t),z)
    for i in range(len(ys)-1):
        for j in range(len(ts)-1):
            q=[Q[i,j],Q[i+1,j],Q[i+1,j+1],Q[i,j+1]]; q=q if s>0 else q[::-1]; c=sum(q)/4; b=(c[2]*.31+fbm(c[1],c[2],.08))%1; moss=float(ss(.42,.62,fbm(c[1]+7,c[2],.21)))*float(ss(WET+1,-2,c[2]))*.7; wet=float(ss(WET+1.6,WET+.3,c[2])); t=V(1.06,1.0,.92)*(.80+.36*float(b)); t=t*(1-moss)+V(.62,.92,.45)*moss; t=t*(1-.5*wet)
            face(q,[(p[1]/4.5,p[2]/4.5) for p in q],'rock',tuple(t),None,False)
wall(-1); wall(1)
# ---- the river, and the fall it comes from
def sea(ext,st,z,k=1.):
    xs=np.arange(ext[0],ext[2]+.1,st); ys=np.arange(ext[1],ext[3]+.1,st); X,Y=np.meshgrid(xs,ys); Q=np.clip(ss(1.6,-4.5,inl(X,Y))*3.4*k+.5,0,5)/5; ok=inl(X,Y)<1.2
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            c=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
            if any(ok[a] for a in c): face([(xs[a[1]],ys[a[0]],z) for a in c],[(0,0)]*4,'sea',[(float(Q[a]),0,0) for a in c])
sea((-24,-62,24,FY-.5),1.5,WET); sea((-24,FY+.3,24,72),1.5,TOP)
fx,fw=float(xc(FY)),float(hw(FY))+.4; cs=np.linspace(-fw,fw,58)
for a,b in zip(cs,cs[1:]):
    n0=float(fbm(a*2.3,2.,1.)); L=[(FY+.9,TOP+.02),(FY+.1,TOP-.05)]+[(FY-.25-1.5*t**.6-.35*n0*t,TOP-.1+(WET-TOP+.0)*t) for t in np.linspace(0,1,10)]
    for i,((y0,z0),(y1,z1)) in enumerate(zip(L,L[1:])):
        w=float(fbm(a*3.1,z0*.33+n0*5,1.)); t=i/len(L); c=V(.30,.58,.62)*(1-ss(.34,.62,w))+V(.86,.96,.98)*ss(.34,.62,w); c=c*(.72+.25*n0)*(1-.12*t)+V(.18,.19,.19)*float(ss(.72,1,t)); face([(fx+a,y1,z1),(fx+b,y1,z1),(fx+b,y0,z0),(fx+a,y0,z0)],[(0,0)]*4,'far',tuple(c))
for _ in range(46): x=fx+R.uniform(-fw,fw)*.95; w=R.uniform(.5,1.3); blob((x,FY-2.3-R.uniform(0,1.3),WET-.1),(w,w*.8,w*.55),'far',1,.4,tuple(V(.78,.88,.90)*R.uniform(.85,1.08)))
for _ in range(7): x=fx+R.uniform(-fw,fw)*.8; rock(x,FY-R.uniform(.2,.6),TOP-.5,R.uniform(.7,1.3))
for _ in range(210):
    y=R.uniform(-55,FY-3); s=R.choice([-1,1]); x=float(xc(y))+s*(float(hw(y))-R.uniform(1.5,4.2)); 
    if abs(y)>3.4: rock(x,y,WET-.35,R.uniform(.35,1.5),'rock',False,False)
# ---- the deck, on two big stone piers with arches of timber under it
exec(OLD('arena.py','the same as the little one\n' if False else 'The same as the little one\n','for x in(-BL*.36,BL*.36):'))
for x in(-BL*.36,BL*.36):
    h=dk(x)-.62; box((x,0,(WET-1.6+h)/2),(1.5,4.7,h-WET+1.6),'stone',(.92,.90,.88)); box((x,0,h-.18),(2.0,5.3,.42),'stone',(1.02,1.,.96),skip=''); box((x,0,WET+.55),(2.3,5.6,1.5),'stone',(.70,.72,.70),skip='')
    for y in(-1,1):
        for k in(-1,1): beam((x+k*.7,y*2.1,h-2.6),(x+k*2.7,y*2.1,dk(x+k*2.7)-.42),.26,.30)
for s in(-1,1):
    box((s*(BL-.15),0,-1.7),(1.5,W+.9,3.3),'stone',(.88,.88,.88),skip='')
    for t in(-1,1):      # posts at both ends, each with a lantern
        with at(s*(BL+.25),t*(W/2+.42),0): box((0,0,.5),(.90,.86,2.4),'stone',(.95,.93,.92),skip=''); box((0,0,.02),(1.14,1.08,.5),'stone',(.84,.84,.84),skip=''); box((0,0,1.78),(1.08,1.02,.18),'stone',(1.02,1.,.98),skip=''); box((0,0,1.92),(.34,.34,.10),'iron'); lathe([(.11,0),(.14,.10),(.12,.32),(.05,.40)],'glow',(0,0,1.97),6,(1.1,.84,.48)); [beam((a*.15,b*.15,1.95),(a*.15,b*.15,2.42),.035,.035,'iron') for a in(-1,1) for b in(-1,1)]; lathe([(.27,0),(.05,.22),(0,.25)],'iron',(0,0,2.40),6); post(.6)
# ---- the old gate on the castle side: one tower broken, one still standing, and the banners in rags
def tower(x,y,r,h,broken):
    z=F0(x,y)-.5
    with at(x,y,z,R.uniform(0,90)):
        lathe([(r*1.16,0),(r*1.10,.9),(r,1.05),(r*.97,h)],'stone',n=18,smooth=False,tint=(.93,.92,.94)); post(r*1.15)
        if broken:
            for i in range(18):
                a=2*pi*i/18; k=.3+2.6*float(ss(-.4,1,cos(a-1.))); box((cos(a)*r*.86,sin(a)*r*.86,h+k/2-.05),(.50,r*.36,k),'stone',tv((.92,.91,.93),.06),rz=float(np.degrees(a)),skip='')
        else:
            lathe([(r*.97,h),(r*1.18,h+.45),(r*1.18,h+.95),(0,h+.95)],'stone',n=18,smooth=False,tint=(.96,.95,.97)); [box((cos(a)*r*1.06,sin(a)*r*1.06,h+1.3),(.42,.56,.75),'stone',tv((.95,.94,.96)),rz=float(np.degrees(a)),skip='') for a in np.arange(9)*2*pi/9]
        for a,q in((pi,.45),(pi*.62,.70),(-1.9,.6)): box((cos(a)*r*.985,sin(a)*r*.985,h*q),(.10,.30,1.0),'iron',(.10,.09,.13),rz=float(np.degrees(a)),skip='')
GX=BL+8.6
tower(GX,-6.6,2.0,4.0,True); tower(GX,6.6,2.0,7.6,False)
box((GX,3.98,3.1),(1.1,1.5,1.0),'stone',(.93,.92,.94),skip=''); box((GX,3.35,3.75),(1.0,.9,.7),'stone',(.93,.92,.94),skip='')      # what is left of the arch
for _ in range(26): a=R.uniform(0,6.28); q=R.uniform(2.3,4.6); x,y=GX+cos(a)*q,-7.2+sin(a)*q*.8; rock(x,y,F0(x,y)-.05,R.uniform(.16,.55),'stone') if abs(y)>3.4 else None
for y,L in((4.62,3.0),):
    for i in range(6):
        for j in range(8): u0,u1=i/6,(i+1)/6; v0,v1=j/8,(j+1)/8; k=L*(1-.25*abs(sin(i*2.1))); q=[(GX-2.12-.10*sin(5*u+3*v),y+1.0+1.5*u,6.6-k*v) for u,v in((u0,v1),(u1,v1),(u1,v0),(u0,v0))]; face(q[::-1],[(q_[1]/.8,q_[2]/.8) for q_ in q[::-1]],'cloth',(.95,.30,.32))
# ---- woods: big old trees, firs, ferns, bushes, flowers in the grass
big=fern=fir=None; TREES_=[]; exec('def big'+OLD('forest.py','def big','\npl=[]')); exec('def fir'+OLD('peak.py','def fir','\ndef ground'))
pl=[]
for _ in range(16000):
    x,y=R.uniform(-64,64),R.uniform(-60,70); d=float(inl(x,y)); r=float(road(x,y)); c=hypot(x,y)
    if d<1.9 or r<5.4 or (abs(x)<26 and -24<y<-2 and d<7) or hypot(x-GX,y-6.6)<4.6 or hypot(x-GX,y+7)<4.8 or any((x-a)**2+(y-b)**2<(3.6 if c<42 else 4.2)**2 for a,b in pl): continue
    if R.random()>float(ss(.36,.56,fbm(x,y,.06)))*.9+.12*(d<7)+.03: continue
    if x>24 and r<8.5+.10*(x-24): continue                          # leave the view of the castle open
    pl.append((x,y)); z=F0(x,y)
    if R.random()<.36: fir(x,y,z-.1,R.uniform(1.1,1.7),c>38)
    else: big(x,y,R.uniform(.95,1.45),c>32)
    if len(pl)>150: break
print('trees',len(pl))
for _ in range(1500):
    x,y=R.uniform(-44,46),R.uniform(-40,52); d=float(inl(x,y)); r=float(road(x,y))
    if d<1.0 or r<3.3: continue
    q=R.random(); z=F0(x,y)
    if d<2.2 and q<.5: bush(x,y,z-.2,R.uniform(.7,1.4),'leaf',(.74,1.0,.55))
    elif q<.10: bush(x,y,z-.12,R.uniform(.7,1.5),'leaf',(.72,1.02,.55))
    elif q<.24 and hypot(x,y)<36: fern(x,y,R.uniform(.6,1.1))
    elif q<.30: rock(x,y,z-.1,R.uniform(.2,.8))
for _ in range(3200):
    x,y=R.uniform(-42,44),R.uniform(-30,40)
    if float(inl(x,y))>1.1 and float(road(x,y))>1.9 and R.random()<.8*float(ss(44,14,hypot(x,y)))+.15: tuft(x,y,F0(x,y),R.uniform(.28,.62),(.92,1.02,.70))
for y0,s in((3.6,-1),(-4.0,-1)): 
    with at(-BL-5.2,y0,F0(-BL-5.2,y0),R.uniform(-20,20)): box((0,0,.34),(.44,.34,.95),'stone',(.86,.88,.86)); lathe([(.24,0),(.2,.12),(0,.22)],'stone',(0,0,.80),8,(.86,.88,.86)); post(.35)      # milestones
# ---- everything beyond: hills, woods, the road up to the castle, and mountains with snow
LT=nz(V(*SUN)); HZ=V(.40,.53,.70)
def Hf(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); r=np.hypot(X,Y); a=np.arctan2(Y,X); rg=1-np.abs(2*fbm(X+400,Y-90,.0115)-1); r2=1-np.abs(2*fbm(X-50,Y+170,.031)-1); r3=1-np.abs(2*fbm(X-90,Y+20,.08)-1); m=ss(185,400,r+30*(fbm(X,Y,.02)-.5))*(.55+.45*ss(1.9,.5,np.abs(a)))*(12+82*rg**2.4+26*r2*rg+13*r3*r2); hl=(fbm(X+70,Y,.020)-.45)*26*ss(75,130,r)*ss(60,85,np.hypot(X-C2[0],Y-C2[1]))*ss(6,30,road(X,Y)); return H(X,Y)+m+hl
rs=np.r_[48,np.geomspace(58,500,84)]; th=np.linspace(0,2*pi,301); RR,TT=np.meshgrid(rs,th,indexing='ij'); FX,FY_=RR*np.cos(TT),RR*np.sin(TT); FZ=Hf(FX,FY_); ins=(FX>EXT[0]+1.5)&(FX<EXT[2]-1.5)&(FY_>EXT[1]+1.5)&(FY_<EXT[3]-1.5); FZ=FZ-4*ins
e=1.2; gx=(Hf(FX+e,FY_)-Hf(FX-e,FY_))/(2*e); gy=(Hf(FX,FY_+e)-Hf(FX,FY_-e))/(2*e); q_=np.sqrt(1+gx**2+gy**2); lam=np.clip((-gx*LT[0]-gy*LT[1]+LT[2])/q_,0,1); sl=np.hypot(gx,gy); nn=fbm(FX,FY_,.06); n3=fbm(FX,FY_,.21)
mixc=lambda a,b,k:a*(1-k[...,None])+np.array(b)*k[...,None]
cc=np.array((.27,.46,.13))*(1+(nn-.5)*.7)[...,None]; cc=mixc(cc,(.10,.25,.09),ss(.46,.60,nn)*ss(6,16,road(FX,FY_))*.85); rk=ss(.62,1.0,sl+(n3-.5)*.7); cc=mixc(cc,(.44,.41,.44),rk); sn=ss(34,56,FZ+(n3-.5)*40)*ss(1.75,1.0,sl+(n3-.5)*.5); cc=mixc(cc,(.95,.97,1.05),sn); cc=mixc(cc,(.66,.55,.37),ss(3.4,2.2,road(FX,FY_))*(FX>40)*(FX<C2[0]))
cc=cc*(np.array((.42,.50,.68))+lam[...,None]**1.4*np.array((1.0,.90,.70))*.80)*.72; cc=mixc(cc,HZ,ss(70,560,RR)*.50)
for i in range(len(rs)-1):
    for j in range(len(th)-1):
        q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
        if not all(ins[a] for a in q): face([(FX[a],FY_[a],FZ[a]) for a in q],[(0,0)]*4,'far',[tuple(cc[a]) for a in q])
def shade(i0,hz):      # what is far away gets its light here, not from the bake
    for i in range(i0,len(F_)):
        f=F_[i]; v=f[0]; n=nz(np.cross(v[1]-v[0],v[2]-v[0])); al={'roof':V(.20,.23,.33),'iron':V(.12,.11,.14),'plank':V(.30,.20,.14),'bark':V(.24,.19,.17)}.get(f[2],V(.62,.60,.64)); t=np.asarray(f[3],float); t=t if t.ndim==1 else t[0]
        if f[2]=='glow': c=V(1.0,.80,.42)
        else: c=al*(t/t.max())*(V(.42,.50,.68)+max(0,float(n@LT))*V(1.0,.92,.76)*.95)*.74*(.92+.16*float(fbm(v[0][0]+v[0][1],v[0][2],.5))); c=c*(1-hz)+HZ*hz
        F_[i]=(v,f[1],'far',tuple(c),f[4],None,False)
for _ in range(900):      # woods on the hills
    a=R.uniform(0,2*pi); r=66+R.random()**1.4*150; x,y=r*cos(a),r*sin(a)
    if EXT[0]<x<EXT[2] and EXT[1]<y<EXT[3] or float(road(x,y))<8 or hypot(x-C2[0],y-C2[1])<34 or float(inl(x,y))<4 or float(fbm(x,y,.06))<.42: continue
    z=float(Hf(x,y)); s=R.uniform(1.5,2.6); h_=float(ss(60,520,r))*.50+.03; g=R.uniform(.8,1.2)
    for k,(b,c_,w) in enumerate(((0,3.4,1.35),(1.5,4.7,1.05),(3.0,5.8,.70))):
        ph=R.uniform(0,6)
        for i in range(6): p,q=ph+pi*i/3,ph+pi*(i+1)/3; m=(p+q)/2; l=max(0,cos(m)*LT[0]+sin(m)*LT[1])+.25; c=V(.10,.21,.085)*g*(V(.45,.52,.66)+l*V(1.2,1.1,.85))*(1+.12*k); face([(x+cos(p)*w*s,y+sin(p)*w*s,z+b*s),(x+cos(q)*w*s,y+sin(q)*w*s,z+b*s),(x,y,z+c_*s)],[(0,0)]*3,'far',tuple(c*(1-h_)+HZ*h_))
# ---- the castle, big, on top of its hill
cx,cy=C2; CZ=float(P(cx,cy)); ba=0.; WALK_,COL_=len(WALK),len(COL); i0=len(F_); K0=K; K=2.35*K0/1.0
exec('def castle_'+OLD('arena.py','def castle_','\ncastle_()').replace('38.3-float(np.degrees(ba))','6'));
castle_()
with at(cx+3,cy+2,CZ,6,1.12*K):      # and the high keep behind it
    for x,y,r,h in((1.2,.2,1.05,6.6),(.2,1.6,.6,5.4),(2.4,-1.3,.62,5.0),(-3.9,-4.2,.6,3.0),(4.3,3.9,.7,3.6)):
        lathe([(r*1.1,-.8),(r,.3),(r*.96,h),(r*1.22,h+.2),(r*1.22,h+.55)],'stone',(x,y,0),14,(.80,.80,.88),smooth=False); lathe([(r*1.3,0),(r*.72,r*.95+.3),(.03,2.7*r+.6)],'roof',(x,y,h+.52),14,(.62,.66,.86),smooth=False); [box((x+cos(a)*r*.99,y+sin(a)*r*.99,h*q),(.06,.14,.34),'glow',(1,.8,.4),rz=float(np.degrees(a))) for a in(pi-.5,pi,pi+.6) for q in(.62,.84)]
del COL[COL_:]; del WALK[WALK_:]; shade(i0,.14); K=K0
def bl(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); deck=(np.abs(X)<BL+.8)&(np.abs(Y)<W/2-.22); road_=(np.abs(X)>=BL+.5)&(np.abs(X)<BL+15)&(np.abs(Y)<np.where(np.abs(X-GX)<2.8,2.7,3.4)); return ~(deck|road_)
fl=lambda X,Y:np.where(np.abs(X)<BL+.3,RISE*ss(BL,FLAT,np.abs(X)),H(X,Y))
finish('bridge',dict(sun=SUN,sun_k=4.5,sun_c=(1,.90,.74),soft=1.,sky=(.48,.64,1.0),sky_k=.95,exp=2.7,vk=1.7,block=bl,extra=dict(mask=mask(EXT,1400,ground),ext=[EXT[0],-EXT[3],EXT[2],-EXT[1]],half=round(BL,2),castle=[round(cx,1),round(CZ,1),round(-cy,1)])),ext=(-BL-16,-6,BL+16,6),cell=.2,samples=26,ground=(1100,1100),floor=fl)
