"""ghost, slime, hornet, hopper: WHO=slime python3 -B source/monsters.py out_folder
Bodies are smooth blends of round shapes (signed distances, marching cubes), skinned by which shape is nearest, painted per texel from the position on the body.
They look towards -Y, Z is up, metres. The blow of the clip Hit lands on frame 22 at 30 a second, like the wolf's Bite."""
import sys,os,time; import numpy as np, bpy
from math import sin,cos,pi,radians,exp,sqrt
from mathutils import Vector,Matrix,Euler
from skimage.measure import marching_cubes
from scipy.interpolate import PchipInterpolator
from PIL import Image
WHO=os.environ.get('WHO','slime'); OUT=sys.argv[1] if len(sys.argv)>1 else '.'; T0=time.time(); SZ=2048 if WHO=='antlion' else 1024
V=lambda *a:np.array(a,float); nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); mix=lambda a,b,t:np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
rg=np.random.default_rng(5); LAT=rg.random((32,32,32))
def noise(P):
    i=np.floor(P).astype(int); f=P-i; f=f*f*(3-2*f); r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): r=r+LAT[(i[...,0]+a)%32,(i[...,1]+b)%32,(i[...,2]+c)%32]*np.where(a,f[...,0],1-f[...,0])*np.where(b,f[...,1],1-f[...,1])*np.where(c,f[...,2],1-f[...,2])
    return r
fbm=lambda P,k=1.,o=4:sum(noise(np.asarray(P)*k*2**i+7.3*i)*.5**i for i in range(o))/sum(.5**i for i in range(o))
# ---- shapes
def cap(a,b,r0,r1=None):
    a,b=V(*a),V(*b); r1=r0 if r1 is None else r1; d=b-a; L=d@d
    def f(P): t=np.clip(((P-a)@d)/L,0,1); return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(r0+(r1-r0)*t)
    return f
def ell(c,r,rot=None):
    c,r=V(*c),V(*r); M=np.array(Euler([radians(x) for x in rot]).to_matrix()) if rot else None
    def f(P): q=(P-c)@M if M is not None else P-c; k=np.linalg.norm(q/r,axis=-1); g=np.linalg.norm(q/(r*r),axis=-1); return k*(k-1)/(g+1e-6)
    return f
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
BONES={}; GROUPS=[]                    # name:(head,parent)   groups: dict(parts=[(sdf,bone)],k,cut,h,col,tris)
def bone(n,h,p=None): BONES[n]=(V(*h),p)
def group(parts,col,k=.04,cut=None,h=.02,tris=2500,mod=None,soft=.03):
    if WHO=='antlion': h,tris=h*.74,int(tris*1.9)      # it is shown four times as big as the others
    GROUPS.append(dict(parts=parts,col=col,k=k,cut=cut,h=h,tris=tris,mod=mod,soft=soft))
def sheet(verts,faces,bone_,col): GROUPS.append(dict(verts=np.array(verts,float),faces=faces,bone=bone_,col=col))
def field(g,P):
    d=None
    for f,_ in g['parts']: x=f(P); d=x if d is None else smin(d,x,g['k'])
    if g['mod']: d=d+g['mod'](P)
    if g['cut']: d=np.maximum(d,g['cut'](P))
    return d
CLIPS={}
def clip(name,n,keys,loop=False,over=None):
    """keys: [(frame,{bone:(rx,ry,rz[,ox,oy,oz[,sx,sy,sz]])})], everything unnamed is at rest. over(frame,pose) adds quick motion"""
    ch=sorted({b for _,q in keys for b in q}); full=lambda q,b:np.r_[np.array(q.get(b,(0,0,0)),float),V(0,0,0,0,0,0,1,1,1)[len(q.get(b,(0,0,0))):]]; fr=[k for k,_ in keys]; C={}
    for b in ch:
        Y=np.array([full(q,b) for _,q in keys]); X=np.array(fr,float)
        if loop: X=np.r_[X[:-1]-n,X,X[1:]+n]; Y=np.r_[Y[:-1],Y,Y[1:]]
        C[b]=PchipInterpolator(X,Y)
    out=[]
    for i in range(n+1):
        q={b:C[b](i) for b in ch}
        if over:
            for b,a in over(i).items(): a=np.r_[np.array(a,float),V(0,0,0,0,0,0,1,1,1)[len(a):]]; o=q.get(b,V(0,0,0,0,0,0,1,1,1)); q[b]=np.r_[o[:6]+a[:6],o[6:]*a[6:]]
        out.append(q)
    CLIPS[name]=out
def lr(d):      # L given, R mirrored
    o={}
    for k,v in d.items():
        o[k]=v
        if k.endswith('.L'): v=list(v)+[0,0,0][:max(0,6-len(v))] if len(v)<6 else list(v); o[k[:-1]+'R']=(v[0],-v[1],-v[2],-v[3],v[4],v[5],*v[6:])
    return o
dirt=lambda P,k=9:.80+.40*fbm(P,k)
# ================================================================ the ghost that never had any armour
def ghost():
    bone('hips',(0,0,.95)); bone('spine',(0,0,1.20),'hips'); bone('head',(0,-.02,1.62),'spine'); bone('tail1',(0,.02,.72),'hips'); bone('tail2',(0,.06,.45),'tail1'); bone('tail3',(0,.12,.20),'tail2')
    for s,n in((1,'L'),(-1,'R')): bone('upperarm.'+n,(.20*s,0,1.46),'spine'); bone('forearm.'+n,(.37*s,-.06,1.20),'upperarm.'+n); bone('hand.'+n,(.42*s,-.32,1.06),'forearm.'+n)
    def robe(P):
        x,y,z=P[...,0],P[...,1],P[...,2]; yy=y-.16*ss(.75,.0,z)**1.3; th=np.arctan2(yy,x); fo=.5+.5*np.sin(th*9+3.*np.sin(z*3.1)+1.3*np.sin(th*2)); lo=ss(1.25,.35,z)
        r=np.interp(z,[-.05,.10,.35,.70,1.00,1.22,1.40,1.50,1.60],[.26,.27,.255,.215,.165,.19,.215,.15,.05])+(.055*fo-.03)*lo+.012*np.sin(th*17+z*9)*lo; return np.maximum(np.maximum((np.hypot(x/1.12,yy/.80)-r)*.62,z-1.60),.03-z)
    ends=lambda P:np.maximum(P[...,2]-1.60,.03-P[...,2])
    hood=ell((0,.015,1.70),(.150,.175,.190)); tip=cap((0,.12,1.80),(0,.27,1.74),.075,.018); neck=cap((0,.02,1.42),(0,.03,1.62),.15,.12); hole=ell((0,-.160,1.685),(.098,.155,.135))
    def body(P,N):
        z=P[:,2]; n=fbm(P*V(1,1,.35),7); f=np.clip(.5+1.1*(n-.5)+.34*N[:,2]+.10,0,1)[:,None]; c=mix((.24,.42,.56),(.80,.97,1.),f); th=np.arctan2(P[:,1]-.12,P[:,0]); hem=.30+.24*np.sin(th*5+1)+.12*np.sin(th*13)+.30*(fbm(P*V(3,3,.6),4)-.5); a=.93*ss(hem-.16,hem+.34,z); dark=ss(.05,-.035,hole(P))[:,None]; return np.c_[mix(c,(.015,.04,.07),dark),a]
    group([(robe,'spine'),(neck,'spine'),(hood,'head'),(tip,'head')],body,k=.06,cut=lambda P:-hole(P),h=.017,tris=5200)
    for s,n in((1,'L'),(-1,'R')):
        a,b,c=V(.17*s,.01,1.46),V(.37*s,-.05,1.20),V(.42*s,-.30,1.075); fo=lambda P,s=s:.012*np.sin(26*P[...,1]+17*P[...,2])
        drop=cap(c+V(0,.02,-.03),c+V(-.01*s,.16,-.27),.060,.012)
        def slv(P,N,c=c):
            f=np.clip(.5+1.1*(fbm(P,7)-.5)+.34*N[:,2]+.10,0,1)[:,None]; return np.c_[mix((.24,.42,.56),(.80,.97,1.),f),.93*ss(-.02,.16,P[:,2]-.80+.12*(fbm(P,14)-.5))]
        group([(cap(a,b,.066,.066),'upperarm.'+n),(cap(b,c,.075,.098),'forearm.'+n),(drop,'forearm.'+n)],slv,k=.05,mod=fo,h=.017,tris=900)
        P0=c+V(0,-.07,-.005); pr=[(cap(c+V(0,.02,0),P0,.026,.034),'hand.'+n)]
        for i,(dx,l) in enumerate(((-.040,.13),(-.014,.17),(.013,.165),(.038,.135))): q=P0+V(dx*s,-.02,.0); m=q+V(dx*.5*s,-l*.5,.022); e=m+V(dx*.2*s,-l*.50,-.065); pr+=[(cap(q,m,.0145,.012),'hand.'+n),(cap(m,e,.012,.0035),'hand.'+n)]
        q=P0+V(-.035*s,.03,0); pr+=[(cap(q,q+V(-.05*s,-.05,.0),.014,.011),'hand.'+n),(cap(q+V(-.05*s,-.05,0),q+V(-.055*s,-.12,-.03),.011,.0035),'hand.'+n)]
        group(pr,lambda P,N:np.c_[mix((.30,.50,.62),(.86,1.,1.),np.clip(.5+.5*N[:,2]+.5*(fbm(P,24)-.5),0,1)[:,None]),np.full(len(P),.95)],k=.010,h=.0075,tris=1100)
    F0=lr({'upperarm.L':(-6,0,4),'forearm.L':(0,0,0)})
    fl=lambda a:(lambda i:{'tail1':(5*sin(a*i-.6),0,3*sin(a*i)),'tail2':(8*sin(a*i-1.4),0,5*sin(a*i-.8)),'tail3':(11*sin(a*i-2.2),0,8*sin(a*i-1.6))})
    P=lambda **k:lr({**F0,**{a.replace('_','.'):b for a,b in k.items()}})
    clip('Idle',80,[(0,P()),(40,P(hips=(2,0,3,0,0,.07),head=(-3,0,-4),upperarm_L=(-12,-4,4),forearm_L=(-8,0,0),hand_L=(10,0,0))),(80,P())],True,fl(2*pi/40))
    for n,L,k in(('Walk',40,1),('Run',24,1.6)): clip(n,L,[(0,P(hips=(10*k,0,3),head=(-8*k,0,-3))),(L//2,P(hips=(12*k,0,-3,0,0,.05),head=(-9*k,0,3),upperarm_L=(-26,0,6),forearm_L=(-14,0,0))),(L,P(hips=(10*k,0,3),head=(-8*k,0,-3)))],True,lambda i,L=L,k=k:{'tail1':(-14*k+4*sin(2*pi*i/L),0,0),'tail2':(-16*k+6*sin(2*pi*i/L-1),0,0),'tail3':(-12*k+9*sin(2*pi*i/L-2),0,0)})
    w=P(hips=(-12,0,-10,0,.14,.12),spine=(-8,0,-14),head=(10,0,18)); w.update({'upperarm.R':(-118,0,-30),'forearm.R':(-30,0,0),'hand.R':(-40,0,0),'upperarm.L':(-40,0,20)})
    h=P(hips=(20,0,14,0,-.32,-.10),spine=(16,0,18),head=(-22,0,-18)); h.update({'upperarm.R':(10,0,26),'forearm.R':(6,0,20),'hand.R':(24,0,0),'upperarm.L':(26,0,-6)})
    clip('Hit',52,[(0,P()),(13,w),(17,w),(22,h),(30,h),(52,P())],False,fl(.16))
    r=P(hips=(-10,0,0,0,0,.24),spine=(-8,0,0),head=(-14,0,0),upperarm_L=(-100,-20,26),forearm_L=(-24,0,20),hand_L=(-34,0,0)); clip('Raise',50,[(0,P()),(9,P(hips=(14,0,0,0,0,-.10),head=(18,0,0))),(22,r),(40,r),(50,P())],False,lambda i:{**fl(.2)(i),'head':(0,0,5*sin(i*1.9)*(14<i<42))})
    u=P(hips=(-20,6,12,0,.26,.05),spine=(-14,0,8),head=(-22,8,10),upperarm_L=(-50,-20,30),forearm_L=(-30,0,0)); clip('Hurt',30,[(0,P()),(4,u),(12,P(hips=(6,-4,-6,0,.18,-.02),head=(12,0,0))),(30,P())],False,fl(.3))
    # both hands wave the shadow together in front of it, then throw it (frame 38)
    def wv(a,b,k=0): q=P(hips=(-6,0,0,.03*k,.05,.10),spine=(-4,0,5*k),head=(-4,0,-7*k)); q.update({'upperarm.L':(-62-a,-12,26-10*k),'forearm.L':(-26+a*.5,0,16*k),'hand.L':(-20+a,0,20*k),'upperarm.R':(-62-b,12,-26-10*k),'forearm.R':(-26+b*.5,0,16*k),'hand.R':(-20+b,0,20*k)}); return q
    th_=P(hips=(16,0,0,0,-.20,.02),spine=(12,0,0),head=(-16,0,0)); th_.update({'upperarm.L':(-34,0,-4),'forearm.L':(8,0,0),'hand.L':(26,0,0),'upperarm.R':(-34,0,4),'forearm.R':(8,0,0),'hand.R':(26,0,0)})
    clip('Cast',62,[(0,P()),(8,wv(18,-14,1)),(15,wv(-14,18,-1)),(22,wv(18,-14,1)),(29,wv(-12,20,-1)),(34,wv(26,26,0)),(38,th_),(46,th_),(62,P())],False,fl(.2))
    clip('Dodge',36,[(0,P()),(8,P(hips=(-10,0,0,.10,.42,.10),upperarm_L=(-50,0,20))),(20,P(hips=(-6,0,0,.05,.38,.04))),(36,P())],False,fl(.3))
    clip('Die',56,[(0,P()),(8,u),(26,P(hips=(-26,0,30,0,.14,.34),head=(-34,0,0),upperarm_L=(-150,-14,10))),(56,P(hips=(20,0,150,0,.1,-.34,.25,.25,.5),head=(40,0,0),upperarm_L=(-160,0,0)))],False,fl(.4))
# ================================================================ a big slime with somebody's lunch in it
def slime():
    bone('hips',(0,0,0)); bone('mid',(0,0,.34),'hips'); bone('head',(0,-.02,.66),'mid'); bone('lob.L',(.52,-.06,.16),'hips'); bone('lob.R',(-.52,-.02,.16),'hips'); bone('jaw',(0,-.42,.34),'mid')
    # what it swallowed: a skull, a rib, a sword hilt, drawn first
    bn=lambda P,N:np.c_[mix((.42,.38,.24),(.93,.90,.74),np.clip(.55+.4*N[:,2]+(fbm(P,20)-.5),0,1)[:,None]),np.ones(len(P))]
    sk=V(.20,-.12,.50); eye=lambda P:np.minimum(ell(sk+V(.040,-.115,.005),(.032,.05,.034))(P),ell(sk+V(-.040,-.115,.0),(.032,.05,.034))(P)); group([(ell(sk,(.105,.125,.110)),'mid'),(ell(sk+V(0,-.07,-.095),(.062,.060,.055)),'mid')],lambda P,N:np.c_[bn(P,N)[:,:3]*(1-.92*ss(.012,-.004,eye(P)))[:,None],np.ones(len(P))],k=.03,cut=lambda P:-eye(P),h=.013,tris=700)
    group([(cap((-.30,.05,.24),(-.10,-.12,.33),.020),'mid'),(ell((-.31,.06,.25),(.036,.036,.03)),'mid'),(ell((-.09,-.13,.34),(.036,.036,.03)),'mid'),(cap((-.12,.14,.55),(-.26,.04,.62),.016),'mid')],bn,k=.02,h=.012,tris=420)
    group([(cap((.02,.18,.18),(.16,.10,.36),.017),'mid'),(cap((.00,.05,.30),(.24,.20,.25),.016),'mid')],lambda P,N:np.c_[np.tile((.78,.62,.26),(len(P),1))*(.6+.5*np.clip(N[:,2:3],0,1)),np.ones(len(P))],k=.01,h=.011,tris=260)
    eL,eR=V(.170,-.500,.640),V(-.170,-.505,.630)
    for e,n in((eL,1),(eR,-1)):
        def ey(P,N,e=e): d=np.hypot(P[:,0]-e[0]*.93,P[:,2]-e[2]+.006); c=mix((.96,.93,.62),(.93,.62,.10),ss(.030,.060,d)[:,None]); c=mix((.02,.03,.02),c,ss(.020,.028,np.hypot((P[:,0]-e[0]*.93)*2.1,P[:,2]-e[2]+.006))[:,None]); return np.c_[c,np.ones(len(P))]
        group([(ell(e,(.082,.070,.078)),'head')],ey,h=.012,tris=420)
    body=[(ell((0,0,.20),(.74,.68,.27)),'hips'),(ell((0,.01,.42),(.56,.52,.38)),'mid'),(ell((.01,-.02,.72),(.38,.36,.27)),'head'),(ell((.50,-.18,.12),(.27,.24,.15)),'lob.L'),(ell((-.55,.02,.13),(.26,.28,.17)),'lob.R'),(ell((.12,-.60,.08),(.24,.17,.10)),'hips'),(ell((-.22,.55,.10),(.26,.22,.13)),'hips'),(ell((.16,-.43,.67),(.115,.09,.10)),'head'),(ell((-.16,-.43,.66),(.115,.09,.10)),'head'),(ell((.03,.03,.96),(.13,.13,.12)),'head')]
    mouth=ell((0,-.60,.37),(.26,.20,.085),(8,0,0))
    def gel(P,N):
        z=P[:,2]; b=fbm(P,5); c=mix((.04,.27,.20),(.30,.80,.40),np.clip(ss(0,.95,z)*.8+.5*(b-.5)+.20*N[:,2],0,1)[:,None]); c=mix(c,(.80,1.,.55),(ss(.55,1,N[:,2])*.30)[:,None]); bub=ss(.74,.80,noise(P*15+3))*.22; c=c+bub[:,None]*V(.35,.45,.30); m=ss(.022,-.02,mouth(P)); c=mix(c,(.03,.08,.05),m[:,None]); a=.74+.10*ss(.25,.0,z)+.18*m; a=a-.62*np.maximum(ss(.075,.045,np.linalg.norm(P-eL-V(0,-.05,0),axis=1)),ss(.075,.045,np.linalg.norm(P-eR-V(0,-.05,0),axis=1))); return np.c_[c,np.clip(a,.1,1)]
    group(body,gel,k=.15,cut=lambda P:np.maximum(-mouth(P),.004-P[...,2]),mod=lambda P:.030*(noise(P*4.2)-.5)-.010*np.sin(P[...,2]*31+4*noise(P*3)) *ss(.6,.2,P[...,2])*.35,h=.030,tris=5200,soft=.10)
    q=lambda sxy,sz,y=0,z=0,rx=0,**k:{'hips':(rx*.3,0,0,0,y,z,sxy,sxy,sz),'mid':(rx*.4,0,0),'head':(rx*.5,0,0),**k}
    clip('Idle',72,[(0,q(1,1)),(18,q(1.05,.92)),(36,q(1,1)),(54,q(.965,1.07)),(72,q(1,1))],True,lambda i:{'head':(2*sin(2*pi*i/72-1),3*sin(2*pi*i/72),0),'lob.L':(0,0,0,.02*sin(2*pi*i/36),0,0),'lob.R':(0,0,0,-.02*sin(2*pi*i/36+1),0,0)})
    for n,L,k in(('Walk',36,.7),('Run',26,1.)): clip(n,L,[(0,q(1.10,.80)),(int(L*.22),q(1.14+.05*k,.70)),(int(L*.42),q(.90,1.24,0,.16*k,6)),(int(L*.62),q(.93,1.14,0,.26*k,2)),(int(L*.84),q(1.02,.98,0,.03,-4)),(L,q(1.10,.80))],True)
    clip('Hit',54,[(0,q(1,1)),(10,q(1.16,.70,.10,0,-6)),(17,q(.76,1.50,.10,.10,-16)),(22,q(1.20,.74,-.34,0,30)),(26,q(1.28,.62,-.34,0,20)),(34,q(.94,1.12,-.18,0,4)),(42,q(1.05,.93,-.05)),(54,q(1,1))])
    clip('Raise',56,[(0,q(1,1)),(12,q(1.18,.70)),(24,q(.98,1.36,0,0,-6)),(30,q(1.02,1.28,0,0,-4)),(36,q(.98,1.36,0,0,-6)),(56,q(1,1))],False,lambda i:{'head':(0,0,9*sin(i*1.1)*ss(14,20,i)*ss(44,36,i))})
    clip('Hurt',34,[(0,q(1,1)),(4,q(1.10,.82,.20,0,-26)),(11,q(.90,1.18,.14,0,12)),(18,q(1.06,.92,.08,0,-6)),(26,q(.98,1.04,.02,0,2)),(34,q(1,1))])
    clip('Dodge',34,[(0,q(1,1)),(5,q(1.14,.74)),(13,q(.92,1.16,.44,.24)),(20,q(1.14,.76,.46)),(34,q(1,1))]); clip('Die',54,[(0,q(1,1)),(6,q(1.08,.84,.14,0,-22)),(14,q(.84,1.30,.08,0,4)),(30,q(1.34,.42)),(54,q(1.62,.10))])
# ================================================================ the man-eating hornet
def hornet():
    Z=1.28; bone('hips',(0,0,Z)); bone('head',(0,-.27,Z-.02),'hips'); bone('jaw.L',(.055,-.43,Z-.14),'head'); bone('jaw.R',(-.055,-.43,Z-.14),'head'); bone('abd1',(0,.20,Z-.01),'hips'); bone('abd2',(0,.52,Z-.10),'abd1'); bone('abd3',(0,.80,Z-.27),'abd2')
    black=(.055,.040,.035); yel=(.93,.60,.07); org=(.62,.25,.05)
    for s,n in((1,'L'),(-1,'R')):
        bone('wingF.'+n,(.09*s,-.02,Z+.17),'hips'); bone('wingB.'+n,(.09*s,.10,Z+.15),'hips'); bone('ant.'+n,(.045*s,-.44,Z+.10),'head')
        for j,(y,fy,l) in enumerate(((-.12,-.22,.8),(0,.02,.9),(.11,.26,1.1))):
            bone(f'leg{j}.'+n,(.10*s,y,Z-.14),'hips'); k=V((.10+.24*l)*s,y+fy*.7,Z-.10); a=V((.10+.27*l)*s,y+fy*1.25,Z-.10-.36*l); bone(f'shin{j}.'+n,k,f'leg{j}.'+n); e=a+V(-.05*s,-.02+.05*j,-.20*l); c=lambda P,N:np.c_[mix(black,org,ss(.35,.75,fbm(P,6))[:,None])*(.8+.6*np.clip(N[:,2:3],0,1)),np.ones(len(P))]
            group([(cap((.08*s,y,Z-.14),k,.034,.026),f'leg{j}.'+n),(cap(k,a,.026,.014),f'shin{j}.'+n),(cap(a,e,.014,.008),f'shin{j}.'+n),(cap(e,e+V(.03*s,-.05,-.01),.008,.003),f'shin{j}.'+n)],c,k=.010,h=.0115,tris=520)
        b=V(.045*s,-.44,Z+.10); m=b+V(.10*s,-.10,.16); group([(cap(b,m,.018,.012),'ant.'+n),(cap(m,m+V(.10*s,-.17,-.06),.013,.007),'ant.'+n)],lambda P,N:np.c_[np.tile(V(*org)*.9,(len(P),1)),np.ones(len(P))],k=.008,h=.009,tris=260)
        j0=V(.058*s,-.425,Z-.15); group([(cap(j0,j0+V(.045*s,-.10,-.05),.032,.026),'jaw.'+n),(cap(j0+V(.045*s,-.10,-.05),j0+V(-.02*s,-.21,-.075),.026,.006),'jaw.'+n),(cap(j0+V(.03*s,-.13,-.055),j0+V(-.012*s,-.145,-.06),.012,.004),'jaw.'+n)],lambda P,N:np.c_[mix(org,black,ss(-.50,-.60,P[:,1])[:,None])*(.75+.6*np.clip(N[:,2:3],0,1)),np.ones(len(P))],k=.012,h=.009,tris=420)
        for w,(o,L,W,ph) in(('wingF.',(V(.09*s,-.02,Z+.17),1.02,.27,-.16)),('wingB.',(V(.09*s,.10,Z+.15),.70,.21,.34))):
            nu,nv=12,5; vs=[]; fs=[]; ax=nz(V(s*cos(ph),sin(ph)+.10,.13)); ay=nz(np.cross(V(0,0,1),ax))*s
            for i in range(nu+1):
                u=i/nu; wd=W*(.16+.84*ss(0,.62,u))*np.sqrt(max(0,1-max(0,(u-.62)/.38)**2.2)) if u<1 else .0
                for q in range(nv+1): t=q/nv; vs.append(o+ax*L*u+ay*(wd*(t-.16))+V(0,0,.018*sin(t*3*pi)*u+.03*u*u))
            for i in range(nu):
                for q in range(nv): a_=i*(nv+1)+q; fs+=[(a_,a_+nv+1,a_+nv+2),(a_,a_+nv+2,a_+1)]
            def wc(P,N,o=o,ax=ax,ay=ay,L=L,W=W):
                u=((P-o)@ax)/L; t=((P-o)@ay)/W; ve=np.minimum.reduce([abs(t+.13),abs(t-.10-.18*u),abs(t-.34-.10*np.sin(u*4)),abs(t-.56+.12*u)+.03*(u>.8)]+[np.where(np.abs(t-.35)<.42,abs((u-c_)-.10*(t-.2))*3.2,9) for c_ in(.28,.47,.66,.82)]); vn=ss(.040,.012,ve); cl=.50+.20*fbm(P,4); return np.c_[mix(np.c_[cl*1.12,cl*.92,cl*.55],(.20,.09,.03),vn[:,None]),.34+.60*vn]
            sheet(vs,fs,w+n,wc)
    hc=V(0,-.40,Z-.03); eyes=[ell((.110*s,-.425,Z+.015),(.055,.075,.105),(0,-14*s,0)) for s in(1,-1)]
    def head(P,N):
        e=np.minimum(eyes[0](P),eyes[1](P)); c=mix(yel,org,ss(.35,.65,fbm(P,8))[:,None]); c=mix(c,black,ss(.03,.10,P[:,2]-Z)[:,None]*ss(.09,.05,abs(P[:,0]))[:,None]); cell=.5+.5*np.sin(P[:,1]*330)*np.sin(P[:,2]*330); ec=mix((.10,.02,.015),(.42,.07,.03),(cell*.6+.5*np.clip(N[:,2],0,1))[:,None]); c=mix(ec,c,ss(-.002,.005,e)[:,None]); return np.c_[c*(.72+.5*np.clip(N[:,2:3]*.5+.5,0,1)),np.ones(len(P))]
    group([(ell(hc,(.128,.095,.150)),'head'),(ell(hc+V(0,-.05,-.09),(.075,.065,.070)),'head'),(eyes[0],'head'),(eyes[1],'head')],head,k=.014,h=.0115,tris=2300)
    def thorax(P,N):
        fur=fbm(P*V(1,.35,1),42,3); c=mix((.05,.034,.028),(.36,.19,.06),np.clip(ss(.35,.72,fur)*(.4+.6*ss(-.05,.17,P[:,2]-Z)),0,1)[:,None]); y=ss(.50,.60,fur+.10)*ss(.025,.008,abs(abs(P[:,0])-.075-.25*(P[:,1]+.05)))*ss(.05,.12,P[:,2]-Z); return np.c_[mix(c,yel,y[:,None]*.85),np.ones(len(P))]
    group([(ell((0,0,Z+.015),(.185,.235,.190)),'hips'),(ell((0,-.17,Z-.02),(.120,.11,.125)),'hips'),(cap((0,-.22,Z-.02),(0,-.31,Z-.03),.050),'head'),(ell((0,.17,Z+.02),(.12,.10,.12)),'hips')],thorax,k=.06,mod=lambda P:.016*(noise(P*30)-.5),h=.0165,tris=2000)
    ax=[(0,.24,Z-.0),(0,.42,Z-.035),(0,.62,Z-.12),(0,.80,Z-.255),(0,.93,Z-.41)]; A=PchipInterpolator(range(5),np.array(ax)); ts=np.linspace(0,4,60); C_=A(ts)
    def along(P): d=np.linalg.norm(P[:,None]-C_[None],axis=2); return ts[d.argmin(1)]
    def abdomen(P,N):
        t=along(P); f=(t*1.75)%1; e=.42+.13*np.cos(4*np.arctan2(P[:,0],P[:,2]-Z+.1)); st=ss(e,e+.05,f)*ss(1.0,.95,f); c=mix(black,yel,st[:,None]); c=mix(c,org,(ss(.55,.75,fbm(P,7))*.5)[:,None]); return np.c_[c*(.70+.6*np.clip(N[:,2:3]*.5+.5,0,1)),np.ones(len(P))]
    def rings(P): sh=P.shape; return np.zeros(sh[:-1])
    group([(cap((0,.16,Z+.0),(0,.27,Z-.005),.045,.050),'abd1'),(ell((0,.43,Z-.04),(.170,.20,.170),(-10,0,0)),'abd1'),(ell((0,.62,Z-.12),(.185,.19,.175),(-28,0,0)),'abd2'),(ell((0,.80,Z-.26),(.135,.17,.130),(-42,0,0)),'abd3'),(ell((0,.90,Z-.37),(.075,.13,.075),(-50,0,0)),'abd3')],abdomen,k=.05,h=.016,tris=2600)
    group([(cap((0,.95,Z-.44),(0,1.01,Z-.62),.024,.015),'abd3'),(cap((0,1.01,Z-.62),(0,.985,Z-.80),.015,.002),'abd3')],lambda P,N:np.c_[mix((.10,.05,.03),(.55,.30,.12),np.clip(N[:,2]*.5+.5,0,1)[:,None]),np.ones(len(P))],k=.01,h=.0085,tris=260)
    hang=lr({'leg0.L':(20,16,0),'shin0.L':(-4,18,0),'leg1.L':(12,18,0),'shin1.L':(4,8,0),'leg2.L':(-12,20,0),'shin2.L':(-14,4,0)})
    def buzz(i,a=1.):      # a stroke every three frames: down and forward, up and back. The hind pair follows a little later
        o={}
        for n,s in(('L',1),('R',-1)):
            f,b=2*pi*i/3,2*pi*i/3-.7; o['wingF.'+n]=(9*cos(f)*a,-s*(56*sin(f)+6)*a,-s*13*cos(f)*a); o['wingB.'+n]=(-7*cos(b)*a,-s*(50*sin(b)+4)*a,-s*9*cos(b)*a)
        return o
    def alive(L,k=1,amp=1.,w0=1.):      # nothing on it is ever still: each leg swings on its own, the feet a little after the legs, the feelers search, the belly pumps
        def o(i):
            a=amp(i) if callable(amp) else amp; t=2*pi*i/L*k; q=buzz(i,w0(i) if callable(w0) else w0)
            for n,s in(('L',1),('R',-1)):
                for j in range(3): h=t+j*2.1+(0 if s>0 else 1.3); q[f'leg{j}.'+n]=(a*11*sin(h),s*a*7*sin(h+.9),s*a*7*cos(h)); q[f'shin{j}.'+n]=(a*17*sin(h-.9),s*a*13*sin(h-.4),0)
                h=t*2+(0 if s>0 else 2.); q['ant.'+n]=(a*13*sin(h),s*a*5*sin(h*.5*2+1),s*a*11*cos(h)); q['jaw.'+n]=(0,0,s*a*(5+5*sin(t*2)))
            q['abd1']=(a*3*sin(t*2),0,a*3*sin(t)); q['abd2']=(a*5*sin(t*2-.6),0,a*4*sin(t-.7)); q['abd3']=(a*7*sin(t*2-1.2),0,a*5*sin(t-1.4)); return q
        return o
    q=lambda x=0,y=0,z=0,rx=0,ry=0,**k:{**hang,'hips':(rx,ry,0,x,y,z),**lr({a.replace('_','.'):b for a,b in k.items()})}
    def legs(a,b,c,sa=(0,18,0),sb=(0,8,0),sc=(-14,4,0)): return dict(leg0_L=a,leg1_L=b,leg2_L=c,shin0_L=sa,shin1_L=sb,shin2_L=sc)
    back=legs((44,20,14),(38,24,18),(22,26,14),(34,14,0),(30,10,0),(22,6,0)); cock=legs((-30,-14,-10),(-6,-10,4),(24,4,14),(-34,-8,0),(-16,-6,0),(20,0,0)); grab=legs((-52,-4,-46),(-46,2,-44),(-40,6,-38),(-26,30,-10),(-24,34,-10),(-30,26,-8)); hold=legs((-44,14,-40),(-40,18,-38),(-34,18,-32),(-18,58,-10),(-16,58,-10),(-22,48,-8)); fling=legs((-46,-34,-26),(6,-44,0),(40,-34,26),(-24,-26,0),(6,-34,0),(28,-22,0)); curl=legs((-18,58,-16),(0,64,0),(18,58,16),(-10,76,0),(0,84,0),(10,76,0))
    clip('Idle',60,[(0,q(head=(2,0,0))),(10,q(.05,0,.03,2,5,head=(-3,-4,12))),(24,q(.02,-.03,.10,-2,-2,head=(4,0,14))),(36,q(-.06,.0,.06,2,-6,head=(-2,5,-10))),(48,q(-.03,.03,-.02,-1,2,head=(6,0,-12))),(60,q(head=(2,0,0)))],True,alive(60,2))
    clip('Walk',30,[(0,q(0,0,0,13,3,head=(-9,0,0),**back)),(15,q(0,0,.06,17,-3,head=(-13,0,0),**back)),(30,q(0,0,0,13,3,head=(-9,0,0),**back))],True,alive(30,1,.9))
    clip('Run',21,[(0,q(0,0,0,24,4,head=(-20,0,0),abd1=(-8,0,0),ant_L=(34,0,0),**back)),(10,q(0,0,.06,29,-4,head=(-24,0,0),abd1=(-12,0,0),ant_L=(38,0,0),**back)),(21,q(0,0,0,24,4,head=(-20,0,0),abd1=(-8,0,0),ant_L=(34,0,0),**back))],True,alive(21,1,.8,1.1))
    # rears up with its legs spread, folds its belly under and drives the sting in while all six legs hold on; then it tears itself loose
    calm=lambda a,b:(lambda i:1-.85*ss(a-4,a,i)*ss(b+6,b,i))
    clip('Hit',54,[(0,q()),(7,q(0,.16,.10,4,0,head=(6,0,0),**back)),(13,q(0,.34,.32,-24,0,head=(18,0,0),abd1=(14,0,0),abd2=(12,0,0),abd3=(8,0,0),jaw_L=(0,0,30),ant_L=(-24,0,14),**cock)),(17,q(0,.36,.36,-36,0,head=(28,0,0),abd1=(6,0,0),abd2=(2,0,0),abd3=(-4,0,0),jaw_L=(0,0,36),ant_L=(-30,0,18),**cock)),(22,q(0,-.55,-.08,-46,0,head=(34,0,0),abd1=(-36,0,0),abd2=(-36,0,0),abd3=(-24,0,0),jaw_L=(0,0,-6),ant_L=(30,0,0),**grab)),(25,q(0,-.57,-.05,-43,0,head=(28,0,0),abd1=(-30,0,0),abd2=(-30,0,0),abd3=(-16,0,0),jaw_L=(0,0,-8),ant_L=(16,0,0),**hold)),(29,q(0,-.55,-.09,-47,0,head=(34,0,0),abd1=(-37,0,0),abd2=(-38,0,0),abd3=(-26,0,0),jaw_L=(0,0,-4),ant_L=(24,0,0),**hold)),(37,q(0,.06,.20,-6,0,head=(-4,0,0),abd1=(14,0,0),abd2=(18,0,0),abd3=(20,0,0),jaw_L=(0,0,16),ant_L=(-22,0,0),**fling)),(45,q(0,.05,.06,5,0,head=(4,0,0),abd1=(-5,0,0),abd2=(-7,0,0),abd3=(-8,0,0))),(54,q())],False,alive(30,1,calm(13,30),1.1))
    clip('Raise',54,[(0,q()),(6,q(0,0,-.08,8,0,head=(8,0,0),**curl)),(14,q(0,.05,.26,-24,0,head=(14,0,0),abd1=(16,0,0),abd2=(10,0,0),jaw_L=(0,0,34),ant_L=(-26,0,20),**fling)),(27,q(0,.05,.22,-20,0,head=(20,0,0),abd1=(-8,0,0),abd2=(-16,0,0),abd3=(-18,0,0),jaw_L=(0,0,8),ant_L=(-14,0,26),**cock)),(40,q(0,.05,.28,-24,0,head=(12,0,0),abd1=(16,0,0),abd2=(12,0,0),jaw_L=(0,0,36),ant_L=(-28,0,18),**fling)),(54,q())],False,lambda i:(lambda b:{**b,'hips':(2.4*sin(i*2.3),3.4*sin(i*1.7),0)} if 8<i<44 else b)(alive(18,1,.9,1.25)(i)))
    clip('Hurt',32,[(0,q()),(4,q(.06,.36,-.10,-30,20,head=(-26,10,16),abd1=(-26,0,0),abd2=(-24,0,0),abd3=(-18,0,0),ant_L=(38,0,0),jaw_L=(0,0,28),**fling)),(10,q(.02,.30,-.24,6,-20,head=(16,-8,-12),abd1=(16,0,0),abd2=(18,0,0),abd3=(16,0,0),ant_L=(-26,0,0),**back)),(18,q(-.05,.14,-.08,12,10,head=(8,0,6),abd1=(-6,0,0),abd2=(-10,0,0),ant_L=(12,0,0))),(32,q())],False,alive(16,1,1.,1.15))
    clip('Dodge',34,[(0,q()),(4,q(-.05,0,-.05,4,-12,**curl)),(10,q(.36,.36,.24,-16,34,head=(8,-18,0),abd1=(8,0,-10),abd2=(8,0,-14),ant_L=(24,0,0),**back)),(18,q(.36,.34,.14,-4,-8,head=(2,6,0),abd1=(0,0,8),abd2=(0,0,12),**fling)),(26,q(.12,.12,.06,4,-12)),(34,q())],False,alive(17,1,.8,1.15))
    # the wings give out, it drops, lands on its back and the legs fold up one after the other
    dd=lambda k:{**{f'leg{j}_L':tuple(np.array(a)*(1-k[j])+np.array(b)*k[j]) for j,(a,b) in enumerate((((-20,-26,-14),(-14,58,-12)),((0,-30,0),(0,64,0)),((20,-26,14),(14,58,12))))},**{f'shin{j}_L':(0,-10+92*k[j],0) for j in range(3)}}
    def last(i):
        b=alive(12,1,max(0,1-i/20)*1.2,max(0,1-i/20))(i); k=(np.exp(-(i-26)/9.) if i>26 else 0)
        for n,s in(('L',1),('R',-1)):
            for j in range(3): b[f'shin{j}.'+n]=tuple(np.array(b[f'shin{j}.'+n])+V(0,s*26*k*sin(i*1.9+j*2+s),0)); b[f'leg{j}.'+n]=tuple(np.array(b[f'leg{j}.'+n])+V(9*k*sin(i*1.6+j+s),s*9*k*sin(i*1.5+j*2),0))
        return b
    clip('Die',50,[(0,q()),(5,q(0,.24,.0,-26,14,head=(-24,0,14),ant_L=(34,0,0),**fling)),(12,q(.02,.22,-.20,4,-24,head=(12,0,-10),abd1=(-14,0,0),**back)),(20,q(.06,.20,-.66,24,80,abd1=(-20,0,0),abd2=(-14,0,0),head=(10,0,0),**dd((0,0,0)))),(26,q(.10,.20,-1.03,8,150,abd1=(-24,0,0),abd2=(-26,0,0),head=(-14,0,0),ant_L=(-20,0,0),**dd((.1,0,.1)))),(30,q(.10,.20,-.98,8,160,abd1=(-16,0,0),abd2=(-16,0,0),head=(-6,0,0),**dd((.7,.2,.4)))),(37,q(.10,.20,-1.04,8,158,abd1=(-28,0,0),abd2=(-32,0,0),head=(-16,0,0),**dd((1,.8,.75)))),(50,q(.10,.20,-1.04,8,160,abd1=(-32,0,0),abd2=(-38,0,0),abd3=(-20,0,0),head=(-18,0,0),ant_L=(-26,0,-14),**dd((1,1,1))))],False,last)
# ================================================================ the giant grasshopper
def hopper():
    Z=.66; bone('hips',(0,0,Z)); bone('head',(0,-.40,Z+.08),'hips'); bone('jaw',(0,-.60,Z-.10),'head'); bone('abd1',(0,.18,Z),'hips'); bone('abd2',(0,.62,Z-.03),'abd1')
    g1,g2,tan=(.16,.34,.06),(.52,.68,.16),(.70,.58,.28); lit=lambda N:(.66+.55*np.clip(N[:,2:3]*.5+.5,0,1))
    def skin(P,N): n=fbm(P,9); c=mix(g1,g2,np.clip(ss(.30,.70,n)*.8+.25*N[:,2],0,1)[:,None]); c=mix(c,tan,(ss(-.02,-.14,P[:,2]-Z)*.75)[:,None]); sp=ss(.68,.74,noise(P*38)); return np.c_[c*(1-.45*sp[:,None])*lit(N),np.ones(len(P))]
    for s,n in((1,'L'),(-1,'R')):
        for j,(y,fx,fy) in enumerate(((-.27,.30,-.30),(-.04,.36,.05))):
            a=V(.11*s,y,Z-.10); k=V((.11+fx*.66)*s,y+fy*.55,Z-.02); f=V((.11+fx)*s,y+fy,.03); bone(f'leg{j}.'+n,a,'hips'); bone(f'shin{j}.'+n,k,f'leg{j}.'+n)
            group([(cap(a,k,.042,.030),f'leg{j}.'+n),(cap(k,f,.028,.017),f'shin{j}.'+n),(cap(f,f+V(.03*s,-.10,-.015),.019,.009),f'shin{j}.'+n)],skin,k=.014,h=.0135,tris=480)
        a=V(.14*s,.10,Z-.02); k=V(.30*s,.60,Z+.50); f=V(.33*s,.74,.05); bone('thigh.'+n,a,'hips'); bone('shin.'+n,k,'thigh.'+n); bone('foot.'+n,f,'shin.'+n); D=nz(k-a)
        def femur(P,N,a=a,D=D):
            c=skin(P,N)[:,:3]; t=(P-a)@D; w=((t*17+abs((P-a)@nz(np.cross(D,V(1,0,0))))*9)%1); c=c*(1-.42*(ss(.0,.12,w)*ss(.30,.18,w)))[:,None]; return np.c_[mix(c,(.36,.13,.05),ss(.60,.68,t)[:,None]),np.ones(len(P))]
        group([(cap(a,a+(k-a)*.40,.075,.108),'thigh.'+n),(cap(a+(k-a)*.40,a+(k-a)*.92,.108,.040),'thigh.'+n),(ell(k,(.050,.056,.056)),'thigh.'+n)],femur,k=.05,h=.0165,tris=1200)
        sp=[(cap(k+(f-k)*t_,k+(f-k)*t_+V(sd*.028,.062,-.016),.010,.002),'shin.'+n) for t_ in np.linspace(.30,.90,8) for sd in(-1,1)]
        group([(cap(k,f,.032,.022),'shin.'+n),(cap(f,f+V(.01*s,-.20,-.022),.025,.013),'foot.'+n),(cap(f,f+V(.01*s,.07,-.02),.016,.005),'foot.'+n)]+sp,lambda P,N:np.c_[mix((.62,.22,.08),(.80,.52,.16),ss(.1,.9,P[:,2])[:,None])*lit(N),np.ones(len(P))],k=.008,h=.0115,tris=1100)
        b=V(.050*s,-.55,Z+.27); bone('ant.'+n,b,'head'); m=b+V(.10*s,-.22,.22); group([(cap(b,m,.014,.010),'ant.'+n),(cap(m,m+V(.15*s,-.20,.10),.010,.0045),'ant.'+n)],lambda P,N:np.c_[np.tile((.42,.24,.09),(len(P),1)),np.ones(len(P))],k=.006,h=.0085,tris=240)
        # wing covers, folded along the back
        bone('wing.'+n,(.07*s,-.06,Z+.19),'hips')
        def cover(P,N): t=P[:,1]; v=ss(.18,.05,abs(((P[:,2]-Z)*30+t*7)%1-.5))*.5+ss(.12,.03,abs((t*13+(P[:,2]-Z)*8)%1-.5))*.35; c=mix((.34,.40,.12),(.62,.60,.28),ss(.3,.7,fbm(P,6))[:,None]); return np.c_[c*(1-.5*np.clip(v,0,1)[:,None])*lit(N),np.ones(len(P))]
        group([(ell((.100*s,.40,Z+.075),(.032,.60,.135),(-3,12*s,2*s)),'wing.'+n)],cover,h=.0165,tris=700)
    eyes=[ell((.112*s,-.555,Z+.19),(.050,.068,.092),(-14,-10*s,0)) for s in(1,-1)]
    def head(P,N):
        e=np.minimum(eyes[0](P),eyes[1](P)); c=skin(P,N)[:,:3]; c=mix(c,tan,(ss(-.60,-.68,P[:,1])*.45)[:,None]); st=ss(.016,.006,abs(abs(P[:,0])-.092))*ss(.10,.02,P[:,2]-Z); c=c*(1-.55*st)[:,None]; ec=mix((.13,.06,.03),(.50,.27,.10),np.clip(.5+.5*np.sin(P[:,2]*150)*.5+.5*N[:,2],0,1)[:,None]); return np.c_[mix(ec,c,ss(-.002,.006,e)[:,None]),np.ones(len(P))]
    group([(ell((0,-.53,Z+.155),(.122,.120,.140),(-12,0,0)),'head'),(ell((0,-.60,Z+.01),(.092,.085,.145),(-10,0,0)),'head'),(eyes[0],'head'),(eyes[1],'head')],head,k=.022,h=.0135,tris=2000)
    group([(ell((.040,-.625,Z-.125),(.042,.050,.055)),'jaw'),(ell((-.040,-.625,Z-.125),(.042,.050,.055)),'jaw')]+[(cap((.075*s,-.60,Z-.12),(.085*s,-.655,Z-.205),.013,.007),'jaw') for s in(1,-1)],lambda P,N:np.c_[mix((.20,.11,.04),(.50,.32,.12),np.clip(.5+.5*N[:,2],0,1)[:,None]),np.ones(len(P))],k=.012,h=.0105,tris=460)
    def pro(P,N): c=skin(P,N); e=ss(.022,.008,abs(P[:,1]+.02))+ss(.02,.008,abs(abs(P[:,0])-.085))*ss(.10,.16,P[:,2]-Z); c[:,:3]=mix(c[:,:3],(.10,.16,.04),(np.clip(e,0,1)*.6)[:,None]); return c
    group([(ell((0,-.24,Z+.09),(.165,.26,.185)),'hips'),(ell((0,-.02,Z+.0),(.150,.24,.160)),'hips'),(cap((0,-.36,Z+.08),(0,-.47,Z+.10),.10),'head')],pro,k=.05,mod=lambda P:-.018*ss(.030,.0,abs(P[...,0]))*ss(.15,.25,P[...,2]-Z),h=.0165,tris=2000)
    def bel(P,N): f=(P[:,1]*9.5)%1; c=mix(g2,tan,ss(-.02,-.10,P[:,2]-Z)[:,None]); return np.c_[c*(1-.50*ss(.80,.95,f)*ss(1.01,.97,f))[:,None]*(.85+.3*fbm(P,12))[:,None]*lit(N),np.ones(len(P))]
    group([(ell((0,.22,Z+.0),(.145,.24,.150)),'abd1'),(cap((0,.28,Z-.0),(0,.66,Z-.02),.135,.098),'abd1'),(cap((0,.66,Z-.02),(0,.98,Z+.02),.098,.038),'abd2'),(cap((.02,.98,Z+.03),(.03,1.08,Z+.075),.017,.004),'abd2'),(cap((-.02,.98,Z+.03),(-.03,1.08,Z+.075),.017,.004),'abd2')],bel,k=.05,mod=lambda P:.007*np.abs(np.sin(P[...,1]*9.5*pi)),h=.0165,tris=1500)
    # ---- six feet on the ground. Body, head, feelers and wings are posed by hand; the legs are solved for, so that a foot stays exactly where it is put
    from scipy.optimize import least_squares
    LEG={}
    for s,n in((1,'L'),(-1,'R')):
        for j,(y,fx,fy) in enumerate(((-.27,.30,-.30),(-.04,.36,.05))): LEG[f'{j}{n}']=([f'leg{j}.'+n,f'shin{j}.'+n],V((.11+fx)*s,y+fy,.03),None)
        LEG['h'+n]=(['thigh.'+n,'shin.'+n,'foot.'+n],V(.33*s,.74,.05),V(0,-.20,-.022))
    def Rm(a): a=np.radians(a); cx,cy,cz=np.cos(a); sx,sy,sz=np.sin(a); return np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],[sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]])
    def solve(leg,hip,goal,flat,x0):
        N,f,toe=LEG[leg]; H=[BONES[b][0] for b in N]; R0=Rm(hip[:3]); O=BONES['hips'][0]; T=O+np.array(hip[3:6]); to=lambda p:T+R0@(p-O)
        def f_(x):
            A=Rm(x[:3]*60); B=Rm((x[3]*60,x[4]*60*(toe is None),0)); knee=H[1]; p=H[0]+A@(knee+B@(f-knee)-H[0]); r=[(to(p)-goal)*12]
            if toe is not None: C=Rm((x[5]*60,0,0)); d=R0@A@B@C@toe; r.append((d-toe*(1-flat)-flat*toe)*4 if flat>=0 else d*0)
            return np.r_[np.concatenate(r),x*V(.10,.10,.10,.06,.06,.06),(x-x0)*.05]
        return least_squares(f_,x0,method='lm',max_nfev=60).x
    def feet(name,keys,loop=False,over=None):
        """keys: [(frame,{leg:(dx,dy,dz,air)})], legs 0 1 h, L given and R mirrored unless named. air 0: from the resting place on the ground. air 1: carried along by the body"""
        fr=CLIPS[name]; n=len(fr)-1; ex=[]
        for k,q in keys:
            o={}
            for a in LEG: v=q.get(a,q.get(a[0],(0,0,0,0))); s=1 if a in q or a[1]=='L' else -1; o[a]=(v[0]*s,v[1],v[2],v[3] if len(v)>3 else 0)
            ex.append((k,o))
        X=np.array([k for k,_ in ex],float); C={}
        for a in LEG:
            Y=np.array([o[a] for _,o in ex],float); x=X
            if loop: x=np.r_[X[:-1]-n,X,X[1:]+n]; Y=np.r_[Y[:-1],Y,Y[1:]]
            C[a]=PchipInterpolator(x,Y)
        for a,(N,f,toe) in LEG.items():
            x=np.zeros(6)
            for r in range(2 if loop else 1):
                for i in range(n+1):
                    g=C[a](i)+(np.array(over(i).get(a,(0,0,0,0)),float) if over else 0); hip=fr[i].get('hips',V(0,0,0,0,0,0,1,1,1)); O=BONES['hips'][0]; w=np.clip(g[3],0,1); p=f+g[:3]; b=O+hip[3:6]+Rm(hip[:3])@(p-O); goal=p*(1-w)+b*w; goal[2]=max(goal[2],.03) if w<.99 or name!='Die' else goal[2]
                    x=solve(a,hip,goal,1-w,x); fr[i][N[0]]=np.r_[x[:3]*60,V(0,0,0,1,1,1)]; fr[i][N[1]]=np.r_[x[3]*60,x[4]*60*(toe is None),V(0,0,0,0,1,1,1)]
                    if toe is not None: fr[i][N[2]]=np.r_[x[5]*60,V(0,0,0,0,0,1,1,1)]
    q=lambda y=0,z=0,rx=0,x=0,ry=0,rz=0,**k:{'hips':(rx,ry,rz,x,y,z),**lr({a.replace('_','.'):b for a,b in k.items()})}
    def bits(L,k=1,amp=1.):      # feelers, jaws, breath
        def o(i):
            a=amp(i) if callable(amp) else amp; t=2*pi*i/L*k; r={}
            for n,s in(('L',1),('R',-1)): h=t+(0 if s>0 else 2.2); r['ant.'+n]=(a*15*sin(h),s*a*5*cos(h),s*a*12*sin(h*2+.6))
            r['jaw']=(a*(5+6*sin(t*3)),0,0); r['abd1']=(a*2.2*sin(t*2),0,a*2*sin(t)); r['abd2']=(a*4*sin(t*2-.8),0,a*4*sin(t-.8)); return r
        return o
    def fly(i,a,b,w=1.):
        e=ss(a,a+3,i)*ss(b,b-4,i)*w; o={}
        for n,s in(('L',1),('R',-1)): o['wing.'+n]=(6*e*cos(2*pi*i/3),-s*(46+38*sin(2*pi*i/3))*e,s*34*e)
        return o
    both=lambda *F:(lambda i:{k:v for f in F for k,v in f(i).items()})
    clip('Idle',76,[(0,q()),(12,q(.015,-.02,0,.02,2,1,head=(2,0,6))),(24,q(.03,-.03,-2,-.03,-3,0,head=(10,4,10))),(34,q(.03,-.035,-2,-.03,-3,0,head=(14,8,12))),(44,q(.03,-.03,-2,-.03,-3,0,head=(9,3,9))),(56,q(0,0,0,.02,2,-1,head=(-4,0,-10))),(68,q(-.01,-.015,1,.01,1,0,head=(0,0,-4))),(76,q())],True,bits(76,2))
    # it cleans a feeler with one front foot, later it shifts a middle foot and taps with a hind one
    feet('Idle',[(0,{}),(18,{}),(25,{'0L':(-.22,-.10,.52,0)}),(30,{'0L':(-.26,-.16,.40,0)}),(35,{'0L':(-.22,-.10,.54,0)}),(40,{'0L':(-.26,-.16,.38,0)}),(48,{}),(52,{'1R':(-.03,.03,.09)}),(56,{'1R':(-.04,.05,0)}),(59,{'hR':(0,-.02,.10),'1R':(-.04,.05,0)}),(62,{'1R':(-.04,.05,0)}),(65,{'hR':(0,-.02,.08),'1R':(-.02,.03,.07)}),(68,{}),(76,{})],True)
    clip('Walk',28,[(0,q(0,-.01,0,0,2,3)),(7,q(0,.02,1)),(14,q(0,-.01,0,0,-2,-3)),(21,q(0,.02,1)),(28,q(0,-.01,0,0,2,3))],True,bits(28))
    def tread(i):
        o={}
        for a in LEG: ph=(i/28+{'0L':0,'1R':0,'hL':.08,'0R':.5,'1L':.5,'hR':.58}[a])%1; S=.21; o[a]=(0,-S+2*S*ph/.5,0,0) if ph<.5 else (0,S*cos((ph-.5)*2*pi),(.15 if a[0]!='h' else .10)*sin((ph-.5)*2*pi),0)
        return o
    feet('Walk',[(0,{}),(28,{})],True,tread)
    TK={'0':(-.10,.26,.20,1),'1':(-.12,.24,.18,1)}      # front legs folded against the chest
    trail_={**TK,'h':(-.06,.62,.18,1)}; reach_={'0':(-.04,-.16,.10,1),'1':(-.04,-.10,.08,1),'h':(-.02,-.36,.20,1)}
    clip('Run',26,[(0,q(.02,-.20,-2,head=(8,0,0))),(4,q(-.04,-.14,-10,head=(6,0,0))),(8,q(-.06,.26,-20,head=(14,0,0),abd1=(8,0,0),ant_L=(26,0,0))),(14,q(0,.60,-4,head=(4,0,0),abd1=(-4,0,0),ant_L=(34,0,0))),(20,q(.02,.32,10,head=(-8,0,0),abd1=(-10,0,0),ant_L=(10,0,0))),(23,q(.02,-.02,5,head=(-2,0,0),ant_L=(-16,0,0))),(26,q(.02,-.20,-2,head=(8,0,0)))],True,both(bits(26,1,.5),lambda i:fly(i,6,22)))
    feet('Run',[(0,{'0':(0,-.10,0),'1':(0,-.08,0),'h':(0,-.16,0)}),(4,{'0':(0,.14,.05),'1':(0,.12,0),'h':(0,.06,0)}),(8,{**TK,'h':(0,.34,.05)}),(12,trail_),(16,{**TK,'h':(-.04,.20,.20,1)}),(20,reach_),(23,{'0':(0,-.22,0),'1':(0,-.18,0),'h':(0,-.24,.06)}),(26,{'0':(0,-.10,0),'1':(0,-.08,0),'h':(0,-.16,0)})],True)
    # down on its haunches, off the ground, and both hind feet land on you at frame 22. It kicks itself away again
    CR=dict(head=(10,0,0)); kick={'0':(-.14,.22,.26,1),'1':(-.14,.20,.24,1),'h':(-.16,-1.36,.44,1)}
    clip('Hit',56,[(0,q()),(6,q(.03,-.06,2,head=(6,0,0),ant_L=(-14,0,0))),(12,q(.12,-.24,-6,ant_L=(30,0,0),**CR)),(15,q(.13,-.25,-8,ant_L=(34,0,0),**CR)),(18,q(-.12,.34,-26,head=(18,0,0),abd1=(6,0,0),ant_L=(38,0,0),jaw=(18,0,0))),(22,q(-.40,.62,-46,head=(36,0,0),abd1=(-16,0,0),abd2=(-12,0,0),ant_L=(-10,0,0),jaw=(30,0,0))),(25,q(-.36,.60,-42,head=(32,0,0),abd1=(-10,0,0),ant_L=(-26,0,0),jaw=(26,0,0))),(31,q(.02,.42,-14,head=(10,0,0),abd1=(8,0,0),ant_L=(20,0,0))),(36,q(.10,-.02,4,head=(-4,0,0),ant_L=(-18,0,0))),(40,q(.10,-.20,2,ant_L=(10,0,0),**CR)),(48,q(.03,.015,-1)),(56,q())],False,both(bits(28,1,.5),lambda i:fly(i,15,36)))
    feet('Hit',[(0,{}),(15,{}),(17,{'0':(0,.04,.10,.3),'1':(0,.04,.06,.2)}),(19,{'0':kick['0'],'1':kick['1'],'h':(-.06,-.46,.30,1)}),(22,kick),(25,{**kick,'h':(-.14,-1.20,.40,1)}),(30,{'0':(0,-.10,.08,1),'1':(0,-.06,.06,1),'h':(-.04,-.30,.22,1)}),(35,{'0':(0,0,.04,.4),'1':(0,0,.03,.3),'h':(0,-.06,.06,.3)}),(37,{}),(56,{})])
    # it stands on its front legs and saws with the hind ones
    clip('Raise',56,[(0,q()),(10,q(.0,.07,8,head=(-14,0,0),ant_L=(-20,0,14))),(20,q(.0,.05,7,.0,2,head=(-18,0,8),ant_L=(-26,0,18))),(32,q(.0,.08,9,.0,-2,head=(-16,0,-8),ant_L=(-18,0,20))),(44,q(.0,.06,8,head=(-14,0,0),ant_L=(-24,0,14))),(56,q())],False,both(bits(14,1,.7),lambda i:fly(i,8,46,.55)))
    feet('Raise',[(0,{}),(4,{}),(10,{'h':(-.04,-.08,.40,1)}),(44,{'h':(-.04,-.08,.40,1)}),(51,{}),(56,{})],False,lambda i:{'hL':(0,.05*sin(i*1.9)*(9<i<45),.17*sin(i*1.9)*(9<i<45),0),'hR':(0,-.05*sin(i*1.9)*(9<i<45),-.17*sin(i*1.9)*(9<i<45),0)})
    clip('Hurt',32,[(0,q()),(4,q(.26,.06,-24,.05,12,6,head=(-24,12,16),abd1=(-14,0,0),ant_L=(42,0,0),jaw=(26,0,0))),(9,q(.30,-.08,-6,.06,8,8,head=(18,-6,-10),abd1=(10,0,0),ant_L=(-30,0,0))),(15,q(.20,-.17,5,.02,-5,3,head=(10,0,-4),ant_L=(16,0,0))),(24,q(.05,-.03,0,0,1,0,head=(-3,0,0))),(32,q())],False,bits(16,1,.7))
    feet('Hurt',[(0,{}),(4,{'0':(.12,-.10,.52,.8),'1':(.12,.04,.18,.4),'h':(.02,.06,0)}),(9,{'0':(.06,.14,.16,.3),'1':(.05,.20,0),'hL':(.04,.24,.09),'hR':(-.04,.08,0)}),(14,{'0':(.02,.20,0),'1':(.05,.20,0),'hL':(.04,.26,0),'hR':(-.04,.22,.08)}),(18,{'0':(.02,.20,0),'1L':(.03,.10,.10),'1R':(-.05,.20,0),'h':(.03,.20,0)}),(23,{'0L':(.01,.08,.10),'0R':(-.02,.20,0),'1R':(-.03,.08,.09),'hL':(.02,.10,.06),'hR':(-.03,.20,0)}),(28,{'0R':(0,.06,.08),'hR':(0,.08,.05)}),(32,{})])
    clip('Dodge',36,[(0,q()),(4,q(-.04,-.22,6,**CR)),(8,q(.16,.24,14,head=(-10,0,0),ant_L=(-22,0,0))),(12,q(.42,.42,-4,head=(4,0,0),ant_L=(-28,0,0))),(17,q(.46,.02,-6,ant_L=(16,0,0))),(20,q(.46,-.18,-2,**CR)),(27,q(.22,.05,-4)),(31,q(.03,-.07,1)),(36,q())],False,both(bits(18,1,.5),lambda i:fly(i,5,18)))
    feet('Dodge',[(0,{}),(5,{}),(8,{'0':(0,-.14,.06,.2),'1':(0,-.08,.04,.2),'h':(-.06,.10,.14,1)}),(12,{'0':(-.02,-.10,.12,1),'1':(-.04,.02,.12,1),'h':(-.04,.0,.16,1)}),(17,{'0':(0,.44,0),'1':(0,.44,0),'h':(0,.46,0)}),(22,{'0':(0,.46,0),'1':(0,.46,0),'h':(0,.46,0)}),(27,{'0':(0,.22,.10),'1':(0,.24,.09),'h':(0,.26,.09)}),(31,{}),(36,{})])
    # knocked over, it lies on its back, the legs kick and fold up one after the other
    clip('Die',50,[(0,q()),(5,q(.24,.14,-28,.0,6,0,head=(-24,0,14),ant_L=(40,0,0),jaw=(28,0,0))),(11,q(.22,.16,-8,.06,48,0,head=(10,0,-8),abd1=(-10,0,0))),(18,q(.18,-.36,4,.12,104,0,head=(18,0,0),abd1=(-14,0,0),ant_L=(-20,0,0))),(26,q(.20,-.42,4,.16,166,0,head=(-6,0,0),abd1=(-4,0,0))),(31,q(.20,-.39,4,.16,170,0,head=(12,0,0),abd1=(-12,0,0))),(50,q(.20,-.42,4,.16,166,0,head=(22,0,0),abd1=(-14,0,0),abd2=(-12,0,0),ant_L=(-26,0,0),jaw=(12,0,0)))],False,bits(12,1,lambda i:max(0,1-i/26)))
    cl={'0':(-.24,.20,.36,1),'1':(-.28,-.08,.36,1),'h':(-.14,-.42,.34,1)}; op={'0':(.02,-.06,.12,1),'1':(.04,0,.12,1),'h':(.04,.0,.10,1)}; md=lambda k:{a:tuple(np.array(op[a])*(1-k[n])+np.array(cl[a])*k[n]) for n,a in enumerate(op)}
    feet('Die',[(0,{}),(5,{'0':(.10,-.10,.44,.9),'1':(.10,.0,.2,.6),'h':(0,.08,0)}),(11,md((0,0,0))),(18,md((.4,.3,.2))),(26,md((.1,.2,.1))),(31,md((.8,.3,.3))),(38,md((1,.85,.6))),(45,md((1,1,1))),(50,md((1,1,1)))],False,lambda i:{a:(0,.10*k*sin(i*1.5+n*1.7),.13*k*sin(i*1.8+n*2.3),0) for n,a in enumerate(LEG) for k in[ss(16,24,i)*np.exp(-max(0,i-28)/8.)]})
# ================================================================ the desert: scorpion, cobra, sand worm
def legs6(skin,L,Z,r=.036):
    """L: (y at the body, foot x, foot y, knee height). Two bones a side for each leg"""
    for s,n in((1,'L'),(-1,'R')):
        for j,(y,fx,fy,kz) in enumerate(L):
            a=V(.15*s,y,Z-.04); k=V(fx*.60*s,y+(fy-y)*.55,kz); f=V(fx*s,fy,.02); bone(f'leg{j}.'+n,a,'hips'); bone(f'shin{j}.'+n,k,f'leg{j}.'+n)
            group([(cap(a,k,r*1.15,r),f'leg{j}.'+n),(ell(k,(r*1.15,)*3),f'shin{j}.'+n),(cap(k,f,r*.85,r*.28),f'shin{j}.'+n)],skin,k=.016,h=.0145,tris=330)
def gait(L,nl,a_=17):
    def o(i):
        q={}
        for j in range(nl):
            for n,s in(('L',1),('R',-1)): w=2*pi*(i/L+(j%2)*.5+(0 if s>0 else .5)); q[f'leg{j}.'+n]=(0,-s*max(0,cos(w))*13,s*a_*sin(w))
        return q
    return o
def scorpion():
    Z=.40; bone('hips',(0,0,Z)); lit=lambda N:.62+.52*np.clip(N[:,2:3]*.5+.5,0,1); dark,mid,sand=(.13,.075,.06),(.46,.20,.08),(.80,.52,.24)
    def shell(P,N): n=fbm(P,7); c=mix(mid,dark,ss(.40,.72,n+.25*N[:,2])[:,None]); c=mix(c,sand,(ss(-.05,-.7,N[:,2])*.8)[:,None]); return np.c_[c*(.82+.35*fbm(P,22))[:,None]*lit(N),np.ones(len(P))]
    def legc(P,N): return np.c_[mix(sand,mid,ss(.30,.60,fbm(P,10))[:,None])*lit(N),np.ones(len(P))]
    legs6(legc,[(-.26,.66,-.52,Z+.16),(-.12,.78,-.16,Z+.20),(.04,.78,.24,Z+.20),(.18,.68,.62,Z+.16)],Z)
    ey=[ell((.055*s,-.40,Z+.155),(.030,.026,.026)) for s in(1,-1)]+[ell((.150*s,-.43,Z+.06),(.018,.016,.016)) for s in(1,-1)]; bone('head',(0,-.25,Z),'hips'); bone('jaw',(0,-.44,Z-.05),'head')
    def head(P,N): c=shell(P,N); e=np.minimum.reduce([a(P) for a in ey]); c[:,:3]=mix((.95,.24,.06),c[:,:3],ss(-.002,.005,e)[:,None]); return c
    group([(ell((0,-.24,Z+.03),(.235,.25,.130)),'head')]+[(a,'head') for a in ey],head,k=.018,h=.0145,tris=1300); group([(cap((.05*s,-.45,Z-.02),(.045*s,-.55,Z-.07),.045,.016),'jaw') for s in(1,-1)],shell,k=.01,h=.012,tris=300)
    bone('abd1',(0,.02,Z),'hips')
    def plates(P,N): f=(P[:,1]*8.2+.2)%1; c=shell(P,N); c[:,:3]=mix(c[:,:3],(.86,.50,.18),(ss(.80,.92,f)*ss(1.0,.95,f)*.85)[:,None]); return c
    group([(ell((0,.18,Z+.03),(.245,.40,.150)),'abd1'),(ell((0,.46,Z+.02),(.170,.18,.115)),'abd1')],plates,k=.06,mod=lambda P:.012*np.abs(np.sin((P[...,1]*8.2+.2)*pi)),h=.0165,tris=1500)
    T=[(0,.58,Z+.03),(0,.88,Z+.10),(0,1.10,Z+.34),(0,1.15,Z+.66),(0,1.00,Z+.94),(0,.72,Z+1.06)]; pr='abd1'
    for i in range(5): bone(f't{i}',T[i],pr); pr=f't{i}'
    bone('st',T[5],'t4'); q=[(cap(V(*T[i])+(V(*T[i+1])-V(*T[i]))*.10,V(*T[i])+(V(*T[i+1])-V(*T[i]))*.88,.098-.007*i,.086-.007*i),f't{i}') for i in range(5)]+[(ell(T[i],(.082-.005*i,)*3),f't{i}') for i in range(1,5)]
    group(q,shell,k=.012,h=.0155,tris=2200); group([(ell((0,.64,Z+1.05),(.088,.125,.095),(-14,0,0)),'st'),(cap((0,.55,Z+1.02),(0,.42,Z+.88),.050,.028),'st'),(cap((0,.42,Z+.88),(0,.40,Z+.72),.028,.003),'st')],lambda P,N:np.c_[mix((.12,.03,.03),mix((.60,.16,.05),(.92,.42,.10),ss(.3,.7,fbm(P,9))[:,None]),ss(Z+.78,Z+.98,P[:,2])[:,None])*lit(N),np.ones(len(P))],k=.03,h=.0125,tris=900)
    for s,n in((1,'L'),(-1,'R')):
        a,b,c=V(.17*s,-.34,Z),V(.50*s,-.52,Z+.12),V(.46*s,-.86,Z+.10); bone('arm.'+n,a,'hips'); bone('fore.'+n,b,'arm.'+n); bone('claw.'+n,c,'fore.'+n); bone('fin.'+n,V(.52*s,-1.06,Z+.10),'claw.'+n)
        group([(cap(a,b,.050,.060),'arm.'+n),(ell(b,(.070,)*3),'fore.'+n),(cap(b,c,.060,.055),'fore.'+n)],shell,k=.02,h=.015,tris=600)
        group([(ell((.46*s,-1.00,Z+.10),(.130,.185,.105)),'claw.'+n),(cap((.39*s,-1.10,Z+.10),(.33*s,-1.32,Z+.09),.056,.034),'claw.'+n),(cap((.33*s,-1.32,Z+.09),(.40*s,-1.44,Z+.08),.034,.006),'claw.'+n)],shell,k=.04,h=.0145,tris=900)
        group([(cap((.53*s,-1.08,Z+.10),(.57*s,-1.30,Z+.09),.050,.032),'fin.'+n),(cap((.57*s,-1.30,Z+.09),(.47*s,-1.45,Z+.08),.032,.006),'fin.'+n)],shell,k=.03,h=.0135,tris=420)
    q=lambda y=0,z=0,rx=0,t=0,**k:{'hips':(rx,0,0,0,y,z),**{f't{i}':(t,0,0) for i in range(5)},**lr({a.replace('_','.'):b for a,b in k.items()})}; op=dict(fin_L=(0,0,24)); up=dict(arm_L=(-26,0,8),claw_L=(-14,0,0),fin_L=(0,0,30))
    clip('Idle',76,[(0,q()),(19,q(0,.012,0,2.5,fin_L=(0,0,16))),(38,q(0,0,0,-1.5,fin_L=(0,0,2),arm_L=(-5,0,0))),(57,q(0,.012,0,2.5,fin_L=(0,0,18))),(76,q())],True)
    clip('Walk',26,[(0,q()),(13,q(0,.012,0,2)),(26,q())],True,gait(26,4)); clip('Run',14,[(0,q(0,.03,0,-5,**op)),(7,q(0,.05,2,-2,**op)),(14,q(0,.03,0,-5,**op))],True,gait(14,4,27))
    clip('Hit',56,[(0,q()),(12,q(.16,-.05,-6,-13,**up)),(17,q(.18,-.06,-8,-16,st=(-24,0,0),**up)),(22,q(-.34,.06,8,25,st=(36,0,0),arm_L=(4,0,-14))),(27,q(-.32,.04,7,23,st=(30,0,0),arm_L=(4,0,-12))),(40,q(-.05,0,0,4)),(56,q())])
    clip('Sweep',56,[(0,q()),(13,q(.14,.02,-6,-4,arm_L=(-20,0,34),fin_L=(0,0,42))),(18,q(.12,.02,-6,-4,arm_L=(-20,0,38),fin_L=(0,0,46))),(22,q(-.40,.0,5,0,arm_L=(0,0,-20),fin_L=(0,0,-6))),(28,q(-.38,.0,4,0,arm_L=(0,0,-18),fin_L=(0,0,-6))),(56,q())])
    clip('Raise',56,[(0,q()),(12,q(.05,.10,-15,6,**up)),(42,q(.05,.10,-15,6,**up)),(56,q())],False,lambda i:{**lr({'fin.L':(0,0,16*sin(i*1.5)*(12<i<42))}),'t4':(6*sin(i*1.9)*(12<i<42),0,0)})
    clip('Hurt',32,[(0,q()),(4,q(.24,.05,-14,-10,head=(-10,0,10),arm_L=(-20,0,20))),(13,q(.14,-.08,4,4)),(32,q())]); clip('Dodge',36,[(0,q()),(6,q(.0,-.08,0,-6)),(13,q(.46,.10,-6,-8)),(21,q(.34,-.06,2,4)),(36,q())])
    dd={**{f'leg{j}_L':(0,-34,0) for j in range(4)},**{f'shin{j}_L':(0,70,0) for j in range(4)},'arm_L':(10,0,-16)}; a=q(.2,.10,0,10,**dd); a['hips']=(8,96,0,.10,.20,-.06); b=q(.2,.10,0,16,**dd); b['hips']=(4,176,0,.14,.24,-.16)
    clip('Die',50,[(0,q()),(6,q(.24,.16,-22,-14,arm_L=(-40,0,20))),(18,a),(27,b),(50,b)])
def antlion():
    """the one at the bottom of the pit. Only what comes out of the sand: a thick bristly neck, a broad flat head with two bunches of eyes, two long hooked jaws with teeth on the inside, and four hooked feet that hold on to the slope. The origin is where the sand closes round it, facing -Y"""
    lit=lambda N:.58+.56*np.clip(N[:,2:3]*.5+.5,0,1); dark,mid,sand=(.13,.075,.05),(.40,.25,.14),(.78,.58,.36)
    bone('hips',(0,.20,-.30)); bone('neck',(0,.06,-.02),'hips'); bone('head',(0,-.10,.26),'neck')
    def shell(P,N): n=fbm(P,6); c=mix(mid,sand,ss(.42,.72,n+.16*N[:,2])[:,None]); c=mix(c,dark,(ss(.54,.72,fbm(P+3,11))*.8)[:,None]); return np.c_[c*(.78+.42*fbm(P,22))[:,None]*lit(N),np.ones(len(P))]
    AX=V(0,-.34,.94); AX=AX/np.linalg.norm(AX); up_=lambda P:(P-V(0,.10,-.20))@AX
    def ringed(P,N): c=shell(P,N); f=(up_(P)*7.5)%1; c[:,:3]=mix(c[:,:3],dark,(ss(.80,.97,f)+ss(.14,.0,f)*.8)[:,None]*.85); return c
    A=cap((0,.24,-.62),(0,.02,.10),.36,.27)
    group([(A,'hips'),(ell((0,.0,.12),(.27,.24,.19),(20,0,0)),'neck'),(ell((0,-.07,.25),(.175,.17,.13),(20,0,0)),'neck')],ringed,k=.08,mod=lambda P:-.020*np.abs(np.sin(up_(P)*7.5*pi))**.6+.010,h=.0215,tris=2600)
    ey=[ell((.268*s+.004*q*s,-.345-.052*q,.400+.020*q-.012*(q%2)),(.034,.034,.032)) for s in(1,-1) for q in(0,1,2)]
    def head(P,N):
        c=shell(P,N); c[:,:3]=mix(c[:,:3],dark,(ss(.05,.012,np.abs(np.abs(P[:,0])-.115+.10*(P[:,1]+.4)))*ss(.2,.7,N[:,2])*.85)[:,None]); c[:,:3]=mix(c[:,:3],dark,(ss(.022,.008,np.abs(P[:,0]))*ss(.2,.7,N[:,2])*.6)[:,None]); e=np.minimum.reduce([a(P) for a in ey]); c[:,:3]=mix((1.,.34,.04),c[:,:3],ss(-.002,.006,e)[:,None]); return c
    group([(ell((0,-.27,.345),(.262,.225,.118),(-22,0,0)),'head'),(ell((0,-.43,.405),(.275,.135,.088),(-22,0,0)),'head'),*[(ell((.20*s,-.38,.385),(.095,.13,.085),(-22,0,0)),'head') for s in(1,-1)]]+[(a,'head') for a in ey],head,k=.030,h=.0150,tris=1900)
    # the mouth: a dark gap between the roots of the jaws, and two feelers
    group([(ell((0,-.555,.415),(.120,.050,.030),(-22,0,0)),'head')],lambda P,N:np.c_[np.tile(V(.09,.025,.02),(len(P),1))*lit(N),np.ones(len(P))],k=.01,h=.0125,tris=220)
    for s,n in((1,'L'),(-1,'R')):
        J=[V(.195*s,-.520,.425),V(.400*s,-.700,.505),V(.485*s,-.965,.600),V(.420*s,-1.215,.680),V(.235*s,-1.400,.725),V(.045*s,-1.470,.735)]; R_=[.092,.082,.068,.052,.034,.004]; bone('mand.'+n,J[0],'head')
        def jaw(P,N): return np.c_[mix((.36,.15,.06),(.045,.028,.026),ss(-.68,-1.12,P[:,1])[:,None])*(.75+.5*fbm(P,14))[:,None]*(lit(N)+.45*np.clip(N[:,2:3],0,1)**6),np.ones(len(P))]
        teeth=[(cap(J[i]+(J[i+1]-J[i])*u,J[i]+(J[i+1]-J[i])*u+V(-.185*s,-.045,.0)*z,.034*z,.003),'mand.'+n) for i,u,z in((1,.05,.85),(1,.85,1.2),(2,.75,1.25),(3,.55,.8))]
        group([(cap(J[i],J[i+1],R_[i],R_[i+1]),'mand.'+n) for i in range(5)]+teeth,jaw,k=.018,h=.0135,tris=1500)
        group([(cap((.115*s,-.555,.385),(.165*s,-.735,.350),.030,.012),'head')],shell,k=.01,h=.0125,tris=140)
        # hooked feet, dug into the slope
        for i,(a,b_,c_) in enumerate((((.24,-.06,-.02),(.60,-.34,.27),(.86,-.62,-.16)),((.30,.12,-.06),(.80,.16,.25),(1.10,.10,-.18)))):
            a,b_,c_=[V(q[0]*s,q[1],q[2]) for q in(a,b_,c_)]; bone(f'leg{i}.{n}',a,'hips'); bone(f'shin{i}.{n}',b_,f'leg{i}.{n}')
            group([(cap(a,b_,.082,.060),f'leg{i}.{n}'),(cap(b_,c_,.058,.020),f'shin{i}.{n}'),(cap(b_,b_+V(.02*s,.02,.13),.030,.003),f'leg{i}.{n}'),(cap(b_+(c_-b_)*.45,b_+(c_-b_)*.45+V(.09*s,-.02,.05),.022,.003),f'shin{i}.{n}')],shell,k=.02,h=.0155,tris=560)
    # stiff bristles round the neck and the edge of the head
    sp=[]; r2=np.random.default_rng(3); C0,C1=V(0,.24,-.62),V(0,.02,.10)
    for u in(.62,.78,.94):
        for a in np.linspace(-2.3,2.3,11)+r2.uniform(-.08,.08,11):
            c=C0+(C1-C0)*u; o=V(sin(a),cos(a),.10); o=o/np.linalg.norm(o); r=.36+(.27-.36)*u; L=r2.uniform(.12,.22); sp.append((cap(c+o*(r-.03),c+o*(r-.03)+(o+V(0,0,.75))*L,.018,.003),'hips'))
    for s in(1,-1):
        for i in range(5): q=V(.235*s,-.12-.055*i,.33+.02*i); sp.append((cap(q,q+V(.13*s,.03,.10)*r2.uniform(.8,1.3),.014,.003),'head'))
    for k in range(0,len(sp),10): group(sp[k:k+10],lambda P,N:np.c_[np.tile(V(.13,.075,.05),(len(P),1))*lit(N),np.ones(len(P))],k=.004,h=.0125,tris=420)
    # y: forward is minus. z: how far it is out of the sand. n: neck, h: head (plus: down), m: jaws (plus: open), f: the feet
    def q(y=0,z=0,rx=0,n=0,h=0,m=0,t=0,yw=0,f=0,**k): return {'hips':(rx,0,yw,0,y,z),'neck':(n,0,yw*.6),'head':(h,t,yw*.4),**lr({'mand.L':(0,0,m)}),**lr({'leg0.L':(0,-10*f,8*f),'leg1.L':(0,-10*f,-6*f),'shin0.L':(0,8*f,0),'shin1.L':(0,8*f,0)})}
    clip('Idle',84,[(0,q(m=6)),(16,q(0,.02,0,-3,3,18,0,3,.3)),(34,q(0,-.01,0,2,-2,4,3,0,0)),(48,q(0,.02,0,-3,2,24,0,-4,.3)),(54,q(0,.02,0,-2,2,-8,0,-4,.3)),(60,q(0,.02,0,-3,2,18,0,-3,.2)),(84,q(m=6))],True)
    clip('Walk',30,[(0,q(m=8,yw=3)),(8,q(-.02,.05,-3,0,0,16,2,0,1)),(15,q(m=8,yw=-3)),(23,q(-.02,.05,-3,0,0,16,-2,0,1)),(30,q(m=8,yw=3))],True)
    clip('Run',16,[(0,q(-.05,.06,-6,-6,0,26,3,4,0)),(8,q(-.10,.12,-8,-4,0,34,-3,-4,1.4)),(16,q(-.05,.06,-6,-6,0,26,3,4,0))],True)
    clip('Hit',58,[(0,q(m=6)),(12,q(.16,-.16,-10,-20,-12,40)),(18,q(.20,-.20,-12,-26,-16,48)),(22,q(-.52,.26,22,20,14,-13,0,0,1.6)),(27,q(-.48,.22,20,18,12,-11,0,0,1.2)),(38,q(-.10,.04,4,2,0,10)),(58,q(m=6))])
    clip('Sweep',58,[(0,q(m=6)),(12,q(.06,-.08,-6,-10,-6,44,0,26)),(18,q(.08,-.08,-6,-12,-8,48,0,34)),(22,q(-.44,.16,16,14,12,-13,-14,-10,1.6)),(28,q(-.40,.12,14,12,10,-11,-12,-18,1.2)),(42,q(-.06,.02,2,0,0,10,0,-6)),(58,q(m=6))])
    clip('Chomp',84,[(0,q(m=6)),(10,q(.14,-.22,-12,-22,-14,46)),(18,q(.18,-.26,-14,-28,-18,50)),(23,q(-.30,.20,16,14,12,-5,0,0,1.6)),(29,q(-.22,.30,0,-14,-10,-4,8,10,1)),(36,q(-.26,.26,4,-8,-8,-6,-10,-12,1)),(43,q(-.22,.30,0,-14,-10,-4,9,10,1)),(50,q(-.26,.26,4,-8,-8,-6,-8,-9,1)),(58,q(-.22,.28,0,-13,-10,-5)),(84,q(-.20,.26,0,-12,-10,-4))])
    # with somebody between its jaws: it chews, shakes and pulls
    clip('Hold',64,[(0,q(-.20,.26,0,-12,-10,-4)),(10,q(-.20,.29,0,-15,-12,2,5,5,.4)),(16,q(-.22,.24,2,-10,-8,-6,-3,-3,0)),(28,q(-.20,.28,0,-14,-11,1,-7,-7,.4)),(34,q(-.22,.24,2,-9,-8,-6,4,3,0)),(46,q(-.18,.20,0,-8,-8,-1,0,2,.6)),(52,q(-.22,.30,0,-16,-12,-6,2,0,0)),(64,q(-.20,.26,0,-12,-10,-4))],True)
    clip('Raise',60,[(0,q(m=6)),(10,q(.04,-.20,6,10,8,2)),(16,q(.02,-.22,8,12,10,-6)),(22,q(-.06,.42,-6,-30,-26,46,0,0,2)),(28,q(-.05,.40,-6,-28,-24,40,8,6,1.6)),(34,q(-.05,.41,-6,-29,-25,46,-8,-6,1.8)),(60,q(m=6))])
    clip('Hurt',34,[(0,q(m=6)),(4,q(.20,-.06,-14,-24,-16,38,14,8,1.4)),(14,q(.10,-.12,2,6,6,4,-4,0,.4)),(34,q(m=6))]); clip('Dodge',38,[(0,q()),(7,q(.04,-.44,4,14,10,-8)),(20,q(.03,-.40,4,12,10,-6)),(38,q(m=6))])
    clip('Die',62,[(0,q()),(6,q(.10,.34,-16,-34,-26,50,10,8,2.2)),(16,q(.02,.30,-6,-20,-20,20,-22,-16,1.6)),(26,q(-.06,.20,10,14,10,44,18,12,1.2)),(38,q(-.10,.02,24,30,20,30,26,6,.6)),(62,q(-.12,-.44,30,38,24,16,30,4,0))])
def horse():
    """a riding horse with a saddle. It is as tall as a real one: 1.50 m at the withers. Gaits are written leg by leg: phase, swing, and how far the joints fold while the hoof is in the air"""
    lit=lambda N:.60+.54*np.clip(N[:,2:3]*.5+.5,0,1); bay,deep,blk,cream=(.44,.20,.085),(.27,.115,.05),(.055,.042,.045),(.90,.84,.74)
    bone('hips',(0,.10,1.16)); bone('chest',(0,-.20,1.20),'hips'); bone('neck1',(0,-.50,1.34),'chest'); bone('neck2',(0,-.74,1.66),'neck1'); bone('head',(0,-.94,1.97),'neck2'); bone('jaw',(0,-1.02,1.86),'head')
    for s,n in((1,'L'),(-1,'R')): bone('ear.'+n,(.055*s,-.93,2.08),'head')
    eyes=[ell((.088*s,-1.085,1.925),(.022,.030,.030)) for s in(1,-1)]; nost=[ell((.046*s,-1.425,1.645),(.016,.018,.022)) for s in(1,-1)]
    def coat(P,N):
        n=fbm(P,5); c=mix(bay,deep,(ss(.42,.75,n)*.55)[:,None]); c=mix(c,deep,(ss(1.02,.86,P[:,2])*.6)[:,None]); c=mix(c,(.56,.30,.15),(ss(.0,-.8,N[:,2])*ss(.85,1.0,P[:,2])*.55)[:,None]); return np.c_[c*(.90+.18*fbm(P,24))[:,None]*lit(N),np.ones(len(P))]
    group([(ell((0,-.36,1.17),(.255,.34,.335)),'chest'),(ell((0,.05,1.13),(.265,.46,.305)),'hips'),(ell((0,.46,1.20),(.262,.34,.315)),'hips'),(ell((0,-.30,1.40),(.10,.28,.12)),'chest'),
        *[(ell((.145*s,-.42,1.08),(.125,.20,.30)),'chest') for s in(1,-1)],*[(ell((.150*s,.50,1.06),(.130,.23,.31)),'hips') for s in(1,-1)],
        (cap((0,-.47,1.28),(0,-.72,1.62),.205,.150),'neck1'),(cap((0,-.72,1.62),(0,-.93,1.93),.150,.108),'neck2')],coat,k=.10,h=.026,tris=4200,soft=.09)
    def face(P,N):
        c=coat(P,N); c[:,:3]=mix(c[:,:3],cream,(ss(.040,.018,np.abs(P[:,0])+.02*(fbm(P,14)-.5))*ss(-1.0,-1.06,P[:,1])*ss(1.66,1.72,P[:,2]))[:,None]); c[:,:3]=mix(c[:,:3],(.12,.085,.08),ss(1.74,1.63,P[:,2])[:,None]*.85); e=np.minimum.reduce([a(P) for a in eyes]); c[:,:3]=mix((.035,.020,.018),c[:,:3],ss(-.002,.006,e)[:,None]); g=np.minimum.reduce([ell((.094*s,-1.095,1.938),(.007,.007,.007))(P) for s in(1,-1)]); c[:,:3]=mix((.95,.93,.9),c[:,:3],ss(-.001,.004,g)[:,None]); q=np.minimum.reduce([a(P) for a in nost]); c[:,:3]=mix((.03,.02,.02),c[:,:3],ss(-.004,.008,q)[:,None]); return c
    group([(ell((0,-1.01,1.93),(.098,.150,.135),(-30,0,0)),'head'),(cap((0,-1.10,1.88),(0,-1.36,1.68),.092,.066),'head'),(ell((0,-1.39,1.655),(.066,.066,.062)),'head'),(ell((0,-1.03,1.80),(.072,.11,.10)),'head'),*[(a,'head') for a in eyes]],face,k=.055,h=.0165,tris=2000,soft=.03,mod=lambda P:.006*np.exp(-(np.minimum.reduce([a(P) for a in nost])/.012)**2))
    group([(cap((0,-1.14,1.755),(0,-1.34,1.615),.050,.036),'jaw')],face,k=.02,h=.015,tris=300)
    for s,n in((1,'L'),(-1,'R')): group([(cap((.052*s,-.945,2.05),(.066*s,-.965,2.13),.030,.026),'ear.'+n),(cap((.066*s,-.965,2.13),(.062*s,-.975,2.205),.026,.004),'ear.'+n)],coat,k=.012,h=.0115,tris=240)
    # legs: black below the knee, two white socks, dark hooves
    for s,n in((1,'L'),(-1,'R')):
        x=.155*s; bone('fu.'+n,(x,-.44,1.06),'chest'); bone('fk.'+n,(x,-.45,.60),'fu.'+n); bone('fp.'+n,(x,-.45,.20),'fk.'+n); bone('ht.'+n,(x,.50,1.08),'hips'); bone('hg.'+n,(x,.40,.84),'ht.'+n); bone('hc.'+n,(x,.67,.58),'hg.'+n); bone('hp.'+n,(x,.65,.20),'hc.'+n)
        def leg(P,N,sock=n=='L'):
            c=coat(P,N); c[:,:3]=mix(c[:,:3],np.array(blk)*lit(N),ss(.72,.46,P[:,2])[:,None]); 
            if sock: c[:,:3]=mix(c[:,:3],np.array(cream)*lit(N),(ss(.30,.27,P[:,2]+.03*(fbm(P,16)-.5)))[:,None])
            c[:,:3]=mix(c[:,:3],np.array((.16,.125,.11))*lit(N)*(.8+.4*fbm(P*V(1,1,6),9))[:,None],ss(.088,.080,P[:,2])[:,None]); return c
        hoof=lambda y,b:[(cap((x,y-.055,.125),(x,y-.075,.062),.044,.054),b),(cap((x,y-.075,.062),(x,y-.082,.030),.056,.066),b)]
        group([(cap((x,-.43,1.02),(x,-.45,.62),.098,.056),'fu.'+n),(ell((x,-.455,.60),(.056,.058,.068)),'fk.'+n),(cap((x,-.45,.58),(x,-.45,.22),.043,.037),'fk.'+n),(ell((x,-.445,.20),(.046,.050,.046)),'fp.'+n),(cap((x,-.45,.19),(x,-.50,.115),.037,.038),'fp.'+n),*hoof(-.45,'fp.'+n)],leg,k=.022,h=.0165,tris=1100,cut=lambda P:-P[...,2]+.002)
        group([(cap((x,.48,1.04),(x,.42,.84),.150,.110),'ht.'+n),(cap((x,.42,.84),(x,.65,.60),.105,.052),'hg.'+n),(ell((x,.67,.585),(.048,.062,.064)),'hc.'+n),(cap((x,.665,.56),(x,.65,.22),.044,.038),'hc.'+n),(ell((x,.655,.20),(.046,.050,.046)),'hp.'+n),(cap((x,.65,.19),(x,.60,.115),.037,.038),'hp.'+n),*hoof(.65,'hp.'+n)],leg,k=.024,h=.0165,tris=1200,cut=lambda P:-P[...,2]+.002)
    # mane, forelock and tail: strands that lie against each other
    def hair(P,N): n=fbm(P*V(5,1.2,1.2),7); return np.c_[mix(blk,(.17,.115,.095),ss(.35,.75,n)[:,None])*lit(N),np.ones(len(P))]
    L=[]
    for i in range(9):
        t=i/8; y=-.36-.56*t; z=1.50+.60*t-.05*sin(pi*t); b='neck1' if t<.5 else 'neck2'; L+=[(cap((.0,y+.02,z),(.075+.02*(i%2),y+.045,z-.13),.036,.030),b),(cap((.075+.02*(i%2),y+.045,z-.13),(.118+.012*(i%3),y+.02+.02*(i%2),z-.30-.03*(i%2)),.030,.008),b)]
    group(L,hair,k=.022,h=.0165,tris=1500); group([(cap((0,-.96,2.10),(.010,-1.09,2.045),.032,.026),'head'),(cap((.010,-1.09,2.045),(.018,-1.185,1.93),.026,.005),'head')],hair,k=.015,h=.0125,tris=260)
    T=[(0,.76,1.36),(0,.91,1.22),(0,.97,.98),(0,.96,.72)]; pr='hips'
    for i,p in enumerate(T): bone(f'tl{i}',p,pr); pr=f'tl{i}'
    group([(cap(T[0],T[1],.045,.062),'tl0'),(cap(T[1],T[2],.062,.085),'tl1'),(cap(T[2],T[3],.085,.075),'tl2'),(cap(T[3],(0,.93,.46),.075,.012),'tl3')],hair,k=.03,h=.018,tris=900,soft=.05)
    # tack: a woven blanket, the saddle with its two flaps, girth, stirrups, bridle
    red=lambda P,N:np.c_[np.where((np.abs(np.abs(P[:,0:1])-.255)<.016)|(np.abs(P[:,1:2]+.02)>.325),np.array([[.92,.70,.24]]),np.array([[.60,.10,.12]]))*(.85+.3*fbm(P,40))[:,None]*lit(N),np.ones(len(P))]
    lea=lambda P,N:np.c_[mix((.30,.135,.055),(.46,.235,.10),ss(.3,.7,fbm(P,11))[:,None])*lit(N),np.ones(len(P))]
    body=lambda P:np.minimum(ell((0,.05,1.13),(.265,.46,.305))(P),np.minimum(ell((0,-.36,1.17),(.255,.34,.335))(P),ell((0,-.30,1.40),(.10,.28,.12))(P)))
    group([(lambda P:np.abs(body(P)-.022)-.012,'hips')],red,cut=lambda P:np.maximum(np.maximum(np.abs(P[...,1]+.02)-.36,1.12-P[...,2]),np.abs(P[...,0])-.32),h=.0185,tris=1500)
    group([(ell((0,.0,1.475),(.135,.25,.050)),'hips'),(ell((0,.215,1.535),(.140,.060,.060)),'hips'),(cap((0,-.205,1.475),(0,-.235,1.585),.050,.026),'hips'),*[(ell((.205*s,-.01,1.36),(.075,.20,.155),(0,-38*s,0)),'hips') for s in(1,-1)]],lea,k=.05,h=.0165,tris=1500)
    for s,n in((1,'L'),(-1,'R')):
        bone('sr.'+n,(.285*s,-.02,1.30),'hips'); group([(cap((.285*s,-.02,1.32),(.305*s,-.02,.93),.016,.013),'sr.'+n)],lea,k=.01,h=.010,tris=160)
        group([(cap((.305*s,-.02,.93),(.255*s,-.02,.82),.010),'sr.'+n),(cap((.305*s,-.02,.93),(.360*s,-.02,.82),.010),'sr.'+n),(cap((.25*s,-.02,.815),(.365*s,-.02,.815),.014),'sr.'+n)],lambda P,N:np.c_[np.ones((len(P),3))*V(.80,.66,.34)*lit(N),np.ones(len(P))],k=.006,h=.008,tris=240)
    hd=lambda P:np.minimum(cap((0,-1.10,1.88),(0,-1.36,1.68),.092,.066)(P),ell((0,-1.01,1.93),(.098,.150,.135),(-30,0,0))(P)); ax=nz(V(0,-.26,-.20)); band=lambda c,w:(lambda P:np.maximum(np.abs(hd(P)-.012)-.007,np.abs((P-V(*c))@ax)-w))
    group([(band((0,-1.27,1.75),.012),'head')],lea,h=.0095,tris=420); group([(band((0,-1.02,1.94),.012),'head')],lea,h=.0100,tris=460)
    for s in(1,-1): group([(cap((.094*s,-1.05,1.90),(.083*s,-1.27,1.735),.009),'head')],lea,h=.008,tris=120); group([(cap((.080*s,-1.30,1.705),(.150*s,-.80,1.52),.008),'neck2'),(cap((.150*s,-.80,1.52),(.055*s,-.30,1.60),.008),'neck1')],lea,k=.005,h=.008,tris=260)
    # ---- movement. +x turns a hanging leg backwards
    def step(ph,sw,fold,front,duty):
        ph=ph%1
        if ph<duty: a=-sw+2*sw*ph/duty; f=0
        else: u=(ph-duty)/(1-duty); a=sw-2*sw*(u*u*(3-2*u)); f=sin(pi*u)**1.15
        return a,f
    def gait4(L_,P4,sf,sh,fold,duty,hoofs=1.):
        def o(i):
            t=i/L_; q={}
            for n,front,ph in P4:
                a,f=step(t+ph,sf if front else sh,fold,front,duty)
                if front: q['fu.'+n]=(a-fold*.42*f,0,0); q['fk.'+n]=(fold*1.35*f,0,0); q['fp.'+n]=(fold*.75*f*hoofs+max(0,a)*.25,0,0)
                else: q['ht.'+n]=(a*.85-fold*.42*f,0,0); q['hg.'+n]=(a*.15+fold*.78*f,0,0); q['hc.'+n]=(-fold*.62*f,0,0); q['hp.'+n]=(fold*.80*f*hoofs+max(0,a)*.25,0,0)
            return q
        return o
    tail=lambda i,L_,k,l:{f'tl{j}':(l*(1-.2*j)+k*.35*sin(2*pi*i/L_*2-j*.7),0,k*sin(2*pi*i/L_-j*.8)) for j in range(4)}
    def both(*F): return lambda i:{k:v for f in F for k,v in f(i).items()}
    q=lambda **k:{a.replace('_','.'):b for a,b in k.items()}
    clip('Idle',120,[(0,q()),(30,q(neck1=(3,0,0),head=(-2,0,0),chest=(1,0,0))),(60,q(neck1=(1,0,5),head=(0,0,8),ear_L=(0,0,-24))),(90,q(neck1=(4,0,1),head=(-3,0,0),ear_R=(0,0,26))),(120,q())],True,lambda i:{**tail(i,120,9,0),'hg.R':(6,0,0),'ht.R':(-7,0,0),'hc.R':(-9,0,0),'hp.R':(18,0,0)})
    clip('Graze',150,[(0,q(neck1=(58,0,0),neck2=(38,0,0),head=(-30,0,0))),(40,q(neck1=(60,0,5),neck2=(39,0,3),head=(-32,0,5))),(85,q(neck1=(57,0,-4),neck2=(38,0,-3),head=(-29,0,-4))),(150,q(neck1=(58,0,0),neck2=(38,0,0),head=(-30,0,0)))],True,lambda i:{**tail(i,75,12,0),'jaw':(5+5*sin(i*2*pi/15),0,0)})
    clip('Walk',36,[(0,q(neck1=(4,0,0))),(9,q(neck1=(-1,0,0),hips=(0,0,0,0,0,.012))),(18,q(neck1=(4,0,0))),(27,q(neck1=(-1,0,0),hips=(0,0,0,0,0,.012))),(36,q(neck1=(4,0,0)))],True,both(gait4(36,(('L',False,0),('L',True,.75),('R',False,.5),('R',True,.25)),19,20,38,.62),lambda i:tail(i,36,7,0)))
    clip('Run',17,[(0,q(hips=(-5,0,0,0,0,.02),neck1=(8,0,0),head=(6,0,0))),(5,q(hips=(1,0,0,0,0,.09),neck1=(16,0,0),head=(-2,0,0),chest=(3,0,0))),(10,q(hips=(6,0,0,0,0,.05),neck1=(19,0,0),head=(-4,0,0),chest=(4,0,0))),(14,q(hips=(1,0,0,0,0,-.01),neck1=(10,0,0),head=(3,0,0))),(17,q(hips=(-5,0,0,0,0,.02),neck1=(8,0,0),head=(6,0,0)))],True,both(gait4(17,(('L',False,.0),('R',False,.88),('L',True,.62),('R',True,.48)),43,38,66,.34),lambda i:{**tail(i,17,8,42),'sr.L':(9*sin(2*pi*i/17),0,0),'sr.R':(9*sin(2*pi*i/17),0,0)}))
    clip('Raise',64,[(0,q()),(10,q(hips=(5,0,0,0,0,-.05),neck1=(12,0,0))),(24,q(hips=(-30,0,0,0,.12,.14),neck1=(-8,0,0),head=(10,0,0),fu_L=(-50,0,0),fk_L=(82,0,0),fu_R=(-34,0,0),fk_R=(66,0,0),fp_L=(30,0,0),fp_R=(30,0,0),ht_L=(27,0,0),ht_R=(27,0,0),jaw=(16,0,0))),(40,q(hips=(-28,0,0,0,.12,.13),neck1=(-6,0,0),head=(12,0,0),fu_L=(-32,0,0),fk_L=(64,0,0),fu_R=(-52,0,0),fk_R=(84,0,0),fp_L=(30,0,0),fp_R=(30,0,0),ht_L=(25,0,0),ht_R=(25,0,0),jaw=(12,0,0))),(54,q(hips=(4,0,0,0,0,-.04),neck1=(8,0,0))),(64,q())],False,lambda i:tail(i,64,10,14*ss(8,24,i)*ss(60,44,i)))
def cobra():
    # two flat coils on the ground, then the neck stands up and carries a hood that can open (bone hood, scaled across) and a head with a real jaw
    lit=lambda N:.60+.54*np.clip(N[:,2:3]*.5+.5,0,1); back,dk,gold,cream=(.05,.30,.31),(.02,.10,.13),(.86,.60,.16),(.93,.82,.55)
    C=[]; W=[]; n=26
    for i in range(n):
        t=i/(n-1); a=-pi*.50+t*pi*3.55; r=.56-.27*ss(.30,.80,t); C.append(V(r*cos(a),.12+r*sin(a),.095+.175*ss(.42,.72,t))); W.append(.020+.105*ss(0,.42,t))
    up=[(.02,.36,.36),(0,.36,.58),(0,.27,.82),(0,.13,1.04),(0,.00,1.24),(0,-.08,1.40)]; C+=[V(*c) for c in up]; W+=[.128,.122,.112,.104,.098,.094]
    bone('hips',(0,.20,.10)); bone('tail',C[5],'hips'); N0=n; pr='hips'
    for k in range(1,6): bone(f's{k}',C[N0+k-1],pr); pr=f's{k}'
    bone('head',C[-1],'s5'); bone('jaw',(0,-.13,1.41),'head'); bone('hood',(0,.10,1.10),'s4'); bone('tongue',(0,-.36,1.415),'head')
    seg=np.array(C); arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(seg,axis=0),axis=1))]
    def along(P):
        d=np.full(P.shape[:-1],9.); t_=np.zeros(P.shape[:-1])
        for i in range(len(C)-1): D=C[i+1]-C[i]; L=D@D; t=np.clip(((P-C[i])@D)/L,0,1); e=np.linalg.norm(P-C[i]-t[...,None]*D,axis=-1)-(W[i]+(W[i+1]-W[i])*t); t_=np.where(e<d,arc[i]+t*sqrt(L),t_); d=np.minimum(d,e)
        return t_
    def scales(P,N,t):
        an=np.arctan2(N[:,0],-N[:,1]+.3*N[:,2]); q=np.abs(np.sin(t*46+an*5))*np.abs(np.sin(t*46-an*5)); return .80+.34*ss(.10,.75,q)
    def belly(P): return ss(.30,.72,-0*P[:,0])
    def skin(P,N):
        t=along(P); hi=P[:,2]; c=mix(back,dk,ss(.35,.70,fbm(P,5))[:,None]); band=ss(.55,.68,np.sin(t*9.5)*.5+.5); c=mix(c,gold,(band*.62*ss(.2,-.5,-N[:,2]-.2*(hi<.4)))[:,None])
        front=np.where(hi>.42,ss(.10,.62,-N[:,1]*.90-N[:,2]*.25),ss(.25,.75,-N[:,2])); f=(t*17)%1; bl=mix(cream,gold,ss(.62,.95,f)[:,None])*(1-.40*ss(.80,.95,f)*ss(1.01,.97,f))[:,None]
        c=c*scales(P,N,t)[:,None]; return np.c_[mix(c,bl,front[:,None])*lit(N),np.ones(len(P))]
    B=lambda i:'tail' if i<5 else 'hips' if i<N0 else f's{min(5,i-N0+1)}'
    group([(cap(C[i],C[i+1],W[i],W[i+1]),B(i)) for i in range(N0+1)],skin,k=.018,h=.0165,tris=2600)
    group([(cap(C[i],C[i+1],W[i],W[i+1]),B(i)) for i in range(N0-1,len(C)-1)],skin,k=.035,h=.0150,tris=1500)
    # the hood: a flat shield behind the neck, thin at the rim, with two rings painted on the back
    hd=ell((0,.055,1.115),(.375,.060,.335),(24,0,0)); hd2=ell((0,-.005,1.30),(.235,.055,.170),(24,0,0))
    def hood(P,N):
        c=mix(back,dk,ss(.35,.70,fbm(P,5))[:,None])*scales(P,N,P[:,2])[:,None]; e=np.hypot(np.abs(P[:,0])-.155,(P[:,2]-1.17)*.9); ring=ss(.030,.018,np.abs(e-.070)); dot=ss(.040,.028,e); c=mix(c,gold,ring[:,None]); c=mix(c,(.80,.16,.08),dot[:,None])
        f=(P[:,2]*14)%1; mid=ss(.17,.10,np.abs(P[:,0])); fr=mix((.10,.40,.38),(.70,.42,.12),ss(.30,.10,np.abs(P[:,0]))[:,None]); fr=mix(fr,mix(cream,gold,ss(.6,.95,f)[:,None]),mid[:,None]); fr=mix(fr,gold,(ss(.27,.34,np.hypot(P[:,0],(P[:,2]-1.12)*1.05))*.8)[:,None])
        return np.c_[mix(c,fr,ss(-.05,.25,-N[:,1])[:,None])*lit(N),np.ones(len(P))]
    group([(hd,'hood'),(hd2,'hood')],hood,k=.05,h=.0150,tris=1300)
    ey=[ell((.098*s,-.235,1.485),(.022,.032,.026)) for s in(1,-1)]
    def head(P,N):
        c=mix(back,dk,ss(.4,.75,fbm(P,8))[:,None])*scales(P,N,P[:,1])[:,None]; c=mix(c,gold,(ss(.026,.012,np.abs(np.abs(P[:,0])-.055-.10*(P[:,1]+.40)))*ss(.3,.7,N[:,2])*.85)[:,None]); c=mix(c,cream,(ss(1.435,1.405,P[:,2])*ss(.3,-.2,N[:,2]))[:,None])
        e=np.minimum(ey[0](P),ey[1](P)); c=mix((1.25,.62,.05),c,ss(-.002,.004,e)[:,None]); sl=ss(.007,.003,np.abs(P[:,1]+.240))*ss(.004,-.002,e); c=mix(c,(.02,.01,.01),sl[:,None]); return np.c_[c*lit(N),np.ones(len(P))]
    group([(ell((0,-.150,1.455),(.128,.150,.078)),'head'),(ell((0,-.315,1.440),(.082,.115,.050)),'head'),(cap((.078*1,-.19,1.505),(.070,-.29,1.488),.022,.016),'head'),(cap((-.078,-.19,1.505),(-.070,-.29,1.488),.022,.016),'head'),(ey[0],'head'),(ey[1],'head')],head,k=.030,h=.0100,tris=1500)
    red=lambda P,N:np.c_[mix((.72,.12,.13),(.86,.70,.42),ss(-.1,-.5,N[:,2])[:,None])*lit(N),np.ones(len(P))]
    group([(ell((0,-.215,1.388),(.098,.120,.026)),'jaw'),(ell((0,-.325,1.392),(.064,.085,.020)),'jaw')],red,k=.03,h=.0095,tris=520)
    ivory=lambda P,N:np.c_[np.tile((.97,.93,.82),(len(P),1))*lit(N),np.ones(len(P))]
    group([(cap((.046*s,-.375,1.415),(.044*s,-.352,1.315),.013,.002),'head') for s in(1,-1)],ivory,k=.002,h=.0065,tris=260)
    group([(cap((0,-.36,1.412),(0,-.50,1.405),.009,.008),'tongue')]+[(cap((0,-.50,1.405),(.035*s,-.58,1.40),.008,.003),'tongue') for s in(1,-1)],lambda P,N:np.tile((.80,.07,.12,1.),(len(P),1)),k=.004,h=.0060,tris=240)
    def q(y=0,z=0,b=0,hd=.62,o=3,r=0,h=0,tg=.05,a1=0,tl=0,sy=1):
        d={'hips':(0,0,r*.4,0,y,z,1,sy,1),'hood':(0,0,0,0,0,0,hd,1,.82+.18*hd),'jaw':(o,0,0),'tongue':(0,0,0,0,0,0,1,max(tg,.02),1),'head':(h-3.0*b,0,r*.6),'tail':(0,0,tl)}
        for k in range(1,6): d[f's{k}']=(b+(a1 if k==1 else 0),0,r)
        return d
    flick=lambda i,*f:max([max(0,1-abs(i-x)/3.) for x in f])
    tong=lambda *f:(lambda i:{'tongue':(8*sin(i*2.2),0,0,0,0,0,1,1+18*flick(i,*f),1)})
    clip('Idle',84,[(0,q(0,0,0)),(21,q(0,0,1.5,.72,3,3.5,0,.05,0,6)),(42,q(0,0,-1,.60)),(63,q(0,0,1.5,.74,3,-3.5,0,.05,0,-6)),(84,q(0,0,0))],True,tong(12,17,54,59))
    w=lambda i,L,a:{f's{k}':(0,0,a*sin(2*pi*i/L-k*.9)) for k in range(1,6)}
    clip('Walk',28,[(0,q(0,0,4,.4,3,0,0,.05,4,-10,1.06)),(14,q(0,0,5,.4,3,0,0,.05,4,10,1.12)),(28,q(0,0,4,.4,3,0,0,.05,4,-10,1.06))],True,lambda i:{**w(i,28,5),'hips':(0,0,7*sin(2*pi*i/28))})
    clip('Run',18,[(0,q(0,-.02,9,.32,3,0,4,.05,10,-16,1.16)),(9,q(0,-.02,10,.32,3,0,4,.05,10,16,1.28)),(18,q(0,-.02,9,.32,3,0,4,.05,10,-16,1.16))],True,lambda i:{**w(i,18,7),'hips':(0,0,9*sin(2*pi*i/18))})
    clip('Hit',56,[(0,q()),(11,q(.10,0,-9,1.15,8,0,-6)),(17,q(.13,0,-12,1.22,32,0,-14)),(20,q(-.02,0,2,1.1,46,0,-22)),(22,q(-.26,0,17,.85,40,0,-14)),(24,q(-.27,0,18,.80,10,0,-4)),(29,q(-.22,0,15,.75,4,0,0)),(40,q(-.02,0,-2,.8)),(56,q())])
    clip('Raise',56,[(0,q()),(12,q(.02,.02,-6,1.32,34,0,-10,.05)),(42,q(.02,.02,-6,1.32,34,0,-10,.05)),(56,q())],False,lambda i:{'tongue':(9*sin(i*2.4),0,0,0,0,0,1,1+18*(14<i<41)*(sin(i*1.3)>-.2),1),'s2':(0,0,5*sin(i*.55)*(10<i<44)),'s4':(0,0,-5*sin(i*.55)*(10<i<44)),'tail':(0,0,14*sin(i*2.6)*(12<i<42))})
    clip('Hurt',32,[(0,q()),(4,q(.10,0,-13,.9,30,8,-8)),(13,q(.05,0,6,.5,8,-5,6)),(32,q())]); clip('Dodge',36,[(0,q()),(7,q(.10,0,-13,.4,3,14,0,.05,-14)),(20,q(.10,0,-12,.4,3,16,0,.05,-14)),(36,q())])
    clip('Die',50,[(0,q()),(7,q(.06,0,-14,1.2,40,6,-14)),(17,q(0,0,8,.7,24,14,10,.05,14)),(27,q(-.06,-.02,20,.35,14,20,6,8,25)),(32,q(-.06,-.02,18.5,.35,18,20,6,12,25)),(50,q(-.06,-.02,19.5,.35,14,20,6,12,25))])
def worm():
    lit=lambda N:.60+.55*np.clip(N[:,2:3]*.5+.5,0,1); C=[V(0,.26,-.05),V(0,.36,.34),V(0,.34,.72),V(0,.20,1.06),V(0,-.03,1.30),V(0,-.32,1.40)]; bone('hips',(0,.26,.0)); pr='hips'
    for i in range(1,5): bone(f's{i}',C[i],pr); pr=f's{i}'
    bone('head',C[5],'s4'); arc=np.r_[0,np.cumsum([np.linalg.norm(b-a) for a,b in zip(C,C[1:])])]
    def along(P):
        d=np.full(P.shape[:-1],9.); t_=np.zeros(P.shape[:-1])
        for i in range(5): D=C[i+1]-C[i]; t=np.clip(((P-C[i])@D)/(D@D),0,1); e=np.linalg.norm(P-C[i]-t[...,None]*D,axis=-1); t_=np.where(e<d,arc[i]+t*np.linalg.norm(D),t_); d=np.minimum(d,e)
        return t_
    def skin(P,N):
        t=along(P); f=(t*8.5)%1; bl=ss(.2,-.6,N[:,1])*ss(.5,-.3,N[:,2]); c=mix((.50,.25,.17),(.72,.42,.26),ss(.3,.7,fbm(P,6))[:,None]); c=mix(c,(.90,.70,.48),(ss(.1,.8,-N[:,1])*.7)[:,None]); c=c*(1-.50*ss(.76,.92,f)*ss(1.01,.95,f))[:,None]; sp=ss(.66,.74,noise(P*22)); c=mix(c,(.28,.12,.10),(sp*.55)[:,None]); return np.c_[mix(c,(.78,.62,.42),(ss(.30,.0,P[:,2])*.7)[:,None])*lit(N),np.ones(len(P))]
    w=[.33,.31,.285,.265,.25,.235]; B=['hips','s1','s2','s3','s4']; group([(cap(C[i],C[i+1],w[i],w[i+1]),B[i]) for i in range(5)]+[(ell((0,-.36,1.41),(.245,.13,.245)),'head')],skin,k=.05,mod=lambda P:.026*np.abs(np.sin(along(P)*8.5*pi)),h=.020,tris=3600)
    sp=[(cap(C[i]+(C[i+1]-C[i])*u+V(0,.24,.10 if i>2 else .02),C[i]+(C[i+1]-C[i])*u+V(0,.36+.04*(i<3),.30 if i>2 else .12),.036,.004),B[i]) for i,u in((1,.3),(2,.0),(2,.6),(3,.2),(3,.8),(4,.5))]; group(sp,lambda P,N:np.c_[np.tile((.26,.13,.10),(len(P),1))*lit(N),np.ones(len(P))],k=.004,h=.0125,tris=700)
    # the mouth: a red throat with rings of teeth and four jaws that open like a flower
    group([(ell((0,-.475,1.42),(.170,.030,.170)),'head')],lambda P,N:np.c_[mix((.10,.01,.02),(.72,.12,.12),ss(.04,.17,np.hypot(P[:,0],P[:,2]-1.42))[:,None]),np.ones(len(P))],h=.014,tris=400)
    for j in range(4):
        a=pi/4+j*pi/2; u=V(cos(a),0,sin(a)); c=V(0,-.44,1.42)+u*.20; bone(f'jaw{j}',c,'head'); tip=V(0,-.74,1.42)+u*.045; md=(c+tip)/2+u*.075+V(0,-.02,0)
        def jw(P,N,u=u): i=(N@u); return np.c_[mix((.74,.16,.15),(.52,.26,.18),ss(-.25,.15,i)[:,None])*lit(N),np.ones(len(P))]
        group([(cap(c,md,.088,.072),f'jaw{j}'),(cap(md,tip,.072,.014),f'jaw{j}')],jw,k=.03,h=.0145,tris=520)
        group([(cap(md-u*.05+(tip-md)*v-V(0,0,0),md-u*.115+(tip-md)*v+V(0,-.02,0),.017,.003),f'jaw{j}') for v in(-.5,-.1,.35)]+[(cap(c-u*.05+V(0,-.02,0),c-u*.11+V(0,-.07,0),.018,.003),'head')],lambda P,N:np.c_[np.tile((.95,.90,.76),(len(P),1))*lit(N),np.ones(len(P))],k=.003,h=.0095,tris=320)
    def q(y=0,z=0,b=0,o=0,r=0,h=0):
        d={'hips':(0,0,r*.3,0,y,z),**{f's{i}':(b,0,r) for i in range(1,5)},'head':(h,0,r)}
        for j in range(4): a=pi/4+j*pi/2; d[f'jaw{j}']=(o*sin(a),0,-o*cos(a)) if False else (-o*sin(a),0,o*cos(a))
        return d
    clip('Idle',80,[(0,q(0,0,0,6)),(20,q(0,-.02,2,16,4)),(40,q(0,0,0,5,0,3)),(60,q(0,-.02,2,18,-4)),(80,q(0,0,0,6))],True)
    dn=q(0,-1.02,0,2); clip('Walk',30,[(0,q(0,-.9,0,2,3)),(15,q(0,-.84,2,6,-3)),(30,q(0,-.9,0,2,3))],True); clip('Run',20,[(0,q(0,-1.02,0,2,4)),(10,q(0,-.94,3,4,-4)),(20,q(0,-1.02,0,2,4))],True)
    clip('Hit',56,[(0,q(0,-.95,0,4)),(7,q(.06,.0,-9,20)),(14,q(.10,.02,-13,46,0,-14)),(18,q(.10,.02,-14,52,0,-16)),(22,q(-.18,-.12,17,-6,0,12)),(28,q(-.16,-.14,16,-4,0,10)),(40,q(0,0,0,8)),(56,q(0,0,0,6))])
    clip('Raise',56,[(0,q(0,0,0,6)),(12,q(.05,.05,-10,56,0,-18)),(42,q(.05,.05,-10,56,0,-18)),(56,q(0,0,0,6))],False,lambda i:{'head':(0,0,7*sin(i*1.8)*(12<i<42)),'s2':(0,0,4*sin(i*1.8-1)*(12<i<42))})
    clip('Hurt',32,[(0,q(0,0,0,6)),(4,q(.08,-.06,-13,40,8,-12)),(13,q(.04,-.08,5,10,-4)),(32,q(0,0,0,6))]); clip('Dodge',36,[(0,q(0,0,0,6)),(7,q(0,-.95,0,0)),(20,q(0,-.98,0,0)),(36,q(0,0,0,6))])
    clip('Die',50,[(0,q(0,0,0,6)),(7,q(.06,.04,-14,58,10,-16)),(18,q(0,-.22,14,30,16,6)),(28,q(0,-.62,20,12,20,10)),(50,q(0,-1.02,20,8,20,10))])
# ================================================================ the crystal dungeon: goblins, and what guards the crystal
def rbox(c,h,r=.03,rot=None):      # a block with worn edges
    c,h=V(*c),V(*h)-r; M=np.array(Euler([radians(x) for x in rot]).to_matrix()) if rot else None
    def f(P): q=(P-c)@M if M is not None else P-c; q=np.abs(q)-h; return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
    return f
def crys(a,b,r,tip=.42,foot=.8):      # a six sided crystal from a to b, pointed at b
    a,b=V(*a),V(*b); L=np.linalg.norm(b-a); w=(b-a)/L; u=nz(np.cross(w,V(.31,.83,.47))); v=np.cross(w,u); D=[u*cos(k*pi/3)+v*sin(k*pi/3) for k in range(3)]
    def f(P): q=P-a; t=(q@w)/L; h=np.maximum.reduce([np.abs(q@d) for d in D]); return np.maximum((h-r*np.minimum(foot+(1-foot)*np.clip(t/.5,0,1),np.clip((1-t)/tip,-1,1)))*.72,-t*L)
    return f
def crc(P,N,c0=(.05,.42,.62),c1=(.62,1.,1.)):      # cut faces: every direction gets its own shade
    k=.5+.5*np.sin(N[:,0]*7.1+N[:,1]*11.3+N[:,2]*5.7); f=np.clip(.30+.42*k+.30*N[:,2]+.16*(fbm(P,6)-.5),0,1)[:,None]; return np.c_[mix(c0,c1,f),np.ones(len(P))]
def goblin():
    Z=.50; lit=lambda N:.62+.50*np.clip(N[:,2:3]*.5+.5,0,1); g0,g1=(.20,.34,.10),(.52,.66,.24); lea,led=(.40,.24,.13),(.20,.12,.07)
    bone('hips',(0,0,Z)); bone('spine',(0,0,.62),'hips'); bone('head',(0,-.05,.93),'spine'); bone('jaw',(0,-.10,.98),'head')
    for s,n in((1,'L'),(-1,'R')):
        bone('ear.'+n,(.15*s,-.03,1.12),'head'); bone('upperarm.'+n,(.16*s,-.01,.86),'spine'); bone('forearm.'+n,(.27*s,.0,.66),'upperarm.'+n); bone('hand.'+n,(.31*s,-.09,.47),'forearm.'+n)
        bone('thigh.'+n,(.085*s,0,.48),'hips'); bone('shin.'+n,(.125*s,-.05,.27),'thigh.'+n); bone('foot.'+n,(.125*s,.01,.07),'shin.'+n)
    def skin(P,N): n=fbm(P,9); c=mix(g0,g1,ss(.30,.70,n+.14*N[:,2])[:,None]); c=mix(c,(.16,.24,.08),(ss(.60,.72,fbm(P+5,24))*.6)[:,None]); return np.c_[c*lit(N),np.ones(len(P))]
    ey=[ell((.058*s,-.196,1.105),(.036,.026,.031)) for s in(1,-1)]; pu=[ell((.055*s,-.222,1.103),(.012,.014,.024)) for s in(1,-1)]
    def face(P,N):
        c=skin(P,N); nose=ss(.09,.0,np.hypot(P[:,0],(P[:,2]-1.04)))*ss(-.20,-.30,P[:,1]); c[:,:3]=mix(c[:,:3],(.56,.40,.22),(nose*.6)[:,None])
        mo=np.abs(P[:,2]-(.957+.9*P[:,0]**2)); c[:,:3]=mix(c[:,:3],(.10,.03,.03),(ss(.012,.004,mo)*ss(.105,.085,np.abs(P[:,0]))*ss(-.12,-.16,P[:,1]))[:,None])
        br=ss(.014,.004,np.abs(P[:,2]-(1.146+.30*np.abs(P[:,0]))))*ss(.10,.08,np.abs(P[:,0]))*ss(.012,.02,np.abs(P[:,0]))*ss(-.13,-.17,P[:,1]); c[:,:3]=mix(c[:,:3],(.08,.10,.04),(br*.8)[:,None])
        e=np.minimum(ey[0](P),ey[1](P)); q=np.minimum(pu[0](P),pu[1](P)); c[:,:3]=mix((1.,.82,.16),c[:,:3],ss(-.001,.004,e)[:,None]); c[:,:3]=mix((.05,.02,.02),c[:,:3],ss(-.002,.003,q)[:,None]); return c
    group([(ell((0,-.035,1.09),(.158,.150,.148)),'head'),(ell((0,-.085,.985),(.112,.108,.068)),'head'),(cap((0,-.17,1.065),(0,-.325,1.005),.034,.020),'head'),(ell((0,-.335,1.0),(.027,.025,.023)),'head'),(cap((-.085,-.150,1.142),(.085,-.150,1.142),.026,.026),'head'),(cap((0,.0,.86),(0,-.02,.98),.056,.062),'head')]+[(e,'head') for e in ey],face,k=.026,h=.0105,tris=3000)
    for s,n in((1,'L'),(-1,'R')):
        def ear(P,N,s=s): c=skin(P,N); i=ss(.05,.0,np.abs(P[:,2]-(1.115+.22*(np.abs(P[:,0])-.15))))*ss(0,-.4,N[:,1])*ss(.15,.19,np.abs(P[:,0])); c[:,:3]=mix(c[:,:3],(.62,.36,.26),(i*.65)[:,None]); return c
        group([(ell((.235*s,-.015,1.135),(.105,.018,.058),(0,-14*s,-8*s)),'ear.'+n),(cap((.27*s,-.01,1.142),(.415*s,.035,1.195),.036,.004),'ear.'+n)],ear,k=.03,h=.0085,tris=420)
        group([(cap((.155*s,-.01,.86),(.27*s,0,.66),.046,.037),'upperarm.'+n),(cap((.27*s,0,.66),(.31*s,-.09,.48),.037,.031),'forearm.'+n)],skin,k=.02,h=.0105,tris=700)
        H_=V(.315*s,-.105,.435); fi=[(ell(H_,(.040,.044,.048)),'hand.'+n)]+[(cap(H_+V(dx*s,-.03,-.015),H_+V(dx*s,-.052,-.062),.0155,.011),'hand.'+n) for dx in(-.026,.0,.026)]+[(cap(H_+V(-.03*s,-.01,.0),H_+V(-.045*s,-.055,-.03),.014,.011),'hand.'+n)]; group(fi,skin,k=.010,h=.0075,tris=600)
        def boot(P,N): c=mix(led,lea,ss(.3,.7,fbm(P,14))[:,None])*lit(N); c=mix(c,(.66,.54,.34),(ss(.012,.004,np.abs((P[:,2]*16)%1-.5)/16)*ss(.11,.15,P[:,2]))[:,None]); return np.c_[c,np.ones(len(P))]
        group([(cap((.085*s,0,.47),(.125*s,-.05,.28),.064,.050),'thigh.'+n)],lambda P,N:np.c_[mix((.26,.22,.17),(.42,.35,.25),ss(.3,.7,fbm(P,18))[:,None])*lit(N),np.ones(len(P))],k=.02,h=.0115,tris=360)
        group([(cap((.125*s,-.05,.28),(.125*s,.0,.09),.047,.040),'shin.'+n),(cap((.125*s,.01,.05),(.138*s,-.115,.043),.046,.038),'foot.'+n),(cap((.138*s,-.115,.043),(.140*s,-.165,.078),.03,.010),'foot.'+n)],boot,k=.02,h=.0105,tris=620,mod=lambda P:np.maximum(0,.006-P[...,2])*3)
    def vest(P,N):
        c=mix(led,lea,ss(.32,.68,fbm(P,12))[:,None])*lit(N); st=ss(.007,.002,np.abs(np.abs(P[:,0])-.030))*(((P[:,2]*30)%1)<.55)*ss(0,-.5,N[:,1]); c=mix(c,(.80,.70,.46),st[:,None]); b=ss(.020,.014,np.abs(P[:,2]-.555)); c=mix(c,(.13,.08,.05),b[:,None]); k=ss(.024,.018,np.maximum(np.abs(P[:,0]),np.abs(P[:,2]-.555)))*ss(0,-.4,N[:,1]); c=mix(c,(.86,.66,.26),k[:,None]); return np.c_[c,np.ones(len(P))]
    group([(ell((0,-.02,.63),(.150,.138,.125)),'spine'),(ell((0,0,.79),(.148,.108,.115)),'spine'),(ell((0,0,.50),(.128,.108,.075)),'hips')],vest,k=.05,mod=lambda P:.006*np.sin(P[...,0]*46+P[...,1]*30)*ss(.55,.45,P[...,2]),h=.0125,tris=1500)
    group([(ell((.165*s,0,.875),(.075,.085,.045)),'upperarm.'+n) for s,n in((1,'L'),(-1,'R'))],lambda P,N:np.c_[mix((.34,.33,.34),(.74,.72,.70),np.clip(.4+.5*N[:,2]+.6*(fbm(P,16)-.5),0,1)[:,None]),np.ones(len(P))],k=.004,h=.0105,tris=500)
    # a chipped blade in the right hand
    B=V(-.315,-.125,.425)
    group([(cap(B+V(0,.085,.0),B+V(0,-.055,.0),.017,.017),'hand.R'),(rbox(B+V(0,-.068,0),(.018,.013,.052),.006),'hand.R')],lambda P,N:np.c_[np.tile(V(.24,.14,.08),(len(P),1))*lit(N),np.ones(len(P))],k=.004,h=.0065,tris=260)
    bl=lambda P:np.maximum(np.abs(P[...,0]-B[0])-.0085,np.maximum(np.abs(P[...,2]-B[2]-.02-.10*np.clip(-(P[...,1]-B[1])-.10,0,1))-.040*np.clip((P[...,1]-B[1]+.44)/.13,-.2,1)+.010*(np.sin(P[...,1]*71)>.80),np.abs(P[...,1]-B[1]+.26)-.185))*.8
    group([(bl,'hand.R')],lambda P,N:np.c_[mix((.42,.40,.40),(.90,.92,.94),np.clip(.35+.5*fbm(P,20)+.5*ss(.0,.05,np.abs(P[:,2]-B[2]-.03)),0,1)[:,None]),np.ones(len(P))],k=.004,h=.0062,tris=420)
    F0={'upperarm.L':(-14,-4,0),'forearm.L':(-22,0,0),'thigh.L':(-6,0,0),'shin.L':(8,0,0)}; P=lambda **k:lr({**F0,**{a.replace('_','.'):b for a,b in k.items()}})
    def A(base,**k): q=dict(base); q.update({a.replace('_','.'):b for a,b in k.items()}); return q
    ea=lambda w,a:(lambda i:{'ear.L':(0,a*sin(w*i),0),'ear.R':(0,-a*sin(w*i+.5),0)})
    clip('Idle',64,[(0,P(hips=(6,0,0),head=(-6,0,0))),(16,P(hips=(8,3,4,.01,0,-.022),head=(-8,0,-14),upperarm_L=(-20,-6,0))),(32,P(hips=(6,0,0),head=(-6,0,0))),(48,P(hips=(8,-3,-4,-.01,0,-.022),head=(-8,0,14),upperarm_L=(-20,-6,0))),(64,P(hips=(6,0,0),head=(-6,0,0)))],True,ea(2*pi/32,6))
    def step(k,s,d=0): q=P(hips=(10+6*k,0,6*s*k,0,0,d),head=(-10-5*k,0,-6*s*k)); m={'L':s,'R':-s}
    def step(k,s,d=0):
        q=P(hips=(10+8*k,0,7*s*k,0,0,d),head=(-10-7*k,0,-7*s*k))
        for n,m in(('L',s),('R',-s)): q['thigh.'+n]=(-30*k*m-6,0,0); q['shin.'+n]=(10+(38*k if m<0 else 6),0,0); q['upperarm.'+n]=(26*k*m-16,-5 if n=='L' else 5,0); q['forearm.'+n]=(-40*k-10,0,0)
        return q
    for n,L,k in(('Walk',26,.75),('Run',16,1.35)): clip(n,L,[(0,step(k,1,-.02*k)),(L//4,P(hips=(10+8*k,0,0,0,0,.035*k),head=(-10-7*k,0,0),shin_R=(50*k,0,0))),(L//2,step(k,-1,-.02*k)),(3*L//4,P(hips=(10+8*k,0,0,0,0,.035*k),head=(-10-7*k,0,0),shin_L=(50*k,0,0))),(L,step(k,1,-.02*k))],True)
    w=A(P(hips=(-8,0,-26,0,.10,-.05),spine=(-6,0,-16),head=(8,0,34)),upperarm_R=(-140,0,-26),forearm_R=(-46,0,0),hand_R=(-30,0,0),upperarm_L=(-50,-8,0)); h=A(P(hips=(24,0,24,0,-.24,-.09),spine=(20,0,20),head=(-30,0,-34)),upperarm_R=(-44,0,20),forearm_R=(-6,0,0),hand_R=(22,0,0),upperarm_L=(30,-20,0),thigh_L=(-46,0,0),shin_L=(34,0,0),thigh_R=(24,0,0),shin_R=(16,0,0))
    clip('Hit',48,[(0,P()),(12,w),(17,w),(22,h),(29,h),(48,P())])
    w2=A(P(hips=(4,0,46,0,.06,-.08),spine=(4,0,20),head=(0,0,-54)),upperarm_R=(-70,0,74),forearm_R=(-40,0,0)); h2=A(P(hips=(16,0,-40,0,-.24,-.09),spine=(10,0,-24),head=(-16,0,54)),upperarm_R=(-74,0,-60),forearm_R=(-4,0,0),thigh_R=(-40,0,0),shin_R=(30,0,0),thigh_L=(20,0,0))
    clip('Sweep',50,[(0,P()),(12,w2),(17,w2),(22,h2),(29,h2),(50,P())])
    r=A(P(hips=(-10,0,0,0,0,.02),spine=(-10,0,0),head=(-16,0,0)),upperarm_R=(-160,0,-14),forearm_R=(-16,0,0),upperarm_L=(-60,-40,0),forearm_L=(-70,0,0)); clip('Raise',52,[(0,P()),(8,P(hips=(18,0,0,0,0,-.10),head=(14,0,0))),(16,r),(22,A(r,hips=(-10,0,6,0,0,.10))),(28,r),(34,A(r,hips=(-10,0,-6,0,0,.10))),(40,r),(52,P())],False,ea(1.2,10))
    t0=A(P(hips=(-14,0,34,0,.10,-.04),spine=(-10,0,18),head=(8,0,-46)),upperarm_L=(-150,-10,20),forearm_L=(-64,0,0)); t1=A(P(hips=(18,0,-26,0,-.12,-.05),spine=(16,0,-16),head=(-22,0,36)),upperarm_L=(-60,10,-10),forearm_L=(-6,0,0)); clip('Throw',46,[(0,P()),(9,P(hips=(30,0,0,0,0,-.16),upperarm_L=(-10,0,0),thigh_L=(-40,0,0),shin_L=(60,0,0))),(19,t0),(25,t1),(31,t1),(46,P())])
    u=P(hips=(-22,6,14,0,.20,-.03),spine=(-14,0,8),head=(-18,8,12),upperarm_L=(-60,-34,0)); clip('Hurt',28,[(0,P()),(4,u),(13,P(hips=(10,0,-6,0,.10,-.05),head=(10,0,0))),(28,P())]); clip('Dodge',34,[(0,P()),(5,P(hips=(16,0,0,0,0,-.12),thigh_L=(-44,0,0),shin_L=(70,0,0))),(13,P(hips=(-8,0,0,0,.42,.16),thigh_L=(-50,0,0),shin_L=(60,0,0))),(21,P(hips=(12,0,0,0,.40,-.08),thigh_L=(-36,0,0),shin_L=(56,0,0))),(34,P())])
    clip('Die',46,[(0,P()),(6,u),(18,P(hips=(-62,0,30,0,.22,-.16),head=(-20,0,0),upperarm_L=(-110,-40,0),thigh_L=(-50,0,0))),(26,P(hips=(-88,0,40,0,.28,-.385),head=(14,0,10),upperarm_L=(-150,-50,0),thigh_L=(-20,-16,0),shin_L=(24,0,0))),(46,P(hips=(-88,0,40,0,.28,-.385),head=(6,0,30),upperarm_L=(-160,-60,0),thigh_L=(-6,-18,0),shin_L=(8,0,0)))])
def golem():
    """blocks of grey blue rock that hold on to one another, crystals growing out of the back and shoulders, a crystal for a heart, and hands as big as the head"""
    lit=lambda N:.58+.52*np.clip(N[:,2:3]*.5+.5,0,1); d0,d1,d2=(.15,.17,.25),(.36,.40,.52),(.58,.62,.74); HT=V(0,-.30,1.24)
    bone('hips',(0,0,.76)); bone('spine',(0,0,.94),'hips'); bone('head',(0,-.10,1.60),'spine')
    for s,n in((1,'L'),(-1,'R')):
        bone('upperarm.'+n,(.50*s,0,1.46),'spine'); bone('forearm.'+n,(.70*s,.0,1.04),'upperarm.'+n); bone('hand.'+n,(.76*s,-.06,.66),'forearm.'+n); bone('fing.'+n,(.76*s,-.14,.40),'hand.'+n); bone('thumb.'+n,(.58*s,-.12,.52),'hand.'+n)
        bone('thigh.'+n,(.25*s,0,.72),'hips'); bone('shin.'+n,(.30*s,-.03,.42),'thigh.'+n); bone('foot.'+n,(.31*s,0,.13),'shin.'+n)
    rough=lambda P:.030*(fbm(P,5.)-.5)+.014*(fbm(P+9,15)-.5)
    def rock(P,N):
        n=fbm(P,4.5); c=mix(d1,d2,ss(.40,.72,n+.16*N[:,2])[:,None]); c=mix(c,d0,(ss(.56,.70,fbm(P+3,10))*.55)[:,None]); v=np.abs(fbm(P+17,3.4,3)-.5); c=c*lit(N)*(.86+.28*fbm(P,26))[:,None]
        c=mix(c,(.16,.80,1.),(ss(.012,.003,v)*.95)[:,None]); return np.c_[c,np.ones(len(P))]
    ht=ell(HT,(.17,.15,.17))
    def chest(P,N): c=rock(P,N); c[:,:3]=mix(c[:,:3],(.05,.10,.18),(ss(.075,.0,ht(P)))[:,None]*.85); return c
    group([(rbox((0,.02,1.32),(.44,.27,.27),.10),'spine'),(rbox((0,-.17,1.40),(.33,.12,.14),.07,(-10,0,0)),'spine'),(rbox((0,.02,1.02),(.27,.20,.15),.07),'spine'),(rbox((.25,.14,1.50),(.17,.15,.13),.06,(12,14,0)),'spine'),(rbox((-.25,.14,1.50),(.17,.15,.13),.06,(12,-14,0)),'spine')],chest,k=.035,mod=rough,cut=lambda P:-ell(HT,(.135,.13,.145))(P),h=.0205,tris=4200)
    group([(crys(HT+V(0,.10,-.12),HT+V(0,-.05,.165),.082),'spine'),(crys(HT+V(.05,.10,-.10),HT+V(.115,-.02,.06),.045),'spine'),(crys(HT+V(-.05,.10,-.10),HT+V(-.105,-.03,.03),.042),'spine'),(crys(HT+V(0,.08,.0),HT+V(.03,-.06,-.12),.036),'spine')],lambda P,N:crc(P,N,(.20,.80,1.),(.92,1.,1.)),k=.002,h=.0105,tris=700)
    group([(rbox((0,0,.77),(.27,.19,.12),.06),'hips')],rock,k=.03,mod=rough,h=.018,tris=700)
    ey=[rbox((.082*s,-.335,1.745),(.048,.03,.020),.008,(0,12*s,0)) for s in(1,-1)]
    def face(P,N): c=rock(P,N); e=np.minimum(ey[0](P),ey[1](P)); c[:,:3]=mix(c[:,:3],(.04,.07,.12),(ss(.045,.012,e)*.9)[:,None]); c[:,:3]=mix((.72,1.,1.),c[:,:3],ss(.0,.007,e)[:,None]); return c
    group([(rbox((0,-.13,1.76),(.205,.19,.155),.065),'head'),(rbox((0,-.21,1.625),(.165,.13,.080),.04),'head'),(rbox((0,-.30,1.815),(.185,.065,.040),.022,(14,0,0)),'head'),(rbox((0,.0,1.60),(.13,.12,.10),.04),'head')],face,k=.018,cut=lambda P:-np.minimum(rbox((.082,-.365,1.745),(.058,.045,.028),.01,(0,12,0))(P),rbox((-.082,-.365,1.745),(.058,.045,.028),.01,(0,-12,0))(P)),mod=lambda P:rough(P)*.55,h=.0135,tris=2600)
    group([(e,'head') for e in ey],lambda P,N:np.c_[np.tile(V(.80,1.,1.),(len(P),1)),np.ones(len(P))],k=.002,h=.0075,tris=160)
    group([(crys((0,-.05,1.85),(0,.02,2.12),.062),'head'),(crys((.09,-.02,1.84),(.19,.05,2.02),.042),'head'),(crys((-.09,-.02,1.84),(-.18,.06,2.00),.040),'head')],crc,k=.002,h=.0115,tris=520)
    SP=[((.24,.20,1.42),(.40,.62,1.92),.10),((-.22,.20,1.44),(-.46,.58,1.86),.092),((.02,.22,1.36),(.04,.74,1.72),.115),((.12,.20,1.18),(.24,.62,1.30),.075),((-.14,.20,1.16),(-.26,.60,1.24),.07)]
    group([(crys(a,b,r),'spine') for a,b,r in SP],crc,k=.002,h=.0165,tris=1000)
    for s,n in((1,'L'),(-1,'R')):
        group([(rbox((.56*s,0,1.47),(.205,.205,.17),.075,(0,-16*s,0)),'upperarm.'+n),(rbox((.64*s,.0,1.22),(.115,.125,.15),.05,(0,-22*s,0)),'upperarm.'+n)],rock,k=.03,mod=rough,h=.0185,tris=1100)
        group([(crys((.58*s,.02,1.56),(.76*s,.06,1.92),.078),'upperarm.'+n),(crys((.66*s,-.02,1.54),(.92*s,-.02,1.76),.058),'upperarm.'+n),(crys((.54*s,.10,1.54),(.60*s,.26,1.80),.055),'upperarm.'+n)],crc,k=.002,h=.0135,tris=560)
        group([(rbox((.725*s,-.01,.88),(.150,.160,.185),.06,(0,-8*s,0)),'forearm.'+n)],rock,k=.03,mod=rough,h=.0175,tris=800)
        group([(crys((.82*s,.02,.80),(1.00*s,.12,1.06),.05),'forearm.'+n),(crys((.80*s,.08,.92),(.92*s,.26,1.12),.042),'forearm.'+n)],crc,k=.002,h=.012,tris=300)
        # the hand: palm, three fingers as thick as an arm, a thumb
        group([(rbox((.76*s,-.075,.52),(.190,.165,.150),.06),'hand.'+n)]+[(rbox(((.76+dx)*s,-.125,.315),(.058,.092,.120),.032,(-14,0,0)),'fing.'+n) for dx in(-.125,.0,.125)]+[(rbox((.545*s,-.155,.43),(.058,.075,.115),.03,(-12,20*s,0)),'thumb.'+n)],rock,k=.012,mod=lambda P:rough(P)*.7,h=.0145,tris=2300,soft=.018)
        group([(crys((.76*s+dx,-.0,.60),(.76*s+dx*1.6,.12,.76),.034),'hand.'+n) for dx in(-.09,.03,.12)],crc,k=.002,h=.011,tris=240)
        group([(rbox((.275*s,-.01,.575),(.150,.160,.165),.06),'thigh.'+n)],rock,k=.03,mod=rough,h=.0175,tris=700); group([(rbox((.305*s,-.01,.29),(.155,.165,.150),.055),'shin.'+n)],rock,k=.03,mod=rough,h=.0175,tris=700)
        group([(rbox((.315*s,-.06,.085),(.185,.240,.085),.04),'foot.'+n)],rock,k=.03,mod=lambda P:rough(P)*.6,h=.0175,tris=700); group([(crys((.32*s,-.12,.32),(.35*s,-.26,.50),.040),'shin.'+n)],crc,k=.002,h=.012,tris=140)
    F0={'upperarm.L':(-6,0,0),'forearm.L':(-10,0,0),'fing.L':(-14,0,0)}; P=lambda **k:lr({**F0,**{a.replace('_','.'):b for a,b in k.items()}})
    def A(base,**k): q=dict(base); q.update({a.replace('_','.'):b for a,b in k.items()}); return q
    fist=lr({'fing.L':(-86,0,0),'thumb.L':(-30,-26,0)}); open_=lr({'fing.L':(22,0,0),'thumb.L':(6,26,0)})
    clip('Idle',96,[(0,P()),(24,P(hips=(2,0,2,0,0,-.018),spine=(2,0,2),head=(-2,0,-6),upperarm_L=(-9,-4,0))),(48,P(spine=(-2,0,0),upperarm_L=(-4,-2,0))),(72,P(hips=(2,0,-2,0,0,-.018),spine=(2,0,-2),head=(-2,0,6),upperarm_L=(-9,-4,0))),(96,P())],True)
    def step(k,s):
        q=P(hips=(5*k,4*s,9*s*k,.03*s,0,-.02),spine=(3,-3*s,-12*s*k),head=(-6*k,0,5*s*k))
        for n,m in(('L',s),('R',-s)): q['thigh.'+n]=(-25*k*m,0,0); q['shin.'+n]=((26*k if m<0 else 4),0,0); q['foot.'+n]=((8 if m>0 else -8)*k,0,0); q['upperarm.'+n]=(24*k*m-6,0,0); q['forearm.'+n]=(-20*k,0,0)
        return q
    for n,L,k in(('Walk',44,.8),('Run',28,1.2)): clip(n,L,[(0,step(k,1)),(L//4,P(hips=(5*k,-3,0,-.03,0,.03),shin_R=(34*k,0,0),thigh_R=(-14*k,0,0))),(L//2,step(k,-1)),(3*L//4,P(hips=(5*k,3,0,.03,0,.03),shin_L=(34*k,0,0),thigh_L=(-14*k,0,0))),(L,step(k,1))],True)
    w=A({**P(hips=(-4,0,-30,0,.10,-.05),spine=(-8,0,-30),head=(4,0,46)),**fist},upperarm_R=(34,30,0),forearm_R=(-100,0,0),upperarm_L=(-62,-10,0),forearm_L=(-50,0,0),thigh_R=(16,0,0),thigh_L=(-14,0,0)); h=A({**P(hips=(16,0,28,0,-.30,-.09),spine=(16,0,34),head=(-24,0,-50)),**fist},upperarm_R=(-92,0,16),forearm_R=(-2,0,0),upperarm_L=(28,-20,0),forearm_L=(-60,0,0),thigh_L=(-42,0,0),shin_L=(34,0,0),thigh_R=(26,0,0),shin_R=(6,0,0))
    clip('Hit',62,[(0,P()),(12,w),(18,A(w,hips=(-6,0,-34,0,.13,-.06))),(22,h),(32,h),(62,P())])
    clip('Punch',96,[(0,P()),(16,w),(44,A(w,hips=(-8,0,-42,0,.18,-.08),spine=(-10,0,-38))),(50,A(h,hips=(20,0,34,0,-.42,-.10))),(64,A(h,hips=(20,0,34,0,-.42,-.10))),(96,P())],False,lambda i:{'spine':(1.6*sin(i*2.6)*(18<i<44),0,1.6*sin(i*3.1)*(18<i<44))})
    s0=A(P(hips=(2,0,40,0,.06,-.06),spine=(2,0,34),head=(0,0,-54)),upperarm_R=(-64,0,70),forearm_R=(-20,0,0)); s1=A(P(hips=(10,0,-36,0,-.20,-.08),spine=(10,0,-40),head=(-10,0,56)),upperarm_R=(-70,0,-66),forearm_R=(-6,0,0)); clip('Sweep',66,[(0,P()),(13,s0),(18,s0),(22,s1),(32,s1),(66,P())])
    up={**P(hips=(-10,0,0,0,.06,.03),spine=(-14,0,0),head=(-14,0,0),upperarm_L=(-168,-14,0),forearm_L=(-24,0,0)),**fist}; dn={**P(hips=(30,0,0,0,-.18,-.20),spine=(34,0,0),head=(-34,0,0),upperarm_L=(-62,0,0),forearm_L=(-8,0,0),thigh_L=(-44,0,0),shin_L=(44,0,0),foot_L=(-28,0,0)),**fist}
    clip('Slam',78,[(0,P()),(16,up),(24,up),(30,dn),(46,dn),(78,P())])
    ro={**P(hips=(-8,0,0,0,.02,-.03),spine=(-14,0,0),head=(-22,0,0),upperarm_L=(-40,-62,0),forearm_L=(-60,0,0)),**fist}; clip('Raise',60,[(0,P()),(9,P(hips=(14,0,0,0,0,-.10),spine=(14,0,0),head=(12,0,0),upperarm_L=(-30,0,0))),(18,ro),(44,ro),(60,P())],False,lambda i:{'head':(0,0,3*sin(i*2.1)*(16<i<44)),'spine':(0,1.4*sin(i*2.7)*(16<i<44),0)})
    c0={**P(hips=(-4,0,0,0,0,.02),spine=(-12,0,0),head=(-20,0,0),upperarm_L=(-60,-88,0),forearm_L=(-22,0,0)),**open_}; clip('Charge',60,[(0,c0),(30,A(c0,hips=(-5,0,0,0,0,.06),spine=(-15,0,0))),(60,c0)],True,lambda i:{'spine':(.8*sin(i*2*pi*9/60),0,.8*sin(i*2*pi*11/60))})
    l0={**P(hips=(8,0,0,0,-.04,-.08),spine=(-4,0,0),head=(-6,0,0),upperarm_L=(-34,-46,0),forearm_L=(-44,0,0),thigh_L=(-20,-6,0),shin_L=(26,0,0),foot_L=(-10,0,0)),**open_}; clip('Beam',40,[(0,l0),(20,A(l0,spine=(-6,0,0),head=(-7,0,0))),(40,l0)],True,lambda i:{'spine':(.9*sin(i*2*pi*8/40),0,.7*sin(i*2*pi*7/40))})
    u=P(hips=(-10,3,10,0,.14,-.02),spine=(-12,0,10),head=(-12,6,10),upperarm_L=(-34,-20,0)); clip('Hurt',34,[(0,P()),(5,u),(16,P(hips=(6,0,-4,0,.06,-.04),head=(8,0,0))),(34,P())]); clip('Dodge',40,[(0,P()),(10,P(hips=(-6,0,14,.04,.20,0),spine=(-8,0,10),upperarm_L=(-60,-10,0),forearm_L=(-70,0,0))),(24,P(hips=(-4,0,10,.03,.18,0))),(40,P())])
    k0=P(hips=(4,0,0,0,.05,-.30),spine=(18,0,0),head=(24,0,0),upperarm_L=(-16,0,0),thigh_L=(-62,0,0),shin_L=(100,0,0),foot_L=(-30,0,0)); clip('Die',88,[(0,P()),(6,u),(18,u),(34,k0),(52,A(k0,spine=(22,0,3))),(66,P(hips=(76,0,0,0,-.42,-.50),spine=(10,0,0),head=(6,0,20),upperarm_L=(-120,-20,0),thigh_L=(4,0,0),shin_L=(8,0,0))),(88,P(hips=(78,0,0,0,-.42,-.52),spine=(10,0,0),head=(4,0,22),upperarm_L=(-124,-24,0),thigh_L=(6,0,0),shin_L=(6,0,0)))])
globals()[WHO]()
# ================================================================ meshes, skin, texture, rig
def build():
    GROUPS.sort(key=lambda g:'verts' in g)      # see-through wings are drawn last
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; PV=[];FC=[];GI=[];CO=[]; base=0
    for gi,g in enumerate(GROUPS):
        if 'verts' in g: v,f=g['verts'],np.array(g['faces'])
        else:
            # bounds: probe on a coarse grid first
            c=np.stack(np.meshgrid(*[np.arange(a,b,.045) for a,b in((-1.3,1.3),(-1.5,1.4),(-.06,2.2))],indexing='ij'),-1); d=field(g,c); ok=np.argwhere(d<.06); lo=c[tuple(ok.min(0))]-.05; hi=c[tuple(ok.max(0))]+.05; h=g['h']; ax=[np.arange(a,b+h,h) for a,b in zip(lo,hi)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); F=np.concatenate([field(g,G[i:i+8]) for i in range(0,len(G),8)]); F=np.pad(F,1,constant_values=1.)
            v,f,_,_=marching_cubes(F,0.); v=lo+(v-1)*h; f=f[:,::-1]
            if len(f)>g['tris']:
                me=bpy.data.meshes.new('t'); me.from_pydata(v.tolist(),[],f.tolist()); o=bpy.data.objects.new('t',me); sc.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=g['tris']/len(f); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); v=np.array([q.co[:] for q in e.vertices]); f=np.array([t.vertices[:] for t in e.loop_triangles]); bpy.data.objects.remove(o)
            # outward
            t=v[f]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
            p=t.mean(1); nn=nz(n); up=np.mean(field(g,p+nn*.004)-field(g,p-nn*.004)>0)
            if up<.5: f=f[:,::-1]
        PV.append(v);FC.append(f+base);GI+=[gi]*len(f);base+=len(v)
    P=np.concatenate(PV); F=np.concatenate(FC); GI=np.array(GI); print(WHO,'verts',len(P),'tris',len(F),'%.0fs'%(time.time()-T0))
    me=bpy.data.meshes.new(WHO); me.from_pydata(P.tolist(),[],F.tolist()); ob=bpy.data.objects.new(WHO,me); sc.collection.objects.link(ob); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.update(); N=np.array([v.normal[:] for v in me.vertices])
    bpy.context.view_layer.objects.active=ob; ob.select_set(True); me.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=radians(64),island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
    uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,3,2)
    # paint
    IM=np.zeros((SZ,SZ,4)); HV=np.zeros((SZ,SZ),bool); q=uv*V(SZ,SZ); PX=[[] for _ in GROUPS]
    for i,(a,b,c) in enumerate(q):
        x0,y0=np.floor(np.minimum(np.minimum(a,b),c)-1).astype(int); x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)+1).astype(int); X,Y=np.meshgrid(np.arange(max(0,x0),min(SZ,x1+1)),np.arange(max(0,y0),min(SZ,y1+1))); d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9 or not X.size: continue
        u=((X+.5-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y+.5-a[1]))/d; w=((b[0]-a[0])*(Y+.5-a[1])-(X+.5-a[0])*(b[1]-a[1]))/d; e=1.2/np.sqrt(abs(d)); ok=(u>-e)&(w>-e)&(u+w<1+e)
        if ok.any(): u,w=np.clip(u[ok],0,1)[:,None],np.clip(w[ok],0,1)[:,None]; A,B,C=F[i]; PX[GI[i]].append((np.c_[Y[ok],X[ok]],P[A]*(1-u-w)+P[B]*u+P[C]*w,N[A]*(1-u-w)+N[B]*u+N[C]*w))
    for g,l in zip(GROUPS,PX):
        if not l: continue
        ij=np.concatenate([a[0] for a in l]); p=np.concatenate([a[1] for a in l]); n=nz(np.concatenate([a[2] for a in l])); c=np.clip(g['col'](p,n),0,1)
        if 'parts' in g:       # soft creases: how much open air there is just outside the skin
            ao=np.ones(len(p))
            for r in(.03,.08): ao*=np.clip(.55+.45*np.minimum.reduce([field(h_,p+n*r) for h_ in (GROUPS if WHO not in('slime','ghost') else [g])if 'parts' in h_])/r,.35,1)
            c[:,:3]*=ao[:,None]**.8
        IM[ij[:,0],ij[:,1]]=c; HV[ij[:,0],ij[:,1]]=True
    from scipy.ndimage import distance_transform_edt as edt
    k=edt(~HV,return_distances=False,return_indices=True); IM=IM[k[0],k[1]]; im8=(IM[::-1]*255).round().astype(np.uint8); Image.fromarray(im8).save(f'{OUT}/{WHO}_tex.png'); print('painted %.0fs'%(time.time()-T0))
    for n in BONES: ob.vertex_groups.new(name=n)
    base=0
    for g,v in zip(GROUPS,PV):
        if 'bone' in g: ob.vertex_groups[g['bone']].add(list(range(base,base+len(v))),1,'REPLACE')
        else:
            D=np.stack([f(v) for f,_ in g['parts']],1); W=np.exp(-(D-D.min(1,keepdims=True))/g['soft']); bn=[b for _,b in g['parts']]; ub=sorted(set(bn)); W=np.stack([W[:,[i for i,b in enumerate(bn) if b==u]].max(1) for u in ub],1)
            if WHO=='ghost' and 'head' in ub:      # the robe follows the tail bones further down
                z=v[:,2]; ex=np.stack([ss(.98,.72,z)*ss(.45,.72,z),ss(.72,.45,z)*ss(.20,.45,z),ss(.45,.20,z),ss(1.25,.98,z)*ss(.72,.98,z)],1); W=np.c_[W*ss(.98,1.25,z)[:,None],ex]; ub=ub+['tail1','tail2','tail3','hips']
            W/=W.sum(1,keepdims=True); o=np.argsort(-W,1)[:,:4]
            for i in range(len(v)):
                w=W[i,o[i]]; w=w/w.sum()
                for j,x in zip(o[i],w):
                    if x>.01: ob.vertex_groups[ub[j]].add([base+i],float(x),'REPLACE')
        base+=len(v)
    mat=bpy.data.materials.new(WHO); mat.use_nodes=True; nt=mat.node_tree; me.materials.append(mat); tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=bpy.data.images.load(os.path.abspath(f'{OUT}/{WHO}_tex.png')); tx.image.pack(); bs=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; nt.links.new(tx.outputs[0],bs.inputs['Base Color']); nt.links.new(tx.outputs[1],bs.inputs['Alpha']); bs.inputs['Roughness'].default_value=1
    arm=bpy.data.armatures.new('Rig'); rig=bpy.data.objects.new('Rig',arm); sc.collection.objects.link(rig); bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
    for n,(h,p) in BONES.items(): b=arm.edit_bones.new(n); b.head=Vector(h); b.tail=Vector(h)+Vector((0,0,.1)); b.parent=arm.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); ob.parent=rig; md=ob.modifiers.new('Rig','ARMATURE'); md.object=rig; sc.render.fps=30; rig.animation_data_create(); rest={b.name:b.matrix_local.copy() for b in arm.bones}
    for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
    for name,fr in CLIPS.items():
        act=bpy.data.actions.new(name); act.use_fake_user=True; rig.animation_data.action=act; last={}
        for i,q in enumerate(fr):
            for n,(h,_) in BONES.items():
                a=q.get(n)
                if a is None: a=V(0,0,0,0,0,0,1,1,1)
                D=Matrix.Translation(Vector(h+a[3:6]))@Euler([radians(x) for x in a[:3]]).to_matrix().to_4x4()@Matrix.Diagonal((*a[6:9],1))@Matrix.Translation(Vector(-h)); l,r,s=(rest[n].inverted()@D@rest[n]).decompose(); pb=rig.pose.bones[n]
                if n in last and last[n].dot(r)<0: r=-r
                last[n]=r.copy(); pb.rotation_quaternion=r; pb.keyframe_insert('rotation_quaternion',frame=i)
                if n in('hips','lob.L','lob.R'): pb.location=l; pb.keyframe_insert('location',frame=i)
                if (WHO in('slime','ghost') and n=='hips') or (WHO=='cobra' and n in('hips','hood','tongue')): pb.scale=s; pb.keyframe_insert('scale',frame=i)
    rig.animation_data.action=bpy.data.actions['Idle']; bpy.ops.export_scene.gltf(filepath=f'{OUT}/{WHO}.glb',export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_yup=True); print('glb',os.path.getsize(f'{OUT}/{WHO}.glb')//1024,'KB %.0fs'%(time.time()-T0))
build()
