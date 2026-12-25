"""The mountain trail behind the castle: a green, winding climb between rock walls, nine big bushes, two level clearings, a drop on the west side, and at the top a cliff with a stone door that nobody is supposed to find."""
from worldkit import *
EXT=(-38,-26,38,122); px=lambda y:6.4*np.sin((np.asarray(y,float))*.075)*ss(0,14,np.asarray(y,float))
SPOT=[(33,5.2),(63,5.6),(94,7.6)]; BASE=lambda y:np.interp(y,[-26,0,8,24,27,39,54,57,69,84,88,104,122],[-1.6,0,.8,4.2,4.4,4.4,9.0,9.2,9.2,14.0,14.4,14.4,15.0])
wd=lambda y:2.5+sum(r*np.exp(-((np.asarray(y,float)-c)/(r*1.05))**4) for c,r in SPOT)
lev=lambda X,Y:np.maximum.reduce([ss(r+2.4,r+1.0,np.hypot(X-px(c),(Y-c)*1.1)) for c,r in SPOT]); drop=lambda X,Y:ss(41,46,Y)*ss(80,74,Y)*(X<px(Y)); CY=102.6; CX=float(px(94))
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); d=np.abs(X-px(Y)); w=wd(Y); n=fbm(X,Y,.10); m=fbm(X+30,Y,.27); up=ss(w+.5,w+6.5,d)*(4.2+8*n)+ss(w+6,w+22,d)*10*(.4+n)+(m-.5)*1.4*ss(w,w+3,d); dn=-ss(w-.1,w+4.5,d)*15-(m-.5)*2; k=drop(X,Y); up=up*(.35+.65*ss(-14,12,Y))
    wall=ss(CY+.9,CY+2.6,Y+.5*(m-.5))*(9+7*n); return BASE(Y)+np.maximum(up*(1-k)+dn*k*ss(w-.1,w+1,d),wall)+(m-.5)*.28*ss(1.0,2.4,d)*(1-lev(X,Y))
H0_=H
def H(X,Y):      # the way in: level ground cut into the foot of the cliff
    X,Y=np.asarray(X,float),np.asarray(Y,float); z=H0_(X,Y); k=ss(2.9,2.3,np.abs(X-CX))*ss(CY-.2,CY+.4,Y)*ss(CY+5.6,CY+4.6,Y); return z*(1-k)+(14.4)*k
def fir(x,y,z,s,far=False):
    """a green fir without any snow: skirts of needles with ragged hems, one above the other"""
    n=9 if far else 13; T_=4 if far else 6; h_=R.uniform(4.6,5.6); TREES_.append([round(float(x),2),round(-float(y),2),round(1.9*s,2)]); g=R.uniform(.85,1.15); pipe([(x,y,z-.3),(x,y,z+h_*.5*s)],[.17*s,.08*s],'bark',5)
    for k in range(T_):
        f=k/(T_-1); rr=1.72*(1-f)**.85+.30; z0=.55+(h_-1.5)*f; z1=z0+1.75-.55*f; ph=R.uniform(0,6); c=V(x,y,z+z0*s); q=[]
        for i in range(2*n): a=ph+pi*i/n; o=i%2; rad=rr*(1. if o else .70)*R.uniform(.92,1.08); q.append((V(x+cos(a)*rad*s,y+sin(a)*rad*s,z+(z0-(.20 if o else .0)+R.uniform(-.05,.05))*s),V(cos(a),sin(a),.55)))
        top=V(x,y,z+z1*s); lo=tuple(np.array((.30,.52,.26))*g); hi=tuple(np.array((.62,.98,.46))*g)
        for i in range(2*n): (a,na),(b,nb)=q[i],q[(i+1)%(2*n)]; face([a,b,top],[(i*.35,1),((i+1)*.35,1),((i+.5)*.35,0)],'pine',[lo,lo,hi],('n',[tuple(na),tuple(nb),(0,0,1)],c,1.4*s),True); face([b,a,c+V(0,0,.25*s)],[(0,0),(.3,0),(.15,.5)],'pine',[tuple(np.array(lo)*.5)]*3,('n',[(0,0,-1)]*3,c,1.4*s),True)
    post(.34*s,x,y)
def ground(X,Y):
    d=np.abs(X-px(Y)); n=fbm(X,Y,1.1)-.5; m=fbm(X,Y,.35)-.5; path=ss(1.2,.5,(d+n*1.1)/(1.35+.22*(wd(Y)-2.5)))*(.60+.9*m)*ss(101,95,Y); e=.4; st=np.hypot((H(X+e,Y)-H(X-e,Y))/(2*e),(H(X,Y+e)-H(X,Y-e))/(2*e)); return np.clip(path,0,1)*.92,ss(.80,1.25,st+n*.5),0*m
F0=lambda x,y:float(H(x,y)); W=lambda y,s,o:float(px(y))+s*(float(wd(y))+o)
# --- the nine bushes. Each one is its own part, so that it can shake
BU=[(12,1,-.55),(20,-1,-.55),(30.5,1,-1.3),(38,-1,-1.2),(50,1,-.55),(59.5,1,-1.2),(66,-1,-1.5),(80,-1,-.55),(91,1,-1.7)]; BUSH=[]
for i,(y,s,o) in enumerate(BU):
    x=W(y,s,o); z=F0(x,y); BUSH.append([round(x,2),round(z,2),-y])
    with dyn(f'b{i}',(x,y,z)):
        t=tv((.86,1.10,.74),.10)
        for k in range(6): a=2*pi*k/6+R.uniform(-.2,.2); r=.40; blob((x+cos(a)*r,y+sin(a)*r,z+.42+.12*(k%2)),(.46,.46,.44),'leaf',2,.24,t)
        blob((x,y,z+.80),(.52,.52,.46),'leaf',2,.24,tuple(np.array(t)*1.10))
        for k in range(9): a=R.uniform(0,2*pi); r=R.uniform(.5,.74); blob((x+cos(a)*r,y+sin(a)*r,z+R.uniform(.35,1.0)),(.045,.045,.045),'bloom',1,.05,[(1.2,.42,.46),(1.2,1.0,.55),(.85,.62,1.2)][i%3])
    post(.62,x,y)
# --- foot of the trail: two old milestones and a board
for s in(-1,1): 
    with at(W(3,s,-.35),3,F0(W(3,s,-.35),3),R.uniform(-9,9)): box((0,0,.62),(.44,.36,1.4),'stone',(.92,.95,1.0)); box((0,0,1.36),(.54,.46,.14),'stone'); post(.36)
with at(W(6,-1,-.4),6,F0(W(6,-1,-.4),6),14): box((0,0,.7),(.11,.11,1.5),'beam'); box((0,-.08,1.28),(1.05,.07,.60),'plank'); quad((-.26,-.125,1.02),(.26,-.125,1.02),(.26,-.125,1.54),(-.26,-.125,1.54),None,art='mount'); post(.3)
# rope along the drop
ys=np.arange(43,78,2.4); pts=[(W(y,-1,.05),float(y)) for y in ys]
for x,y in pts: box((x,y,F0(x,y)+.5),(.11,.11,1.15),'beam'); post(.2,x,y)
for zz in(.95,.6): pipe([q for (a,b),(c,d) in zip(pts,pts[1:]) for q in((a,b,F0(a,b)+zz),((a+c)/2,(b+d)/2,(F0(a,b)+F0(c,d))/2+zz-.10))],.022,'hay',4)
# --- the cliff at the top. The door is a slab of the same stone, with a crown and a crystal worn almost flat
z0=F0(CX,CY-1)
with at(CX,CY,z0,0,1.32):
    for s in(-1,1):
        box((s*1.45,.11,1.7),(.75,.66,3.8),'stone',(.80,.84,.86)); box((s*2.6,1.0,1.8),(1.7,1.6,4.2),'rock',(.95,.95,.98),rz=s*-6); rock(s*3.9,.7,0,1.5,'rock',False); rock(s*2.2,-.35,0,.55,'rock',False); rock(s*5.8,1.0,-.1,1.9,'rock',False)
    box((0,.11,3.55),(3.9,.70,.85),'stone',(.80,.84,.86)); box((0,1.0,4.6),(6.8,1.8,1.5),'rock',(.95,.95,.98)); rock(-1.6,.6,4.5,1.2,'rock',False); rock(1.5,.7,4.4,1.3,'rock',False); rock(0,.9,5.0,1.4,'rock',False)
    # behind it is the hall itself (crypt.py), which castle.js puts there
    for x_,y_,q_ in((-1.3,-.5,.26),(1.25,-.6,.32),(.7,-1.0,.15),(-.8,-1.2,.13),(1.8,-1.1,.20)): rock(x_,y_,-.05,q_,'stone',False)
    with dyn('sdoor',(0,0,0)):
        box((0,.22,1.6),(2.16,.36,3.24),'rock',(.92,.93,.98)); box((0,.02,1.7),(1.7,.08,2.5),'stone',(.78,.82,.84))
        for a,b in(((-.42,1.75),(-.42,2.35)),((-.42,2.35),(-.2,2.05)),((-.2,2.05),(0,2.45)),((0,2.45),(.2,2.05)),((.2,2.05),(.42,2.35)),((.42,2.35),(.42,1.75)),((.42,1.75),(-.42,1.75)),((0,1.5),(-.22,1.05)),((-.22,1.05),(0,.5)),((0,.5),(.22,1.05)),((.22,1.05),(0,1.5))): beam((a[0],-.03,a[1]),(b[0],-.03,b[1]),.07,.05,'stone',(.58,.62,.66))
        for k in range(26): blob((R.uniform(-1.05,1.05),-.05,R.uniform(1.4,3.3)),(.13,.06,.15),'leaf',1,.3,tv((.7,.95,.6),.12))
    solid(4.4,1.9,-3.3,1.0); solid(4.4,1.9,3.3,1.0)
    for x_,y_,q_ in((-1.7,2.6,1.7),(1.7,2.6,1.8),(0,3.0,1.9),(-3.0,2.2,1.8),(3.1,2.2,1.7)): rock(x_,y_,4.6,q_,'rock',False)
# --- trees, rocks, flowers, grass
pl=[]
for _ in range(20000):
    x,y=R.uniform(-36,36),R.uniform(-24,119); d=abs(x-float(px(y)))-float(wd(y)); k=float(drop(x,y))
    if d<1.3 or k>.1 and d<14 or R.random()>.80-.5*ss(3,14,d) or any((x-a)**2+(y-b)**2<(1.9+.05*d)**2 for a,b in pl) or(abs(x-CX)<9 and y>97): continue
    pl.append((x,y))
    if len(pl)>250: break
for x,y in pl:
    near=abs(x-float(px(y)))-float(wd(y))<5; z=F0(x,y)
    if y<46 and R.random()<.62: tree(x,y,z,R.uniform(.9,1.35),not near,(R.uniform(.72,1.0),R.uniform(.86,1.05),R.uniform(.7,.95)))
    else: fir(x,y,z-.15,R.uniform(.80,1.30),not near)
for y in np.arange(-14,100,1.9):
    for s in(-1,1):
        if R.random()<.60:
            x=W(y,s,R.uniform(.25,1.3))
            if float(drop(x-.5,y))<.2 and all(np.hypot(x-b[0],y+b[2])>1.4 for b in BUSH): rock(x,y,F0(x,y)-.12,R.uniform(.35,1.0),'rock',False)
for _ in range(3600):
    y=R.uniform(-22,101); x=float(px(y))+R.choice([-1,1])*(1.3+abs(R.normal(0,4.2)))
    if abs(x)<34 and float(drop(x,y))<.3: tuft(x,y,F0(x,y),R.uniform(.18,.42))
terrain(EXT,1.0,H)
MH=lambda X,Y:-3.6+(2.6*fbm(X,Y,.035)-1.3)*ss(-26,-50,Y)-3.0*ss(-40,-140,Y)+30*ss(-170,-330,Y)*fbm(np.asarray(X,float)+90,Y,.011)
def far():
    na,nr=160,30; A=np.linspace(-pi,pi,na+1); Q=np.linspace(0,1,nr+1); rr=58+(Q**1.25)*330; A_,R_=np.meshgrid(A,rr); X,Y=R_*np.sin(A_),50+R_*np.cos(A_); west=ss(-.2,-.75,np.sin(A_)); back=ss(-.3,-.8,np.cos(A_)); low=np.maximum(west,back)
    bmp=lambda cx,cy,sx,sy,h:h*np.exp(-np.abs((X-cx)/sx)**1.6-np.abs((Y-cy)/sy)**1.6); rid=lambda s,o:1-np.abs(2*fbm(X+o,Y-o,s)-1)*1.7
    pk=np.maximum.reduce([bmp(-30,230,80,80,140),bmp(90,230,80,70,110),bmp(150,120,66,80,90),bmp(-170,200,60,70,60)]); r1,r2,r3=rid(.013,40),rid(.031,90),rid(.075,13); Z=(12+10*fbm(X,Y,.03)+12*ss(60,120,R_))*(1-low)+low*(-22+16*fbm(X,Y,.02)+20*ss(170,330,R_)*fbm(X+40,Y,.012))+pk*(.50+.34*r1+.20*r2+.09*r3); so=ss(-14,-30,Y)*ss(1.7,1.2,np.abs(X)/(np.abs(Y)+30)); Z=Z*(1-so)+MH(X,Y)*so; Z[:,-1]=Z[:,0]; P=np.stack([X,Y,Z],-1)
    W_=np.concatenate([P[:,-2:-1],P,P[:,1:2]],1); N=np.cross(np.gradient(P,axis=0),np.gradient(W_,axis=1)[:,1:-1]); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9; N*=np.sign(N[...,2:3]+1e-9); s_=nz(V(*SUN)); n=fbm(X,Y,.05)
    snow=ss(40,66,Z+16*(n-.5))*ss(.40,.58,N[...,2]); rk=V(.40,.40,.45)*(.80+.45*r3[...,None]); g_=V(.24,.44,.22)*(.7+.8*n[...,None]); gr=ss(44,18,Z); al=rk*(1-gr[...,None])+g_*gr[...,None]; al=al*(1-snow[...,None])+V(.90,.94,1.04)*snow[...,None]
    al=al*(1-so[...,None])+V(.36,.58,.17)*(.72+.6*n[...,None])*so[...,None]; dist=np.hypot(X,Y-50); hz_=(np.clip((dist-40)/520+.35*ss(30,-20,Z),0,.70)*(1-so)+np.clip((np.hypot(X,Y+20)-60)/430,0,.55)*so)[...,None]; li=np.clip(N@s_,0,1)
    for j in range(nr):
        for i in range(na):
            q=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]; p=[P[a] for a in q]; fn=np.cross(p[1]-p[0],p[3]-p[0]); up=fn[2]>0; fn=nz(fn)*(1 if up else -1); lf=max(0,float(fn@s_)); c=[al[a]*(V(.50,.58,.78)*.72+(.35*li[a]+.65*lf)*V(1.15,1.0,.76)*1.05)*(1-hz_[a])+V(.70,.82,.92)*hz_[a] for a in q]
            face(p if up else p[::-1],[(0,0)]*4,'far',[tuple(a) for a in(c if up else c[::-1])],None,True)
# what you see when you turn round at the foot of the trail: the road goes on through meadows with trees in them. All of it is coarse and has its light painted in
def meadow():
    s_=nz(V(*SUN)); haze=lambda x,y:float(np.clip((hypot(x,y+20)-60)/430,0,.55)); lit=lambda al,n,x,y:tuple((V(*al)*(V(.50,.58,.78)*.75+max(0,float(n@s_))*V(1.15,1.0,.76)*1.05))*(1-haze(x,y))+V(.70,.82,.92)*haze(x,y))
    rx=lambda y:9*sin((y+26)*.035)+.05*(y+26); ys=np.arange(-20,-190,-4.)
    for a,b in zip(ys,ys[1:]):
        P=[(rx(a)-1.5,a),(rx(b)-1.5,b),(rx(b)+1.5,b),(rx(a)+1.5,a)]; face([V(x,y,float(MH(x,y))+.10) for x,y in P],[(0,0)]*4,'far',[lit((.66,.50,.32),V(0,0,1),x,y) for x,y in P],None,True)
    def ball(x,y,z,r,al):
        v,f=ICO[1]; w=1+.34*(fbm(v[:,0]*1.7+x,v[:,1]*1.7+y+v[:,2],1.)-.5)*2; p=v*w[:,None]*V(*r)+V(x,y,z); k=[lit(np.array(al)*(.62+.38*(q[2]*.5+.5)),nz(q*V(1,1,1.2)),x,y) for q in v]
        for t in f: t=list(t); face(p[t],[(0,0)]*3,'far',[k[i] for i in t],None,True)
    q=[]
    for _ in range(4000):
        y=-30-R.uniform(0,1)**1.4*230; x=R.uniform(-1,1)*(34+abs(y)*.75)
        if abs(x-rx(y))<5.5 or fbm(np.array([x]),np.array([y]),.03)[0]<.47 or any(hypot(x-a,y-b)<4.2 for a,b in q): continue
        q.append((x,y))
        if len(q)>=210: break
    for x,y in q:
        z=float(MH(x,y))-.1; s=R.uniform(.85,1.45); g=R.uniform(.82,1.15)
        if R.random()<.70:
            for i in range(4): a,b=i*pi/2,(i+1)*pi/2; face([V(x+cos(a)*.24*s,y+sin(a)*.24*s,z),V(x+cos(b)*.24*s,y+sin(b)*.24*s,z),V(x+cos(b)*.16*s,y+sin(b)*.16*s,z+2.4*s),V(x+cos(a)*.16*s,y+sin(a)*.16*s,z+2.4*s)],[(0,0)]*4,'far',[lit((.30,.20,.14),V(cos(a+.8),sin(a+.8),0),x,y)]*4,None,True)
            ball(x,y,z+3.6*s,(2.0*s,2.0*s,1.7*s),(.40*g,.62*g,.17)); ball(x+.9*s,y-.4*s,z+4.4*s,(1.3*s,1.3*s,1.1*s),(.46*g,.68*g,.20))
        else:
            for t in range(3):
                r0,z0,z1=(1.9-.5*t)*s,z+(.5+1.4*t)*s,z+(2.9+1.45*t)*s
                for i in range(7): a,b=i*2*pi/7+t,(i+1)*2*pi/7+t; n_=nz(V(cos((a+b)/2),sin((a+b)/2),.55)); face([V(x+cos(a)*r0,y+sin(a)*r0,z0),V(x+cos(b)*r0,y+sin(b)*r0,z0),V(x,y,z1)],[(0,0)]*3,'far',[lit((.12*g,.27*g,.13),n_,x,y)]*2+[lit((.24*g,.46*g,.20),n_,x,y)],None,True)
SUN=(-.62,-.46,.64); far(); meadow()
finish('peak',dict(sun=SUN,sun_k=4.4,sun_c=(1,.93,.76),soft=1.6,sky=(.50,.66,1.0),sky_k=.80,exp=2.0,vk=1.6,block=lambda X,Y:(np.abs(X-px(Y))>wd(Y)+.3)|(Y>CY-.5)|(Y<-9.5),extra=dict(mask=mask(EXT,1200,ground),ext=[EXT[0],-EXT[3],EXT[2],-EXT[1]],bush=BUSH,door=[round(CX,2),round(z0,2),-CY],spots=[[round(float(px(c)),2),round(F0(px(c),c),2),-c] for c,r in SPOT])),ext=(-24,-12,24,106),cell=.25,samples=int(__import__('os').environ.get('SPP_',28)),ground=(800,1700),floor=H)
