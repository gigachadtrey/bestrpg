"""Sunwell, the town in the desert: flat clay houses with coloured doors round a pool, palms, two market stalls, a gate to the south. Blender axes, +Y is north."""
from worldkit import *
EXT=(-52,-52,52,52); PO=(0,3.0); PR=(4.6,3.5); GY=-23.5
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); r=np.hypot(X,(Y-1)*1.02); n=fbm(X,Y,.05); m=fbm(X+20,Y,.3)-.5; gate=ss(5.5,3.,np.abs(X))*ss(-10,-20,Y); du=ss(25,40,r)*(1-.80*gate); z=du*(1.6+2.6*n+1.5*np.sin(X*.13+Y*.09+4*n))+m*.10*ss(8,14,r); p=np.hypot((X-PO[0])/PR[0],(Y-PO[1])/PR[1])+m*.10; return z*(1-ss(1.5,1.1,p))-.85*ss(1.12,.62,p)
F0=lambda x,y:float(H(x,y)); SX,SY=-6.8,-8.6
HS=[(-14.5,8.5,62),(-7.5,15.2,18),(3.2,16.6,-6),(12.6,12.2,-42),(16.2,2.0,-88),(14.0,-9.0,-122),(-16.4,-3.0,92),(-13.0,-13.6,130)]
def ground(X,Y):
    n=fbm(X,Y,.7)-.5; q=np.hypot(X-PO[0],(Y-PO[1])*1.2); ring=ss(1.7,.9,np.abs(q-8.3)+n*1.6); street=ss(2.3,1.3,np.abs(X)+n*1.5)*ss(-2,-6,Y)*ss(-40,-28,Y); d=np.maximum(ring,street)
    for x,y,r in HS: a=radians(r); L=np.hypot(x-PO[0],y-PO[1]); ux,uy=(PO[0]-x)/L,(PO[1]-y)/L; t=np.clip((X-x)*ux+(Y-y)*uy,0,L-7); d=np.maximum(d,ss(1.2,.6,np.hypot(X-x-t*ux,Y-y-t*uy)+n*1.0)*.9)
    p=np.hypot((X-PO[0])/PR[0],(Y-PO[1])/PR[1])+n*.35; return np.clip(d,0,1)*(.65+.8*n).clip(0,1),0*n,ss(1.75,1.35,p)*ss(.78,.95,p)
terrain(EXT,1.0,H)
CLAY=[(1.16,.98,.76),(1.10,.86,.64),(1.24,1.10,.92),(1.04,.80,.60)]; DOOR=dict(b=(.40,.78,1.10),r=(1.05,.42,.30),g=(.46,.86,.62),y=(1.2,.92,.40)); DOORS=[]
def win(x,y,z,w=.62,h=.86,c=(.40,.78,1.10)):
    quad((x-w/2,y+.10,z),(x+w/2,y+.10,z),(x+w/2,y+.10,z+h),(x-w/2,y+.10,z+h),'iron',(.16,.13,.15)); box((x,y-.03,z-.04),(w+.24,.22,.09),'stone',(1.2,1.1,.9)); [box((x+s*(w/2+.15),y-.05,z+h/2),(.28,.05,h+.04),'plank',c) for s in(-1,1)]; [box((x+q*w*.25,y+.02,z+h/2),(.03,.03,h),'beam') for q in(-1,0,1)]; box((x,y+.02,z+h*.52),(w,.03,.03),'beam')
def adobe(x,y,rz,w,d,h,c=0,col='b',up=None,dome=False,awn=None,dx=0,stairs=False):
    t=CLAY[c]; k=DOOR[col]
    with at(x,y,min(0,F0(x,y))-.0,rz):
        # walls lean in a little and have a soft edge at the top
        W=lambda z:1-.018*z
        def shell(w,d,h,z0=0):
            for i,(a,b) in enumerate((((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1)))):
                P=lambda q,z:(q[0]*w/2*W(z),q[1]*d/2*W(z),z0+z); quad(P(a,-.3),P(b,-.3),P(b,h+.34),P(a,h+.34),'plaster',t,div=1.6); o=lambda q,z,e:(q[0]*(w/2*W(z)-e),q[1]*(d/2*W(z)-e),z0+z); quad(P(a,h+.34),P(b,h+.34),o(b,h+.34,.24),o(a,h+.34,.24),'plaster',tuple(np.array(t)*1.06)); quad(o(b,h,.24),o(a,h,.24),o(a,h+.34,.24),o(b,h+.34,.24),'plaster',t)
            quad((-w/2+.2,-d/2+.2,z0+h),(w/2-.2,-d/2+.2,z0+h),(w/2-.2,d/2-.2,z0+h),(-w/2+.2,d/2-.2,z0+h),'dirt',(1.3,1.2,1.05))
        shell(w,d,h); solid(w,d); f=-d/2+.02
        [beam((q,f+.3,h-.32),(q,f-.38,h-.32),.13,mat='beam') for q in np.arange(-w/2+.5,w/2-.2,.85)]
        quad((dx-.52,f-.03,0),(dx+.52,f-.03,0),(dx+.52,f-.03,2.1),(dx-.52,f-.03,2.1),'plank',k); [box((dx+s*.60,f-.03,1.08),(.17,.18,2.2),'beam') for s in(-1,1)]; box((dx,f-.03,2.2),(1.42,.20,.18),'beam',rot=True); box((dx+.34,f-.07,1.0),(.05,.07,.16),'brass'); box((dx,f-.45,-.02),(1.5,.9,.16),'stone',(1.2,1.1,.92))
        a=M[0]@V(dx,f-1.2,0)+M[1]; DOORS.append([round(float(a[0]),2),round(float(-a[1]),2)])
        for q in(-1,1):
            xx=q*w*.32 if abs(q*w*.32-dx)>1.25 else None
            if xx is not None: win(xx,f-.02,1.05,c=k)
        for s in(-1,1):
            with at(s*w/2,0,0,90*s): win(R.uniform(-.8,.8),-.04,1.15,c=k)
        if up:
            uw,ud,uh,ux,uy=up
            with at(ux,uy,h): shell(uw,ud,uh); win(0,-ud/2,.75,c=k)
        if dome: lathe([(1.55,0),(1.55,.35),(1.42,.8),(1.08,1.28),(.55,1.60),(0,1.72)],'plaster',(dome,.2,h),18,(.44,.80,1.02)); lathe([(.05,0),(.05,.3),(.12,.42),(.05,.55),(0,.8)],'brass',(dome,.2,h+1.68),8)
        if awn:
            ax,aw=awn; quad((ax-aw/2,f-1.7,2.05),(ax+aw/2,f-1.7,2.05),(ax+aw/2,f,2.62),(ax-aw/2,f,2.62),'stripe',(1.1,.8,.5) if col!='r' else (.8,.95,1.3)); quad((ax+aw/2,f-1.7,2.03),(ax-aw/2,f-1.7,2.03),(ax-aw/2,f,2.60),(ax+aw/2,f,2.60),'stripe',(.8,.6,.4))
            for s in(-1,1): beam((ax+s*(aw/2-.1),f-1.62,0),(ax+s*(aw/2-.1),f-1.62,2.08),.09); post(.14,ax+s*(aw/2-.1),f-1.62)
        if stairs:
            n=9
            for i in range(n): box((w/2+.45,-d/2+.5+i*.32,(i+1)*h/n/2),(.85,.34,(i+1)*h/n),'plaster',tuple(np.array(t)*1.04))
            solid(.9,3.0,w/2+.45,-d/2+1.8)
adobe(-14.5,8.5,62,6.2,5.2,2.9,0,'b',(3.2,3.0,2.3,-1.2,.8),awn=(1.9,2.2),dx=-.4)
adobe(-7.5,15.2,18,5.6,4.8,2.8,1,'g',stairs=True); CLAY.append((.78,.62,.46)); DOOR['o']=(.52,.44,.36); adobe(3.2,16.6,-6,7.0,5.4,3.1,4,'o',dx=0); adobe(12.6,12.2,-42,5.8,5.0,2.8,3,'r',(3.0,2.8,2.2,1.1,.9),awn=(-1.6,2.2),dx=.9)
adobe(16.2,2.0,-88,6.0,5.0,3.0,0,'y',stairs=True); adobe(14.0,-9.0,-122,5.6,5.0,2.8,2,'g',(2.8,2.8,2.2,-1.0,.8)); adobe(-16.4,-3.0,92,6.0,5.0,2.9,3,'y',awn=(1.6,2.4),dx=-1.0); adobe(-13.0,-13.6,130,5.4,4.8,2.8,1,'r',dome=.4)
for x,y,r_,c in((-20,17,30,1),(20,19,-30,0),(23,-3,-90,2),(-23,4,88,0),(10,24,-10,3),(-6,24,8,2)): adobe(x,y,r_,5.4,4.8,2.8+.3*(c%2),c,'bgyr'[c])
# the elder's house, straight across the pool from the gate, is the oldest one: plaster gone in big pieces, cracks, boards on the windows, two beams that keep the wall up
with at(3.2,16.6,min(0,F0(3.2,16.6)),-6):
    f=-5.4/2-.03; q_=np.random.default_rng(4)
    def scab(x,z,r):
        P=[(cos(a)*r*q_.uniform(.65,1.1)*1.35,sin(a)*r*q_.uniform(.6,1.05)) for a in np.arange(10)*pi/5]; [tri((x,f,z),(x+P[i][0],f+.01,z+P[i][1]),(x+P[(i+1)%10][0],f+.01,z+P[(i+1)%10][1]),'stone',(1.05,.70,.46)) for i in range(10)]
    [scab(*v) for v in((-2.9,.55,.50),(1.15,2.62,.42),(3.0,2.2,.40),(-1.15,2.55,.34),(3.05,.35,.36))]
    def crack(x,z,n,w0=.035):
        for i in range(n): x2=x+q_.uniform(-.20,.20); z2=z+q_.uniform(.14,.30); w=w0*(1-i/n)+.006; quad((x-w,f-.012,z),(x+w,f-.012,z),(x2+w*.8,f-.012,z2),(x2-w*.8,f-.012,z2),'iron',(.12,.08,.06)); x,z=x2,z2
    crack(-1.35,.1,12); crack(1.5,.2,8); crack(-3.2,1.1,8,.025); crack(2.9,.7,8,.03)
    for x in(-2.24,2.24): beam((x-.62,f-.12,1.22),(x+.60,f-.12,1.62),.045,.17,mat='plank',tint=(.66,.54,.42)); beam((x-.58,f-.14,1.88),(x+.62,f-.14,1.62),.045,.16,mat='plank',tint=(.58,.46,.36))
    for x,t in((-3.35,.35),(1.55,-.25)): beam((x-t,f-1.15,-.05),(x,f+.02,2.35),.17,tint=(.8,.7,.6)); post(.2,x-t,f-1.05)
    # what is left of an awning
    beam((-.95,f-1.35,0),(-.88,f-1.30,2.28),.08); beam((1.0,f-1.35,0),(1.10,f-1.22,2.0),.08); post(.12,-.95,f-1.35); post(.12,1.0,f-1.35)
    P=lambda x,k:(x,f-1.35*k,2.62-.42*k-.10*sin(k*3)-.12*(x>0)*k)
    for i in range(6):
        xa,xb=-1.0+i*.35,-.65+i*.35; ka,kb=(1,.96,.88,.62,.95,.98,.90)[i],(1,.96,.88,.62,.95,.98,.90)[i+1]; quad(P(xa,ka),P(xb,kb),P(xb,0),P(xa,0),'cloth',(.72,.46,.34)); U=lambda q:(q[0],q[1],q[2]-.035); quad(U(P(xb,kb)),U(P(xa,ka)),U(P(xa,0)),U(P(xb,0)),'cloth',(.5,.32,.24))
    [rock(x,f-y,-.03,r_,'stone') for x,y,r_ in((-3.0,.5,.22),(-2.5,.7,.14),(-3.3,.95,.16),(3.1,.45,.20),(2.7,.75,.13),(3.4,.9,.24))]; pot(-1.55,f-.45,0,1.1,False,(.72,.46,.34)); pot(2.0,f-.42,0,.8,False,(.60,.56,.52)); cartwheel((3.35,f-.30,.50),ph=.5)
    for x in(-.75,.75): tuft(x*1.9,f-.35,0,.35,(1.2,1.0,.6))
    lathe([(.05,0),(.09,.05),(.11,.26),(.03,.32)],'glow',(-.82,f-.25,1.78),6,(1.4,.85,.36)); beam((-.82,f,2.16),(-.82,f-.27,2.16),.03,mat='iron')
# --- the pool with a low rim, the deep stone ring where the spring comes up
[rock(PO[0]+cos(a)*PR[0]*1.16*R.uniform(.97,1.05),PO[1]+sin(a)*PR[1]*1.18*R.uniform(.97,1.05),-.08,R.uniform(.20,.42),'rock',False) for a in np.arange(0,6.28,.21)]
a=np.linspace(0,2*pi,33); [tri((PO[0],PO[1],-.16),(PO[0]+cos(p)*PR[0]*1.16,PO[1]+sin(p)*PR[1]*1.16,-.16),(PO[0]+cos(q)*PR[0]*1.16,PO[1]+sin(q)*PR[1]*1.16,-.16),'water',(.62,1.25,1.35)) for p,q in zip(a,a[1:])]
for q in np.linspace(-.78,.78,8): post(1.35,PO[0]+q*PR[0],PO[1]); post(1.3,PO[0]+q*PR[0]*.8,PO[1]+1.9); post(1.3,PO[0]+q*PR[0]*.8,PO[1]-1.9)
lathe([(.95,-.7),(.95,.42),(1.08,.44),(1.08,.60),(.74,.60),(.74,.1)],'stone',PO+(0,),14,(1.15,1.08,.94),smooth=False); lathe([(.74,.36),(0,.42)],'water',PO+(0,),14,(.7,1.4,1.5))
def palm(x,y,z,s=1.,far=False):
    a=R.uniform(0,2*pi); L=R.uniform(.5,1.7); h=R.uniform(4.4,6.0)
    with at(x,y,z,0,s):
        q=lambda t:V(cos(a)*L*t**1.8,sin(a)*L*t**1.8,h*t); ks=np.linspace(0,1,5 if far else 9); pipe([q(k)-(V(0,0,.3) if k==0 else 0) for k in ks],[.24-.12*k+(.10 if k==0 else 0) for k in ks],'bark',5 if far else 7,(1.25,1.12,.95)); c=q(1); nf=7 if far else 11
        if not far: [blob(tuple(c+V(cos(b)*.17,sin(b)*.17,-.18)),(.10,.10,.14),'bark',1,.05,(1.1,.62,.30)) for b in(0,2.1,4.2)]
        for i in range(nf):
            b=2*pi*i/nf+R.uniform(-.2,.2); up_=R.uniform(.35,1.05); r=R.uniform(2.0,2.7); o=V(cos(b),sin(b),0); w=V(-sin(b),cos(b),0); N=5 if far else 9; sp=[c+o*r*(1-(1-t)**1.35)+V(0,0,up_*sin(t*2.2)-1.75*t**2.3) for t in np.linspace(0,1,N+1)]; t_=tv((1.02,1.34,.62),.12)
            for k in range(N):
                t=(k+.5)/N; wd=.62*sin(pi*(.16+.80*t))**.8; f=nz(sp[k+1]-sp[k])
                for sd in(-1,1):
                    tip=(sp[k]+sp[k+1])/2+w*sd*wd+f*.34-V(0,0,.26+.10*t); p=[sp[k],sp[k+1],tip]; p=p if sd<0 else p[::-1]; nn=[tuple(nz(V(0,0,1)+o*.35+w*sd*.35))]*3; uv=[(0,t),(0,t+.1),(.4,t)]
                    face(p,uv,'leaf',t_,('n',nn,c,1.5),True); face(p[::-1],uv[::-1],'leaf',tuple(np.array(t_)*.72),('n',[tuple(-V(*q_)*.4+V(0,0,.3)) for q_ in nn],c,1.5),True)
        post(.26)
for x,y,s in((-6.4,5.6,1.),(-5.2,-.9,1.1),(5.8,6.0,1.05),(6.3,.4,.9),(-9.5,-9.2,1.),(8.6,-13.6,1.1),(8.2,19.6,1.),(-10.6,1.4,.85),(20.4,-13.4,1.),(-19.8,-9.8,1.05),(3.6,-19.6,.95),(-4.2,-18.4,1.05)): palm(x,y,F0(x,y),s)
for _ in range(16): a=R.uniform(0,6.28); r=R.uniform(29,46); x,y=cos(a)*r,sin(a)*r; (abs(x)>7 or y>0) and palm(x,y,F0(x,y)-.1,R.uniform(.9,1.2),True)
for _ in range(420):
    a=R.uniform(0,6.28); k=R.uniform(1.22,1.62); x,y=PO[0]+cos(a)*PR[0]*k,PO[1]+sin(a)*PR[1]*k; tuft(x,y,F0(x,y),R.uniform(.22,.55),(1.0,1.05,.80))
# --- market
def stall(x,y,r,foods,c=(1,1,1)):
    with at(x,y,0,r):
        [box((a*1.3,b*.75,1.15 if b<0 else 1.3),(.09,.09,2.3 if b<0 else 2.6),'beam') for a in(-1,1) for b in(-1,1)]; quad((-1.6,-1.25,2.12),(1.6,-1.25,2.12),(1.6,.95,2.72),(-1.6,.95,2.72),'stripe',c); quad((1.6,-1.25,2.09),(-1.6,-1.25,2.09),(-1.6,.95,2.69),(1.6,.95,2.69),'stripe',tuple(np.array(c)*.8)); box((0,-.35,.42),(2.6,.9,.84),'plank',(.96,.86,.74))
        for i,f in enumerate(foods):
            with at(-.86+i*.86,-.42,.98,0): a=.40; box((0,0,0),(.8,.72,.20),'plank'); quad((-a+.04,-.30,.11),(a-.04,-.30,.11),(a-.04,.30,.16),(-a+.04,.30,.16),None,art=f)
        solid(2.8,1.5)
stall(-7.6,-5.2,140,('gold','apple','green'),(1.2,.9,.5)); stall(7.4,-5.6,-140,('bread','gold','bread'),(.6,1.05,1.3)); pot(-9.0,-3.6); pot(-9.4,-4.4,0,.8,False); crate(-5.6,-6.9,0,.6,None,'apple'); sack(9.2,-4.2); sack(9.5,-5.0); barrel(5.8,-7.4); [pot(x,y,0,s,g) for x,y,s,g in((1.6,12.6,1.,True),(5.0,12.8,1.,True),(-11.0,11.0,.9,False),(11.9,-1.2,1.,True),(-12.4,-9.0,.9,False))]
for x,y,r in((9.4,8.6,48),(-4.8,9.6,-150)): bench(x,y,0,r)
cart_=(17.0,-15.0)
with at(9.0,-17.0,0,24): cart(); solid(2.6,1.5)
# washing lines and flags across the street
def line_(p,q,n,drop=.5):
    p,q=V(*p),V(*q); f=lambda t:p+(q-p)*t-V(0,0,drop*4*t*(1-t)); pipe([f(t) for t in np.linspace(0,1,9)],.014,'hay',4); e=nz((q-p)*V(1,1,0))
    for i in range(n): c=f((i+.5)/n); col=[(1.3,.50,.36),(.42,.86,1.2),(1.3,1.0,.42),(.5,1.0,.70)][i%4]; a,b,d=c-e*.22,c+e*.22,c-V(0,0,.52); tri(a,d,b,'cloth',col); tri(b,d,a,'cloth',tuple(np.array(col)*.85))
line_((-3.3,GY+1.0,4.3),(3.3,GY+1.0,4.3),10,.35); line_((-10.6,-12.6,3.0),(11.5,-10.6,3.0),26,1.0); line_((-9.6,13.0,3.0),(.2,14.2,3.4),14,.6)
# --- the wall and the gate
WL=(1.12,.94,.72)
for i in range(64):
    a0,a1=2*pi*i/64,2*pi*(i+1)/64; f=lambda a:V(26.6*cos(a),1+24.8*sin(a)); p,q=f(a0),f(a1); m=(p+q)/2
    if abs(m[0])<3.6 and m[1]<0: continue
    if i in(9,10,24): continue
    L=np.linalg.norm(q-p); g=F0(*m)
    with at(m[0],m[1],g,float(np.degrees(atan2(*(q-p)[::-1])))): box((0,0,.9+.12*(i%2)),(L+.12,.6,2.6),'plaster',tv(WL,.04)); solid(L+.1,.8)
for s in(-1,1):
    with at(s*3.3,GY,F0(s*3.3,GY)): box((0,0,2.2),(1.6,1.6,5.0),'plaster',WL); box((0,0,4.78),(1.9,1.9,.28),'plaster',CLAY[2]); lathe([(.72,0),(.70,.3),(.45,.72),(0,.95)],'plaster',(0,0,4.9),14,(.44,.80,1.02)); solid(1.7,1.7); lathe([(.05,0),(.09,.05),(.11,.28),(.03,.34)],'glow',(-s*.95,-.6,2.6),6,(1.3,.9,.45))
box((0,GY,4.1+F0(0,GY)),(5.4,.8,.7),'plaster',WL); box((0,GY-.46,3.35+F0(0,GY)),(2.0,.07,.6),'plank',(1.0,.8,.6)); lathe([(.0,-.05),(.24,-.05),(.24,.05),(0,.05)],'brass',(0,GY-.5,3.35+F0(0,GY)),16,ax='y'); [beam((s*.7,GY-.46,3.6+F0(0,GY)),(s*.7,GY-.46,3.9+F0(0,GY)),.03,mat='iron') for s in(-1,1)]
for _ in range(60): a=R.uniform(0,6.28); r=R.uniform(19,45); x,y=cos(a)*r,sin(a)*r; abs(x)>4.5 and all(np.hypot(x-h[0],y-h[1])>4.6 for h in HS) and rock(x,y,F0(x,y)-.06,R.uniform(.12,.6),'rock',False)
def cactus(x,y,s):
    z=F0(x,y); g=tv((.52,.98,.46),.1); lathe([(.20,-.2),(.25,.6),(.24,1.7),(.16,2.1),(0,2.25)],'pine',(x,y,z),9,g); post(.3,x,y)
    for q,h in((1,.9),(-1,1.25)): pipe([(x,y,z+h),(x+q*.52,y,z+h+.04),(x+q*.60,y,z+h+.30),(x+q*.60,y,z+h+.95)],[.13,.14,.14,.09],'pine',7,g)
for x,y in((-24,-20),(18,-24),(29,8),(-28,14),(-9,-27),(8,-29),(30,-14),(-31,-6)): cactus(x,y,1)
def far():
    na,nr=128,18; A=np.linspace(-pi,pi,na+1); Q=np.linspace(0,1,nr+1); rr=49+(Q**1.4)*330; A_,R_=np.meshgrid(A,rr); X,Y=R_*np.sin(A_),R_*np.cos(A_); n=fbm(X,Y,.03); Z=(3.0+5*n*(1+R_/160)+3*np.sin(X*.05+Y*.03+5*n))*ss(40,90,R_)+1.0+ss(210,300,R_)*(50*fbm(X,Y,.011)+20*(np.sin(A_*3+1)>.2)*ss(.4,.55,fbm(X,Y,.02))); Z[:,-1]=Z[:,0]; P=np.stack([X,Y,Z],-1); s_=nz(V(*SUN))
    for j in range(nr):
        for i in range(na):
            q=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]; p=[P[a] for a in q]; fn=np.cross(p[1]-p[0],p[3]-p[0]); up=fn[2]>0; fn=nz(fn)*(1 if up else -1); lf=max(0,float(fn@s_)); c=[]
            for a in q: hz=np.clip((R_[a]-50)/420,0,.72); al=V(.80,.60,.38)*(.85+.3*n[a]); c.append(tuple((al*(V(.55,.60,.72)*.7+lf*V(1.2,1.02,.74)))*(1-hz)+V(.86,.84,.78)*hz))
            face(p if up else p[::-1],[(0,0)]*4,'far',c if up else c[::-1],None,True)
SUN=(-.46,-.58,.66); far()
finish('oasis',dict(sun=SUN,sun_k=4.6,sun_c=(1,.92,.74),soft=1.4,sky=(.52,.66,1.0),sky_k=.80,exp=2.5,vk=1.6,block=lambda X,Y:(np.hypot(X/25.4,(Y-1)/23.6)>1)&~((np.abs(X)<2.4)&(Y<-15)&(Y>-31)),extra=dict(mask=mask(EXT,1200,ground),ext=[EXT[0],-EXT[3],EXT[2],-EXT[1]],doors=DOORS,gate=[0,round(F0(0,-28),2),28])),ext=(-28,-33,28,28),cell=.25,samples=28,ground=(1000,1000),floor=H)
