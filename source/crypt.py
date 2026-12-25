"""The way in below the mountain: a passage, a short stair down, and a tall hall with four pairs of pillars. At the far end is a door as high as a house, and it is locked. Blender axes, +Y is further in."""
from worldkit import *
ST=(.80,.86,1.0); DK=(.56,.62,.78); FZ=-1.6; HW=6.2; Y0,Y1=7.0,27.0; HT=6.6; PW=1.75; PH=4.3
def H(X,Y): X,Y=np.asarray(X,float),np.asarray(Y,float); return np.where(Y<3,0.,np.where(Y<6.2,-.2*np.ceil((Y-3)/.4),FZ))+.45*((Y>23.2)&(np.abs(X)<4.2))+0.*X
def wall(a,b,z0,z1,t=ST,mat='stone',div=2.2):
    n=max(1,int(np.ceil((z1-z0)/2.4)))
    for i in range(n): p,q=z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n; quad((*a,p),(*b,p),(*b,q),(*a,q),mat,tuple(np.array(t)*(.86+.14*(1-i/n))),div=div)
def flat(x0,y0,x1,y1,z,t=(.86,.90,1.0),mat='cobble',up=True):
    for i in range(max(1,int((x1-x0)/2.2))):
        n=max(1,int((x1-x0)/2.2)); m=max(1,int((y1-y0)/2.2))
        for j in range(m): a,b,c,d=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n,y0+(y1-y0)*j/m,y0+(y1-y0)*(j+1)/m; quad(*([(a,c,z),(b,c,z),(b,d,z),(a,d,z)] if up else [(a,d,z),(b,d,z),(b,c,z),(a,c,z)]),mat,t)
# --- the passage. Its near end is open: the real mountain stands behind it (castle.js puts it there)
flat(-PW,-3,PW,3,0); flat(-PW,-3,PW,7,PH,DK,'stone',False); wall((-PW,-3),(-PW,7),-1.7,PH); wall((PW,7),(PW,-3),-1.7,PH)
for k in range(8): box((0,3.2+.4*k,-.2*k-.2-.10),(2*PW,.42,.24),'stone',tv((.92,.96,1.04),.05))
flat(-PW,6.2,PW,7.0,FZ)
for y in(-1.4,1.2): [box((s*(PW-.12),y,PH/2),(.34,.5,PH),'stone',ST) for s in(-1,1)]; box((0,y,PH-.2),(2*PW,.5,.42),'stone',ST)
# --- the hall
flat(-HW,Y0,HW,Y1,FZ); flat(-HW,Y0,HW,Y1,HT,(.36,.40,.54),'stone',False); wall((-HW,Y0),(-HW,Y1),FZ,HT); wall((HW,Y1),(HW,Y0),FZ,HT)
wall((-PW,Y0),(-HW,Y0),FZ,HT); wall((HW,Y0),(PW,Y0),FZ,HT); wall((PW,Y0),(-PW,Y0),PH,HT); DW,DH=2.3,5.5
wall((-HW,Y1),(-DW,Y1),FZ,HT); wall((DW,Y1),(HW,Y1),FZ,HT); wall((-DW,Y1),(DW,Y1),DH+.1,HT); box((0,25.1,FZ+.225),(8.4,3.8,.45),'stone',(.95,.98,1.05)); box((0,23.0,FZ+.11),(8.4,.4,.22),'stone',(.95,.98,1.05))
[box((s*(HW-.08),(Y0+Y1)/2,z),(.20,Y1-Y0,.34),'stone',DK) for s in(-1,1) for z in(FZ+.2,3.9)]
PY=[10.2,14.0,17.8,21.6]
for i,y in enumerate(PY):
    for s in(-1,1):
        br=(i,s) in((1,1),(2,-1)); h=HT-FZ if not br else 2.4+.8*i%2+.6
        with at(s*3.6,y,FZ):
            box((0,0,.18),(1.35,1.35,.36),'stone',(.95,.98,1.06)); lathe([(.60,.36),(.52,.55),(.46,.7),(.44,h-(.9 if not br else 0))]+([(.50,h-.8),(.66,h-.42)] if not br else [(0,h+.06)]),'stone',n=12,tint=ST,smooth=False); post(.74)
            if not br: box((0,0,h-.21),(1.5,1.5,.42),'stone',DK); [box((cos(a)*.455,sin(a)*.455,2.0),(.05,.16,.5),'glow',(.24,.86,.95),rz=float(np.degrees(a))) for a in(0,pi/2,pi,-pi/2)]
            else: [rock(R.uniform(-1.3,1.3),R.uniform(-1.4,1.4),-.05,R.uniform(.16,.46),'stone') for _ in range(7)]
with at(-1.6,18.6,FZ+.36,62): lathe([(0,0),(.44,0),(.44,2.2),(0,2.2)],'stone',n=12,tint=ST,smooth=False,ax='x'); solid(2.3,.95,1.1,0)      # a fallen drum
# niches in the side walls: tall forks of stone, like the one in the fountain at home
def fork(x,y,rz,k=1.):
    with at(x,y,FZ,rz,k):
        box((0,0,.25),(1.5,1.2,.5),'stone',DK); lathe([(.20,.5),(.15,.8),(.15,2.0)],'copper',n=9,tint=(.55,.95,.85)); pipe([(0,0,1.9),(.42,0,2.15),(.44,0,2.6),(.44,0,3.9)],.12,'copper',8,(.55,.95,.85)); pipe([(0,0,1.9),(-.42,0,2.15),(-.44,0,2.6),(-.44,0,3.9)],.12,'copper',8,(.55,.95,.85)); lathe([(0,0),(.16,.3),(.12,.7),(0,1.0)],'glow',(0,0,2.55),6,(.34,1.05,1.1),smooth=False); post(.9)
for y in(12.1,19.7): fork(-5.2,y,90); fork(5.2,y,-90)
# crystals pushing up through the floor and out of the walls
PT=[]
def shard(x,y,z,h,r,l,c): 
    n=6; a=[2*pi*i/n for i in range(n)]; P=lambda t:V(x+l[0]*t,y+l[1]*t,z-.2+h*t); b=[P(0)+V(cos(q)*r*.7,sin(q)*r*.7,0) for q in a]; m=[P(.74)+V(cos(q)*r,sin(q)*r,0) for q in a]
    for i in range(n): k=(i+1)%n; c_=tuple(np.array(c)*[1,1.16,.80][i%3]); quad(b[i],b[k],m[k],m[i],'glow',c_); tri(m[i],m[k],P(1),'glow',tuple(np.array(c_)*1.15))
for x,y,k in((-5.5,8.2,1.),(5.4,16.0,1.25),(-5.4,24.6,1.15),(5.3,25.4,.85),(5.5,9.0,.6)):
    s=-np.sign(x)
    for _ in range(6): shard(x+R.uniform(-.5,.5),y+R.uniform(-.6,.6),FZ,R.uniform(.5,1.7)*k,R.uniform(.10,.24)*k,(R.uniform(-.1,.55)*s,R.uniform(-.3,.3)),(.30,.98,1.05))
    PT.append(dict(p=(x+s*.9,y,FZ+1.2),k=95*k,c=(.30,.90,1.0),r=.3)); post(.8*k,x,y)
# bowls of blue fire. The flames themselves move: area.js draws them
FIRE=[]
for x,y in((-2.6,24.4),(2.6,24.4),(-1.3,8.0),(1.3,8.0)):
    z=FZ+(.45 if y>23 else 0); lathe([(.30,0),(.10,.12),(.08,.95),(.34,1.12),(.38,1.24),(.30,1.22)],'iron',(x,y,z),9,(.9,.9,1.),smooth=False)
    FIRE.append([x,round(z+1.17,2),-y]); [rock(x+cos(a)*.15,y+sin(a)*.15,z+1.12,.13,'stone',False,False) for a in(0,1.6,3.1,4.7)]
    PT.append(dict(p=(x,y-.05,z+1.9),k=130,c=(.40,.70,1.0),r=.25)); post(.36,x,y)
PT+=[dict(p=(0,-2.4,2.6),k=230,c=(1.,.95,.84),r=.6)]
# --- the great door: two leaves of dark wood and iron, a crown over a crystal, and one keyhole
for s in(-1,1): box((s*(DW+.32),Y1-.25,FZ+(DH-FZ)/2+.2),(.66,.8,DH-FZ+.4),'stone',(.92,.96,1.06))
box((0,Y1-.25,DH+.42),(2*DW+1.7,.85,.72),'stone',(.92,.96,1.06)); z0=FZ+.45; LH=DH-z0
for s,n in((-1,'ldoor'),(1,'rdoor')):
    with dyn(n,(s*DW,Y1-.02,z0)):
        box((s*DW/2,Y1-.05,z0+LH/2),(DW-.015,.22,LH),'plank',(.46,.38,.40)); [box((s*DW/2,Y1-.19,z0+LH*q),(DW-.05,.07,.26),'iron',(.85,.85,.95)) for q in(.10,.36,.64,.90)]; [box((s*(DW-.14 if q else .10),Y1-.19,z0+LH/2),(.18,.06,LH-.1),'iron',(.75,.75,.85)) for q in(0,1)]
        [box((s*x,Y1-.24,z0+LH*q),(.09,.07,.09),'brass') for x in(.5,1.0,1.5) for q in(.10,.36,.64,.90)]
        w=[(0,.95),(.55,1.55),(.55,.95),(1.0,1.7),(1.0,.55)]; pts=[(0,z0+LH*.5+1.45),(.32,z0+LH*.5+.85),(.72,z0+LH*.5+1.35),(.72,z0+LH*.5+.45),(0,z0+LH*.5+.45)]
        [beam((s*(a[0]+.02),Y1-.23,a[1]),(s*(b[0]+.02),Y1-.23,b[1]),.10,.06,'brass') for a,b in zip(pts,pts[1:])]
        lathe([(.17,-.05),(.17,.05)],'brass',(s*.42,Y1-.25,z0+1.25),12,ax='y')
        if s>0: box((.10,Y1-.27,z0+1.55),(.40,.07,.62),'brass'); box((.10,Y1-.315,z0+1.62),(.10,.03,.13),'iron',(.08,.08,.10)); box((.10,Y1-.315,z0+1.48),(.05,.03,.20),'iron',(.08,.08,.10))
        else: pass
solid(2*DW,.5,0,Y1)
# behind it: a stair into a blue light
N_=13
for i in range(N_):
    t=i/N_; y=Y1+.3+.85*i; f=z0-.40*(i+1); c=tuple(np.array((.62,.74,.95))*(1-.30*t)); up=DH-.40*max(0,i-1); u2=DH-.40*i
    box((0,y+.425,f-.30),(2*DW,.87,.60),'stone',c); [quad(*(P if s_<0 else P[::-1]),'stone',c) for s_ in(-1,1) for P in[((s_*DW,y,f-.6),(s_*DW,y+.85,f-.6),(s_*DW,y+.85,u2+.05),(s_*DW,y,up+.05))]]; quad((-DW,y+.85,u2),(DW,y+.85,u2),(DW,y,up),(-DW,y,up),'stone',c)
    if i in(4,9): [box((s_*(DW-.06),y+.4,f+1.9),(.10,.18,.62),'glow',(.24,.86,.95)) for s_ in(-1,1)]; PT.append(dict(p=(0,y+.4,f+2.0),k=70,c=(.35,.80,1.),r=.3))
ye=Y1+.3+.85*N_; fe=z0-.40*N_; quad((-DW,ye,fe-.6),(DW,ye,fe-.6),(DW,ye,DH-.4*(N_-1)),(-DW,ye,DH-.4*(N_-1)),'glow',(.30,.95,1.05)); PT.append(dict(p=(0,ye-1.2,fe+1.6),k=150,c=(.35,.85,1.),r=.6))
# what was left behind
pot(-4.9,10.2,FZ,1.1,False,(.62,.66,.78)); pot(-5.3,10.9,FZ,.8,False,(.70,.62,.60)); crate(4.8,22.9,FZ,.7,12); crate(5.3,22.0,FZ,.55,40); barrel(5.4,13.9,FZ)
for _ in range(34): x,y=R.uniform(-5.8,5.8),R.uniform(7.6,26); (abs(x)>1.4 and rock(x,y,FZ-.05,R.uniform(.05,.17),'stone',False))
def inside(X,Y): return ((np.abs(X)<PW-.1)&(Y>-2.9)&(Y<7.2))|((np.abs(X)<HW-.15)&(Y>=Y0+.05)&(Y<Y1-.2))
finish('crypt',dict(sky=(.30,.42,.72),sky_k=.22,exp=1.5,smooth=1.3,vk=1.4,block=lambda X,Y:~inside(X,Y),free=lambda X,Y:(np.abs(X)<PW-.35)&(Y>2)&(Y<8),point=PT,extra=dict(fires=FIRE,door=[0,round(z0,2),-Y1],pillars=[[s*3.6,-y] for y in PY for s in(-1,1)])),ext=(-7,-4,7,28),cell=.25,samples=48,floor=H)
