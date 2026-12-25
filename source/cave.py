"""The crystal dungeon below the locked door: a cave with a goblin camp, a cavern full of crystals, and a round hall where a crystal floats above a stone fork. Blender axes, +Y is further in."""
from worldkit import *
CY=1.45; SEG=[((0,-3.6),(0,6),2.5),((0,5),(-.6,14),3.7),((-4,16.5),(-4,18),7.6),((4.5,18),(4.5,20.5),7.4),((3,26),(6.5,34),2.9),((6.5,34),(1,42),2.9),((-3,49),(-1,52),8.6),((4.5,53),(4.5,54),6.6),((-3,58),(-6.5,66),2.9),((-6.5,66),(0,75),3.0),((0,90),(0,91),15.2)]
def raw(X,Y):
    d=np.full(np.broadcast(X,Y).shape,-99.)
    for (ax,ay),(bx,by),r in SEG:
        ux,uy=bx-ax,by-ay; t=np.clip(((X-ax)*ux+(Y-ay)*uy)/(ux*ux+uy*uy),0,1); d=np.maximum(d,r-np.hypot(X-ax-ux*t,Y-ay-uy*t))
    return d
def Dn(X,Y):      # metres to the nearest wall, positive inside
    X,Y=np.asarray(X,float),np.asarray(Y,float); w=ss(3,9,Y); return raw(X,Y)+w*(1.5*(fbm(X+40,Y+3,.33)-.5)+.5*(fbm(X+9,Y+71,1.1)-.5))
HALL=lambda Y:ss(74,79,Y)
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); z=-1.8*ss(25,41,Y)-1.9*ss(58,75,Y); z=z+(1-HALL(Y))*ss(4,9,Y)*.22*(fbm(X+13,Y+5,.5)-.5); r=np.hypot(X,Y-101.2); return z+.22*(r<4.3)+.22*(r<3.7)
def C(X,Y): d=Dn(X,Y); return H(X,Y)+3.0+np.where(d>0,np.minimum(d,9)*(.42+.36*HALL(Y)+.22*(1-HALL(Y))*(d>3)),d*1.4)+.7*(fbm(X+5,Y+31,.6)-.5)*ss(4,9,Y)
ROCK=lambda q,c=1.:tuple(np.array((.50,.56,.74))*c*(.92+.16*q))
# floor and roof
gx=np.arange(-17,17.01,1.); gy=np.arange(-4,107.01,1.); X,Y=np.meshgrid(gx,gy); DD=Dn(X,Y); ZF,ZC=H(X,Y)-.44*(np.hypot(X,Y-101.2)<4.3)*1.,C(X,Y); q_=fbm(X,Y,.8)
for j in range(len(gy)-1):
    for i in range(len(gx)-1):
        c=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
        if max(DD[a] for a in c)<-1.1: continue
        face([(X[a],Y[a],ZF[a]) for a in c],[(X[a]/3.6,-Y[a]/3.6) for a in c],'rock',[ROCK(q_[a],1.12) for a in c],None,True)
        if gy[j]>=-3: face([(X[a],Y[a],ZC[a]) for a in c[::-1]],[(X[a]/4.5,-Y[a]/4.5) for a in c[::-1]],'rock',[ROCK(q_[a],.62) for a in c[::-1]],None,True)
# walls: along the outline, five rows of stone that lean and bulge
from skimage.measure import find_contours
fx=np.arange(-19,19.01,.25); fy=np.arange(-3.9,109,.25); A_,B_=np.meshgrid(fx,fy); ct=[c for c in find_contours(Dn(A_,B_),0.) if len(c)>60]; print('outlines',len(ct))
for c in ct:
    p=np.stack([-19+c[:,1]*.25,-3.9+c[:,0]*.25],1); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=int(s[-1]/1.15); t=np.linspace(0,s[-1],n+1); p=np.stack([np.interp(t,s,p[:,k]) for k in(0,1)],1)
    e=.05; gr=np.stack([Dn(p[:,0]+e,p[:,1])-Dn(p[:,0]-e,p[:,1]),Dn(p[:,0],p[:,1]+e)-Dn(p[:,0],p[:,1]-e)],1); gr/=np.linalg.norm(gr,axis=1)[:,None]+1e-9; zf=H(p[:,0],p[:,1]); Rw=[]
    for k,h in enumerate((-.7,.35,1.3,2.3,3.4,5.2)):
        o=[.25,.22,-.20,-.34,-.05,.9][k]+.85*(fbm(p[:,0]+3*h,p[:,1]-2*h,.9)-.5); o[p[:,1]<4]*=.3; Rw.append(np.c_[p+gr*o[:,None],zf+h])
    for i in range(n):
        for k in range(5):
            v=[Rw[k][i],Rw[k][i+1],Rw[k+1][i+1],Rw[k+1][i]]; u=[(t[i]/4.5%8,-v[0][2]/4.5),(t[i]/4.5%8+1.15/4.5,-v[1][2]/4.5),(t[i]/4.5%8+1.15/4.5,-v[2][2]/4.5),(t[i]/4.5%8,-v[3][2]/4.5)]
            m=(np.array(v[0])+v[2])/2; nn=np.cross(np.array(v[1])-v[0],np.array(v[3])-v[0]); inw=nn[:2]@gr[i]>0; tt=[ROCK(R.random(),(.80,1.0,1.0,.86,.7,.55)[kk]) for kk in(k,k,k+1,k+1)]
            if inw: face(v,u,'rock',tt,None,True)
            else: face(v[::-1],u[::-1],'rock',tt[::-1],None,True)
# the end of the stair: a dressed stone arch, so it is clear where the castle stops and the mountain starts
for y in(-2.9,2.6): [box((s*2.12,y,1.7),(.5,.6,3.4),'stone',(.62,.68,.84)) for s in(-1,1)]; box((0,y,3.35),(4.7,.62,.5),'stone',(.62,.68,.84)); [solid(.5,.6,s*2.12,y) for s in(-1,1)]
quad((-2.6,-3.4,-.5),(2.6,-3.4,-.5),(2.6,-3.4,4.2),(-2.6,-3.4,4.2),'glow',(.05,.12,.16)); quad((2.6,-3.4,-.5),(-2.6,-3.4,-.5),(-2.6,-3.4,4.2),(2.6,-3.4,4.2),'glow',(.05,.12,.16))
PT=[];FIRE=[]
def shard(x,y,z,h,r,l,c):
    n=6; a=[2*pi*i/n for i in range(n)]; P=lambda t:V(x+l[0]*t,y+l[1]*t,z-.2+h*t); b=[P(0)+V(cos(q)*r*.7,sin(q)*r*.7,0) for q in a]; m=[P(.74)+V(cos(q)*r,sin(q)*r,0) for q in a]
    for i in range(n): k=(i+1)%n; c_=tuple(np.array(c)*[1,1.16,.80][i%3]); quad(b[i],b[k],m[k],m[i],'glow',c_); tri(m[i],m[k],P(1),'glow',tuple(np.array(c_)*1.15))
BL,VI,GR=((.26,.92,1.05),(.30,.85,1.)),((.72,.42,1.20),(.62,.40,1.)),((.34,1.05,.72),(.35,1.,.62))
def cluster(x,y,k=1.,col=BL,lamp=110,n=7):
    e=.1; g=V(float(Dn(x+e,y)-Dn(x-e,y)),float(Dn(x,y+e)-Dn(x,y-e)),0); g=nz(g); z=float(H(x,y))
    for i in range(n): a=R.uniform(0,6.28); r=R.uniform(0,.62)*k; h=R.uniform(.5,1.9)*k*(1.25-r/k); shard(x+cos(a)*r,y+sin(a)*r,z,h,R.uniform(.10,.25)*k,(g[0]*h*R.uniform(-.1,.5)+cos(a)*.2,g[1]*h*R.uniform(-.1,.5)+sin(a)*.2),col[0])
    post(.72*k,x,y); PT.append(dict(p=(x+g[0]*1.1*k,y+g[1]*1.1*k,z+1.3*k),k=lamp*k,c=col[1],r=.35))
def at_wall(x,y,d=.75):      # slide a spot to where the wall is
    for _ in range(60):
        e=.1; q=float(Dn(x,y))-d
        if abs(q)<.05: break
        g=nz(V(float(Dn(x+e,y)-Dn(x-e,y)),float(Dn(x,y+e)-Dn(x,y-e)),0)); x-=g[0]*q*.5; y-=g[1]*q*.5
    return x,y
def bowl(x,y,k=170):
    z=float(H(x,y)); lathe([(.30,0),(.10,.12),(.08,.85),(.34,1.02),(.38,1.14),(.30,1.12)],'iron',(x,y,z),8,(.8,.7,.65),smooth=False); FIRE.append([round(x,2),round(z+1.07,2),round(-y,2)]); [rock(x+cos(a)*.15,y+sin(a)*.15,z+1.02,.13,'stone',False,False) for a in(0,1.6,3.1,4.7)]; PT.append(dict(p=(x,y,z+1.9),k=k,c=(1.,.55,.24),r=.25)); post(.4,x,y)
for x,y,k,c in((-9,11,.8,BL),(10,25,1.1,BL),(-10,23,.9,GR),(9,35,.8,BL),(2.5,37,.6,BL),(-12,48,1.5,VI),(-10,55,1.2,BL),(10,58,1.4,VI),(5,45,1.0,BL),(11,50,1.0,GR),(-4,41.5,.8,VI),(-9.5,63,.8,BL),(-3,69,.7,VI)): x,y=at_wall(x,y); cluster(x,y,k,c)
# big ones standing free in the cavern
for x,y,k,c in((-5.6,49.0,1.35,BL),(3.6,55.4,1.1,VI)): cluster(x,y,k,c,130,8)
# the goblins' camp: a fire, two tents out of blankets, everything they carried off
bowl(-3.4,14.6,430); bowl(-2.5,8.4,170)
def tent(x,y,rz,t):
    with at(x,y,float(H(x,y)),rz):
        for s in(-1,1): quad(*([(s*1.05,-1.1,0),(s*1.05,1.1,0),(0,1.0,1.55),(0,-1.0,1.55)] if s>0 else [(s*1.05,1.1,0),(s*1.05,-1.1,0),(0,-1.0,1.55),(0,1.0,1.55)]),'cloth',t); quad(*([(s*1.05,1.1,0),(s*1.05,-1.1,0),(0,-1.0,1.53),(0,1.0,1.53)] if s>0 else [(s*1.05,-1.1,0),(s*1.05,1.1,0),(0,1.0,1.53),(0,-1.0,1.53)]),'cloth',tuple(np.array(t)*.5))
        tri((1.05,1.1,0),(-1.05,1.1,0),(0,1.0,1.55),'cloth',tuple(np.array(t)*.8)); [beam((s*.98,y_,-.1),(-s*.12,y_*.93,1.80),.07,mat='beam') for s in(-1,1) for y_ in(-1.12,1.12)]; solid(2.0,2.3)
tent(-8.6,17.6,-80,(.86,.44,.34)); tent(-7.2,24.2,-30,(.50,.56,.42)); tent(8.2,25.4,6,(.60,.46,.62))
for x,y,s,r in((8.9,17.0,.75,10),(9.2,18.2,.6,40),(8.2,15.8,.55,70),(-9.0,14.4,.6,20)): crate(x,y,float(H(x,y)),s,r)
for x,y in((7.6,14.9),(-8.4,15.5)): barrel(x,y,float(H(x,y)))
for x,y,s in((-6.0,26.2,.8),(9.6,21.6,.9),(9.6,20.2,1.)): pot(x,y,float(H(x,y)),s,False,(.72,.60,.52))
for a in(20,140,255): x,y=-3.4+cos(radians(a))*2.2,14.6+sin(radians(a))*2.2; beam((x-.55*sin(radians(a)),y+.55*cos(radians(a)),float(H(x,y))+.17),(x+.55*sin(radians(a)),y-.55*cos(radians(a)),float(H(x,y))+.17),.30,mat='bark'); post(.5,x,y)
bowl(1.6,33.2,130); bowl(-6.6,53.6,120); bowl(-4.2,70.8,120)
# the round hall. Four pairs of broken pillars, crystals all along the wall, and at the far end the fork
Z=float(H(0,90)); T_=(.66,.74,.94)
for i,a in enumerate((28,62,118,152,208,332)):
    x,y=12.0*cos(radians(a)),90.5+12.0*sin(radians(a)); h=(5.4,2.2,6.2,2.6,1.2,1.4)[i]
    with at(x,y,Z): box((0,0,.2),(1.7,1.7,.4),'stone',T_); lathe([(.72,.4),(.60,.62),(.55,.8),(.52,h),(0,h+.12)],'stone',n=10,tint=T_,smooth=False); post(.95); [box((cos(b)*.545,sin(b)*.545,1.7),(.05,.15,.8),'glow',(.24,.86,.95),rz=float(np.degrees(b))) for b in(0,pi/2,pi,-pi/2) if h>2.6]
for a,k,c in((8,1.5,BL),(44,1.7,VI),(136,1.9,BL),(172,1.4,VI),(190,1.6,BL),(228,1.3,VI),(312,1.4,BL),(350,1.7,VI)): x,y=at_wall(14*cos(radians(a)),90.5+14*sin(radians(a)),.9); cluster(x,y,k,c,150,8)
FX,FY=0,101.2
for r,z in((4.3,.22),(3.7,.44)): lathe([(r,z-.24),(r,z),(0,z)],'stone',(FX,FY,Z),24,(.80,.88,1.08),smooth=False)
with at(FX,FY,Z+.44):
    lathe([(1.05,0),(1.0,.25),(.70,.36),(.62,.75),(.34,.95),(.27,1.15),(.24,2.0),(.34,2.1),(.34,2.25),(0,2.25)],'stone',n=10,tint=(.86,.94,1.12),smooth=False); post(1.15)
    for s in(-1,1): pipe([(0,0,2.05),(s*.55,0,2.18),(s*.98,0,2.55),(s*1.10,0,3.1),(s*1.10,0,4.9)],.21,'copper',8,(.55,.95,.90)); lathe([(.21,0),(.27,.04),(.27,.16),(0,.24)],'copper',(s*1.10,0,4.86),8,(.55,.95,.90))
    [box((cos(a)*2.4,sin(a)*2.4,.02),(.9,.10,.05),'glow',(.26,.95,1.05),rz=float(np.degrees(a))) for a in np.linspace(0,2*pi,12,endpoint=False)]
    cz=6.45
    with dyn('crystal',(0,0,cz)):      # it hangs in the air above the fork. castle.js turns it
        n=8; a=[2*pi*i/n for i in range(n)]; g=lambda r,z:[V(cos(q)*r,sin(q)*r,cz+z) for q in a]; W,U_,L_=g(.62,.18),g(.44,.80),g(.40,-.62)
        for i in range(n):
            k=(i+1)%n; c=np.array((.42,1.18,1.30))*[1.,1.28,.72,1.1][i%4]; f=lambda m:tuple(np.minimum(c*m,1.95))
            quad(L_[i],L_[k],W[k],W[i],'glow',f(.86)); quad(W[i],W[k],U_[k],U_[i],'glow',f(1.05)); tri(U_[i],U_[k],(0,0,cz+1.62),'glow',f(1.25)); tri(L_[k],L_[i],(0,0,cz-1.40),'glow',f(.66))
PT+=[dict(p=(0,FY-1.6,Z+6.2),k=1500,c=(.45,.92,1.),r=.6),dict(p=(0,88,Z+8.6),k=750,c=(.55,.62,1.),r=1.2),dict(p=(0,FY-2.6,Z+2.4),k=260,c=(.40,.95,1.),r=.4),dict(p=(0,.5,2.7),k=130,c=(.45,.80,1.),r=.5)]
for _ in range(56):
    x,y=R.uniform(-15,15),R.uniform(7,103); d=float(Dn(x,y))
    if .5<d<2.4 and np.hypot(x,y-FY)>4.8: rock(x,y,float(H(x,y))-.06,R.uniform(.07,.34),'rock',False,False) if d>1.2 else rock(x,y,float(H(x,y))-.06,R.uniform(.3,.7),'rock',False)
for _ in range(26):      # stone teeth hanging from the roof
    x,y=R.uniform(-13,13),R.uniform(12,100)
    if float(Dn(x,y))>3.2 and np.hypot(x,y-FY)>5: z=float(C(x,y))+.3; h=R.uniform(.8,2.3); lathe([(0,-h),(.10,-h*.6),(.24,-h*.22),(.46,0)],'rock',(x,y,z),6,(.42,.48,.66),smooth=False)
if os.environ.get('PLAN'):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as pl; f=pl.figure(figsize=(5,12)); pl.contourf(A_,B_,Dn(A_,B_),levels=[-9,0,.5,2,5,20]); [pl.plot(c[1],c[2],'r.') for c in COL]; pl.axis('equal'); f.savefig(os.environ['PLAN']); os._exit(0)
finish('cave',dict(sky=(.30,.42,.80),sky_k=.16,exp=1.5,smooth=1.2,vk=1.4,block=lambda X,Y:(Dn(X,Y)<.45)|(Y<-2.6),free=lambda X,Y:Dn(X,Y)>.7,point=PT,extra=dict(fires=FIRE,crystal=[FX,round(Z+.44+cz,2),-FY],hall=[0,round(Z,2),-90])),ext=(-18,-4,18,107),cell=.25,samples=40,floor=H)
