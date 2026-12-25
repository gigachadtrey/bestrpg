"""The forest between the beach and the open country: a winding path under big trees, and a glade halfway where something waits.
Blender axes: the path comes in from the beach at y=0 and leaves for the fields at y=47."""
from worldkit import *
EXT=(-44,-22,40,70); GY=24.
PX=lambda y:2.6*np.sin(np.asarray(y,float)*.135)+.5*np.sin(np.asarray(y,float)*.31); GX=float(PX(GY))
def glade(X,Y): return np.hypot((np.asarray(X,float)-GX+3.6)/1.9,(np.asarray(Y,float)-GY))      # an oval opening, longer towards the west
def off(X,Y): return np.abs(np.asarray(X,float)-PX(Y))
# both ends of the path open up: the beach behind you, the fields ahead. (x, y, direction), then metres along and across that line of sight
ENDS=[(float(PX(0)),0.,V(-.42,-1,0)),(float(PX(47)),47.,V(.27,1,0))]
def along(k,X,Y): x,y,d=ENDS[k]; d=d/np.hypot(d[0],d[1]); X,Y=np.asarray(X,float)-x,np.asarray(Y,float)-y; return X*d[0]+Y*d[1],X*d[1]-Y*d[0]
def gap(X,Y,m=0.):
    o=0.
    for k in(0,1): u,v=along(k,X,Y); o=np.maximum(o,ss(3.5+.50*np.maximum(u,0)+m+2.5,3.5+.50*np.maximum(u,0)+m,np.abs(v))*(u>1.5))
    return o
def H(X,Y):
    h=H0(X,Y); g=gap(X,Y); u=np.maximum(along(0,X,Y)[0],along(1,X,Y)[0]); return h*(1-g*ss(2,7,u))-g*(ss(4,12,u)*1.5+ss(11.5,15,u)*5)
def H0(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); p=np.minimum(off(X,Y),np.maximum(0,glade(X,Y)-5.2)); n=fbm(X,Y,.10)-.5; m=fbm(X+30,Y,.45)-.5; return ss(2.2,11,p)*(.55+2.6*n+1.2*ss(6,26,p))+m*.13*ss(1.2,3,p)-.05*ss(1.3,.3,off(X,Y))
def ground(X,Y):
    n=fbm(X,Y,.9)-.5; k=fbm(X+40,Y,.28)-.5; p=off(X,Y); g=glade(X,Y); path=ss(1.35+n*.9,.60+n*.7,p)*(.95-.35*ss(5.2,2.5,g)); moss=ss(.05,.22,k+n*.4)*ss(1.6,3.,p)*.8; return np.maximum(path,ss(.62,.76,fbm(X+3,Y,.33))*ss(4.8,3,g)*.6),moss,0*X
F0=lambda x,y:float(H(x,y)); terrain(EXT,.95,H)
def big(x,y,s,far):
    """an old broad tree: roots, a thick leaning trunk, a high crown that closes over the path"""
    z=F0(x,y)-.1
    with at(x,y,z,R.uniform(0,360),s):
        h=R.uniform(3.6,4.8); lx,ly=R.uniform(-.5,.5,2); t=tv((.80,.86,.74),.10); q=lambda k:V(lx*k**1.5,ly*k**1.5,h*k); ks=(0,.10,.35,.7,1); pipe([tuple(q(k)-(V(0,0,.4) if k==0 else 0)) for k in ks],[.52,.36,.28,.23,.17],'bark',6 if far else 9,t)
        if not far:
            for a in np.arange(5)*2*pi/5+R.uniform(0,2): r=R.uniform(.75,1.15); pipe([(cos(a)*.18,sin(a)*.18,.48),(cos(a)*.5,sin(a)*.5,.16),(cos(a)*r,sin(a)*r,-.10)],[.17,.13,.05],'bark',5,t)
            for a in R.uniform(0,6.28,3): c=q(.72); pipe([tuple(c),tuple(c+V(cos(a)*.8,sin(a)*.8,.55)),tuple(c+V(cos(a)*1.5,sin(a)*1.5,.85))],[.14,.09,.05],'bark',5,t)
        T_=tv((.72,.98,.62),.16); top=q(1)
        for i in range(3 if far else 6):
            a=i*2.4+R.uniform(0,1); r=R.uniform(.9,1.6)*(i>0); c=top+V(cos(a)*r,sin(a)*r,R.uniform(.1,1.0)); w=R.uniform(1.15,1.6); p=blob(tuple(c),(w,w,w*.74),'leaf',2 if not far and i<2 else 1,.28,T_)
            for g in p[R.permutation(len(p))[:0 if far else 17]]:
                d=nz(g-c); d2=nz(d+R.normal(size=3)*.5); a_=nz(np.cross(d2,V(0,0,1)+.1*R.normal(size=3))); b=np.cross(a_,d2); w_=R.uniform(.34,.58); face([g-a_*w_-b*w_,g+a_*w_-b*w_,g+a_*w_+b*w_,g-a_*w_+b*w_],[(0,1),(1,1),(1,0),(0,0)],'leafc',T_,('n',[d]*4,top,1.6),True)
        post(.44)
def fern(x,y,s):
    z=F0(x,y); t=tv((.78,1.15,.55),.18); n=R.integers(6,9); o=R.uniform(0,6)
    for i in range(n):
        a=o+2*pi*i/n+R.uniform(-.2,.2); d=V(cos(a),sin(a),0); e=V(-sin(a),cos(a),0); L=R.uniform(.7,1.)*s; P=[V(x,y,z)+d*L*u+V(0,0,L*(1.05*u-1.0*u*u)) for u in(0,.35,.7,1)]
        for k,(p,q) in enumerate(zip(P,P[1:])):
            w0,w1=(.05,.17,.12,.0)[k]*s,(.05,.17,.12,.0)[k+1]*s; f=[p-e*w0,p+e*w0,q+e*w1,q-e*w1]; f=f if w1 else f[:3]
            for g in(f,f[::-1]): face(g,[(0,0),(.1,0),(.1,.1),(0,.1)][:len(g)],'leaf',t,('n',[(d[0]*.3,d[1]*.3,1)]*len(g),V(x,y,z),1),True)
pl=[]
for _ in range(20000):
    x,y=R.uniform(-42,38),R.uniform(-20,68); p=float(off(x,y)); g=float(glade(x,y))
    if gap(x,y,.6)>.02 or p<3.3 or g<7.0 or any((x-a)**2+(y-b)**2<(2.7+.05*max(0,p-8))**2 for a,b in pl): continue
    if -22<x-GX<-4 and abs(y-GY)<5.8+.25*(-4-(x-GX)): continue                                             # the camera of the fight looks in from here
    pl.append((x,y)); big(x,y,R.uniform(1.0,1.55),p>7.5 and g>9.5)
    if len(pl)>230: break
print('trees',len(pl))
for _ in range(900):
    x,y=R.uniform(-20,20),R.uniform(-8,56); p=float(off(x,y)); g=float(glade(x,y))
    if p>2.9 and g>6.0 and p<13:
        if R.random()<.26: bush(x,y,F0(x,y)-.12,R.uniform(.7,1.4),'leaf',(.70,1.0,.55))
        elif R.random()<.55 and p<8: fern(x,y,R.uniform(.7,1.3))
for _ in range(1500):
    x,y=R.uniform(-20,20),R.uniform(-8,56); p=float(off(x,y))
    if p>1.2 and p<9 and R.random()<.5: tuft(x,y,F0(x,y),R.uniform(.25,.55),(.80,.95,.62))
for _ in range(46):
    y=R.uniform(-4,52); s=R.choice([-1,1]); x=float(PX(y))+s*R.uniform(2.9,6); rock(x,y,F0(x,y)-.1,R.uniform(.2,.75),'rock',False) if float(glade(x,y))>6.2 else None
def toad(x,y,s,c):
    z=F0(x,y)-.03; lathe([(.045*s,0),(.035*s,.10*s),(.04*s,.16*s)],'plaster',(x,y,z),6,(1.1,1.05,.92)); lathe([(.15*s,.12*s),(.16*s,.16*s),(.10*s,.23*s),(0,.26*s)],'glow',(x,y,z),8,c)
for _ in range(34):
    y=R.uniform(2,46); x=float(PX(y))+R.choice([-1,1])*R.uniform(2.9,4.6)
    if float(glade(x,y))>5.9: [toad(x+R.uniform(-.3,.3),y+R.uniform(-.3,.3),R.uniform(.7,1.5),(.16,.55,.62)) for _ in range(3)]
def log(x,y,r,L,w):
    with at(x,y,F0(x,y),r): pipe([(-L/2,0,.10),(-L/4,.05,.22),(L/4,-.05,.24),(L/2,.03,.20)],[w*.9,w,w*.95,w*.8],'bark',9,(.8,.86,.74)); pipe([(L*.1,0,.3),(L*.17,.3,.7),(L*.2,.42,1.05)],[.09,.06,.02],'bark',5,(.8,.86,.74)); solid(L,w*2)
log(float(PX(11))+4.0,11,62,3.2,.30); log(GX+3.2,GY+5.6,-24,2.8,.26); log(float(PX(38))-3.9,38,80,3.0,.28)
def bl(X,Y): return ((off(X,Y)>2.45)&(glade(X,Y)>5.2))|(Y<-1.5)|(Y>48.5)
def vista(k,zf,cf,n=34,m=44):
    x,y,d=ENDS[k]; d=d/np.hypot(d[0],d[1]); e=V(d[1],-d[0],0); U=10.5+300*np.linspace(0,1,n+1)**2.6; P=[[None]*(m+1) for _ in U]
    for i,u in enumerate(U):
        for j,t in enumerate(np.linspace(-1,1,m+1)): v=t*(14+1.05*u); q=V(x,y,0)+d*u+e*v; P[i][j]=(V(q[0],q[1],zf(u,v)),u,v)
    for i in range(n):
        for j in range(m):
            q=[P[a][b] for a,b in((i,j),(i,j+1),(i+1,j+1),(i+1,j))]; u=np.mean([w[1] for w in q]); v=np.mean([w[2] for w in q]); f=[w[0] for w in q]; up=np.cross(f[1]-f[0],f[2]-f[0]); up=nz(up)*(1 if up[2]>0 else -1); f=f if np.cross(f[1]-f[0],f[2]-f[0])[2]>0 else f[::-1]
            face(f,[(0,0)]*4,'far',tuple(cf(u,v,up)),None,True)
    return lambda u,v:V(x,y,0)+d*u+e*v+V(0,0,zf(u,v))
HAZE=V(.47,.66,.62)
def sea(u,v,up):
    s_=V(.80,.66,.42)*(.9+.25*float(fbm(u*.3,v*.3,1.))); w=u+1.6*np.sin(v*.21)+.9*np.sin(v*.5+1); c=s_ if w<17 else V(.55,.47,.32) if w<18.6 else V(.86,.95,.93) if w<20.4 else V(.16,.62,.62)*(1-ss(20,55,w))+V(.05,.30,.52)*ss(20,55,w)
    return c*(1-ss(50,310,u)*.72)+HAZE*ss(50,310,u)*.72
vista(0,lambda u,v:-1.55-.055*min(u-10.5,10)-.004*max(0,min(u-20,40)),sea,38,40)
hill=lambda u,v:-1.5-1.2*float(ss(10,34,u))+float(ss(22,150,u))*(9*float(fbm(u*.6+7,v*.6,.035))-3.4)+float(ss(150,300,u))*(62*float(fbm(u+90,v,.012))-12)
def land(u,v,up):
    n=float(fbm(u,v,.09)); path=abs(v-3.2*np.sin(u*.06)-.10*u+.6)<1.0+.012*u and u<95; c=V(.60,.47,.28) if path else V(.30,.50,.13)*(1-n)+V(.62,.62,.20)*n; c=c*(.62+.62*max(0,float(up@nz(V(-.42,.38,.82))))); hz=float(ss(40,300,u))*.80; return c*(1-hz)+V(.50,.68,.72)*hz
at_=vista(1,hill,land,44,54)
for _ in range(150):      # far trees, and the old castle on its hill
    u=R.uniform(26,170); v=R.uniform(-1,1)*(8+.8*u)
    if abs(v-3.2*np.sin(u*.06)-.10*u)<4+.05*u: continue
    p=at_(u,v); w=R.uniform(1.1,1.9)*(1+u*.003); hz=float(ss(30,260,u))*.75; f=lambda c:tuple(V(*c)*(1-hz)+V(.50,.68,.72)*hz); blob(tuple(p+V(0,0,w*.9)),(w,w,w*.95),'far',1,.25,f((.10,.24,.07))); blob(tuple(p+V(-.25*w,.1*w,w*1.35)),(w*.8,w*.8,w*.72),'far',1,.25,f((.24,.44,.11)))
c_=at_(150,34)
for dx,dy,w,h in((0,0,9,9),(-7,1,3.6,17),(7,-1,3.6,14),(1,3,4.2,21),(-13,2,6,5),(13,1,6,5)):
    with at(c_[0]+dx,c_[1]+dy,c_[2]-2,0): box((0,0,h/2),(w,w*.8,h),'far',(.40,.46,.55)); lathe([(w*.62,h),(0,h+w*.9)],'far',(0,0,0),6,(.33,.38,.52)) if w<5 else None
finish('forest',dict(sun=(-.42,.38,.82),sun_k=4.6,sun_c=(1,.95,.74),soft=2.,sky=(.42,.62,.60),sky_k=.62,exp=1.75,vk=1.35,block=bl,extra=dict(mask=mask(EXT,1024,ground),ext=[EXT[0],-EXT[3],EXT[2],-EXT[1]],glade=[round(GX,2),round(F0(GX,GY),2),-GY],south=[round(float(PX(0)),2),0],north=[round(float(PX(47)),2),-47])),ext=(-16,-4,14,51),cell=.25,samples=30,ground=(1000,1090),floor=H)
