"""The strange beach, after the drawing: jungle on the left thinning into tall grass, a broad strip of sand that runs away up to the right, a ragged waterline and the sea on the right.
The camera stands still, almost on the sand, at (0.9,-2.2) looking north. Blender axes: +X is right, +Y is away from the camera."""
from worldkit import *
EXT=(-46,-16,74,74); C_=.80                                                              # C_: cosine of the slant of the strip
rag=lambda y:(fbm(np.asarray(y,float)*0+3.3,y,.42)-.5)*2.3+(fbm(np.asarray(y,float)*0+9.1,y,1.5)-.5)*.9
SX=lambda y:3.3+.44*np.maximum(np.asarray(y,float),-20)+.0085*np.maximum(np.asarray(y,float),0)**2                     # the waterline runs off to the right
D=lambda X,Y:(SX(Y)+rag(Y)-np.asarray(X,float))*C_                                       # metres inland from the water
W=10.2                                                                                   # how wide the sand is
YP=13.; D0=lambda X,Y:(SX(Y)-np.asarray(X,float))*C_                                   # the same without the ragged edge: this is what stops you
def lane(X,Y): X,Y=np.asarray(X,float),np.asarray(Y,float); return np.abs(Y-YP-.10*(X+2)-.35*np.sin(X*.55))      # metres from the middle of the path into the forest
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); d=D(X,Y); n=fbm(X,Y,.12)-.5; m=fbm(X+30,Y,.4)-.5; sea_=np.where(d<0,np.maximum(-4.2,.17*d-.004*d*d),0); land=np.where(d>0,.055*np.minimum(d,14),0)+ss(5,12,d)*(.25+.7*n)+ss(15,42,d)*(6+8*n)
    return sea_+land+m*.12*ss(.6,4,d)
def ground(X,Y):
    d=D(X,Y); n=fbm(X,Y,.8)-.5; k=fbm(X,Y,.25)-.5; p=ss(1.0+n*.8,2.0+n*.8,lane(X,Y)); return ss(1.7+n*1.1,.6+n*.9,d)*.95,ss(W-1.6,W+2.2,d+n*3.4+k*3)*np.maximum(p,ss(27,31,d)),0*X
F0=lambda x,y:float(H(x,y)); xd=lambda d,y:float(SX(y)+rag(V(y))[0])-d/C_                  # x of the point d metres inland
def palm(x,y,z,s=1.,lean=None,far=False):
    a=R.uniform(0,2*pi) if lean is None else lean; L=R.uniform(.6,1.9); h=R.uniform(4.4,6.2)
    with at(x,y,z,0,s):
        q=lambda t:V(cos(a)*L*t**1.8,sin(a)*L*t**1.8,h*t); ks=np.linspace(0,1,5 if far else 9); pipe([q(k)-(V(0,0,.3) if k==0 else 0) for k in ks],[.26-.13*k+(.10 if k==0 else 0) for k in ks],'bark',5 if far else 7,(1.25,1.12,.95)); c=q(1)
        if not far: [blob(tuple(c+V(cos(b)*.17,sin(b)*.17,-.16)),(.11,.11,.13),'bark',1,.05,(.9,.62,.42)) for b in(0,2.1,4.2)]
        nf=7 if far else 11
        for i in range(nf):
            b=2*pi*i/nf+R.uniform(-.2,.2); up_=R.uniform(.35,1.05); r=R.uniform(2.1,2.8); o=V(cos(b),sin(b),0); w=V(-sin(b),cos(b),0); N=5 if far else 9; sp=[c+o*r*(1-(1-t)**1.35)+V(0,0,up_*sin(t*2.2)-1.75*t**2.3) for t in np.linspace(0,1,N+1)]; t_=tv((1.02,1.34,.62),.12)
            for k in range(N):
                t=(k+.5)/N; wd=.62*sin(pi*(.16+.80*t))**.8; f=nz(sp[k+1]-sp[k])
                for sd in(-1,1):
                    tip=(sp[k]+sp[k+1])/2+w*sd*wd+f*.34-V(0,0,.26+.10*t); p=[sp[k],sp[k+1],tip]; p=p if sd<0 else p[::-1]; nn=[tuple(nz(V(0,0,1)+o*.35+w*sd*.35))]*3; uv=[(0,t),(0,t+.1),(.4,t)]
                    face(p,uv,'leaf',t_,('n',nn,c,1.5),True); face(p[::-1],uv[::-1],'leaf',tuple(np.array(t_)*.72),('n',[tuple(-V(*q_)*.4+V(0,0,.3)) for q_ in nn],c,1.5),True)
        post(.24)
terrain(EXT,1.0,H)
def sea():
    inside=lambda x,y:EXT[0]<=x<=EXT[2] and EXT[1]<=y<=EXT[3]; xs=np.arange(-6,74.1,1.); ys=np.arange(-16,74.1,1.); X,Y=np.meshgrid(xs,ys); Q=np.clip(-H(X,Y)+.4,0,4)/4; T=lambda q:(float(q),0,0)
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            c=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
            if max(Q[a] for a in c)>.012: face([(xs[a[1]],ys[a[0]],0) for a in c],[(0,0)]*4,'sea',[T(Q[a]) for a in c])
    I=[(-6,-16),(74,-16),(74,74),(20,74)]; O=[(-200,-500),(500,-500),(500,500),(150,500)]
    for a,b,c,d in zip(I,I[1:],O,O[1:]):
        for i in range(8):
            for k in range(6): L=lambda p,q,t:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t); f=lambda s,t:(*L(L(a,b,s),L(c,d,s),t**1.7),0); face([f(i/8,k/6),f(i/8,(k+1)/6),f((i+1)/8,(k+1)/6),f((i+1)/8,k/6)],[(0,0)]*4,'sea',(1.,0,0))
sea()
# --- the green side: palms that lean out over the sand, tall grass at their feet, jungle behind
pl=[]
for d,y,l,s in((12.4,7.5,-.2,1.05),(13.6,16.6,.1,1.15),(13.0,9.6,-.3,1.0),(12.2,24.,-.1,1.15),(11.6,33.,-.2,1.05),(14.6,8.6,.3,1.2)): x=xd(d,y); palm(x,y,F0(x,y)-.1,s,l); pl.append((x,y))
for _ in range(16000):
    x,y=R.uniform(-44,46),R.uniform(1,72); d=float(D(V(x),V(y))[0])
    if d<14.2 or d>44 or any((x-a)**2+(y-b)**2<(1.9+.05*max(0,d-14))**2 for a,b in pl) or(d<30 and lane(x,y)<2.6): continue
    pl.append((x,y)); far_=d>21 or y>34
    if R.random()<.60: palm(x,y,F0(x,y)-.1,R.uniform(.8,1.3),None if R.random()<.5 else R.uniform(-.7,.7),far_)
    else: tree(x,y,F0(x,y)-.1,R.uniform(1.1,1.8),True,(.80,1.05,.72))
    if len(pl)>175: break
for _ in range(2600):
    x,y=R.uniform(-22,34),R.uniform(1.5,46); d=float(D(V(x),V(y))[0])
    if 12.8<d<17.5 and lane(x,y)>2.5 and R.random()<.40: bush(x,y,F0(x,y)-.1,R.uniform(.9,1.8),'leaf',(.86,1.15,.66))
def blades(x,y,z,s,t):
    for _ in range(9):
        a=R.uniform(0,2*pi); o=V(x+cos(a)*.16*s,y+sin(a)*.16*s,z-.05); h=R.uniform(.55,1.)*s; b=V(R.uniform(.12,.42)*s,R.uniform(-.16,.16)*s,0); w=V(-sin(a),cos(a),0)*.028*s; k=tv(t,.18); m=o+b*.30+V(0,0,h*.62); e=o+b+V(0,0,h)
        for q in([o-w,o+w,m+w*.8],[o-w,m+w*.8,m-w*.8],[m-w*.8,m+w*.8,e]):
            for f in(q,q[::-1]): face(f,[(0,0),(.05,0),(.05,.1)],'leaf',k,('n',[(0,-.2,1)]*3,V(x,y,z),1),True)
n_=0
for _ in range(9000):
    y=1.6+44*R.random()**1.5; d=R.uniform(7.2,14.5); x=xd(d,y)
    if x<-24 or R.random()>ss(7.0,12.5,d)*1.0 or float(D0(V(x),V(y))[0])<10.7 or lane(x,y)<1.75: continue
    n_+=1; (blades if y<17 else tuft)(x,y,F0(x,y),R.uniform(.5,1.15)*(1 if y<17 else .9),(1.22,1.42,.62) if y<17 else (1.05,1.1,.6))
    if n_>620: break
# --- a ragged line of stones where the sand meets the water
for _ in range(120):
    y=-3+52*R.random()**1.3; d=R.normal(.15,.42); x=xd(d,y); k=R.uniform(.05,.16)*(1.7 if R.random()<.12 else 1)
    if y<1 and x<2.6: continue
    rock(x,y,F0(x,y)-.05,k,'rock',False,k>.3)
for d,y,k in((-3.4,8.5,.9),(-4.6,9.6,.55),(-5.5,17.,1.3),(-7.,18.6,.7),(-3.6,27.,1.0)): x=xd(d,y); rock(x,y,F0(x,y)-.1,k,'rock')
# big stones across the strip further on: the way out is the path through the trees
for k in range(13): d=-2.6+k*1.05; y=23.3+.9*sin(k*1.7); x=float(SX(y))-d/C_; rock(x,y,F0(x,y)-.25,R.uniform(1.0,1.6),'rock')
def log(x,y,r,L,w=.17):
    with at(x,y,F0(x,y),r): pipe([(-L/2,0,.10),(-L/4,.05,.16),(L/4,-.05,.15),(L/2,.03,.24)],[w*.7,w,w*.95,w*.5],'bark',8,(1.7,1.62,1.5)); pipe([(L*.15,0,.2),(L*.24,.25,.5),(L*.27,.34,.78)],[.07,.05,.025],'bark',5,(1.7,1.62,1.5)); solid(L,w*2)
log(xd(6.6,11.5),11.5,34,2.7); log(xd(2.6,21.),21.,-20,2.0,.13)
cx,cy=xd(3.6,9.4),9.4; crate(cx,cy,F0(cx,cy)-.14,.62,24); barrel(cx+.95,cy+1.1,F0(cx+.95,cy+1.1)-.2,.8); [box((cx+a,cy+b,F0(cx+a,cy+b)+.03),(l,.15,.04),'plank',(1.25,1.2,1.1),rz=r) for a,b,l,r in((-1.0,-.5,.9,30),(.5,-1.1,.7,-14),(-.5,1.2,.8,70))]
def star(x,y,r,t):
    z=F0(x,y)+.015; a=[(x+cos(b+r)*(.17 if k%2==0 else .065),y+sin(b+r)*(.17 if k%2==0 else .065),z) for k,b in enumerate(np.arange(10)*pi/5)]
    for k in range(10): tri(a[k],a[(k+1)%10],(x,y,z+.055),'plaster',t)
star(xd(2.4,3.6),3.6,.4,(1.5,.62,.36)); star(xd(4.4,14.),14.,1.2,(1.4,.55,.55))
for _ in range(90):
    y=.6+34*R.random()**1.6; d=R.uniform(.9,6); x=xd(d,y); lathe([(.05,0),(.045,.025),(0,.04)],'plaster',(x,y,F0(x,y)),6,tv([(1.2,1.05,.98),(1.25,.95,.85),(1.1,1.1,1.15)][R.integers(3)]))
for _ in range(50): y=.4+34*R.random()**1.6; d=R.uniform(1.5,10); x=xd(d,y); rock(x,y,F0(x,y)-.04,R.uniform(.05,.13),'rock',False,False)
def far():
    s_=nz(V(*SUN))
    def mound(cx,cy,rx,ry,h,seed,na=40,nr=14,base=-3):
        A=np.linspace(0,2*pi,na+1); Q=np.linspace(0,1,nr+1); A_,Q_=np.meshgrid(A,Q); X,Y=cx+cos_(A_)*rx*Q_,cy+sin_(A_)*ry*Q_; rd=1-np.abs(2*fbm(X+seed,Y-seed,3.2/rx)-1); n=fbm(X+seed,Y,7./rx); Z=base+h*(np.clip(1-Q_**1.5,0,1)**1.25)*(.55+.40*rd+.30*n); Z[:,-1]=Z[:,0]; P=np.stack([X,Y,Z],-1); d=np.hypot(cx,cy)
        hz=np.clip((d-60)/420,0,.68)
        for j in range(nr):
            for i in range(na):
                p=[P[a] for a in((j,i),(j+1,i),(j+1,i+1),(j,i+1))]; f=np.cross(p[2]-p[0],p[3]-p[1]); f=nz(f)*(1 if f[2]>=0 else -1); lf=max(0,float(f@s_)); rk=ss(.62,.42,f[2]); al=V(.13,.30,.12)*(1-rk)+V(.36,.34,.33)*rk; al=al*(.75+.5*float(n[j,i])); c=al*(V(.55,.70,.95)*.8+lf*V(1.3,1.18,.98)*1.25)*(1-hz)+V(.62,.80,.90)*hz
                up=np.cross(p[1]-p[0],p[2]-p[0])[2]>0; face(p if up else p[::-1],[(0,0)]*4,'far',tuple(c),None,True)
    cos_,sin_=np.cos,np.sin
    mound(-95,175,150,120,70,3,56,18); mound(95,265,130,60,46,9,48,14); mound(300,250,70,40,34,21); mound(390,150,44,28,18,25); mound(255,400,60,30,26,33)
SUN=(.42,-.58,.70); far()
wp=lambda x,y:[round(float(x),2),round(F0(x,y),2),round(-float(y),2)]
finish('beach',dict(sun=SUN,sun_k=4.4,sun_c=(1,.93,.82),soft=1.2,sky=(.50,.70,1.0),sky_k=.95,exp=2.75,vk=1.75,block=lambda X,Y:(H(X,Y)<-.34)|((D0(X,Y)>10.1)&~((lane(X,Y)<1.35)&(D0(X,Y)<19)))|(Y<1.2)|(Y>22.4),extra=dict(mask=mask(EXT,1024,ground),ext=[EXT[0],-EXT[3],EXT[2],-EXT[1]],wake=wp(.2,5.2),line=[[y,round(float(SX(y)),2)] for y in range(0,44,4)],w=W,c=C_)),ext=(-24,-4,44,44),cell=.25,samples=40,ground=(1380,1035),floor=H)
