"""Modelling kit for the walkable areas: everything is placed in metres, Z up, north = +Y. Light is baked with Cycles into one 2048 lightmap;
leaves and far hills carry their light in vertex colours. Output: <area>.js holding geometry, lightmap, walk grid and movable pieces."""
import bpy,sys,os,json,base64,io,time,numpy as np
from math import sin,cos,pi,radians,atan2,hypot
from PIL import Image
from scipy import ndimage as ndi
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import tex
V=lambda *a:np.array(a,float); R=np.random.default_rng(21); T0=time.time()
def nz(v): return v/(np.linalg.norm(v)+1e-12)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
NG=np.random.default_rng(5).random((64,64))
def n2(x,y,s=1.):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); return ndi.map_coordinates(NG,[np.atleast_1d(x)*s+900,np.atleast_1d(y)*s+900],order=1,mode='grid-wrap').reshape(x.shape)
def fbm(x,y,s=1.): return (n2(x,y,s)+.5*n2(x+7,y+3,s*2.1)+.25*n2(x+1,y+9,s*4.3))/1.75
SC=dict(plaster=2.4,stone=2.0,cobble=2.4,roof=2.0,plank=1.5,floor=1.7,beam=.5,grass=3.2,dirt=3.2,rock=4.5,snow=5.,bark=.8,leaf=1.5,pine=1.5,copper=1.6,iron=1.0,cloth=.8,stripe=1.6,hay=1.0,water=3.0,bloom=.9,paper=1.6,brass=1.,glass=1.,glow=1.)
VC={'sea','leaf','leafc','tuft','far','glow','flame','pine','bough','bloom'}      # lit through vertex colours
F_=[]        # (verts Nx3, uv Nx2, mat, tint, group, chart, smooth, normal hint)
M=[np.eye(3),np.zeros(3)]; ST=[]; G=['']; PIV={}; COL=[]; WALK=[]
class at:
    """with at(x,y,z,degrees): everything inside is built in that local frame"""
    def __init__(s,x=0,y=0,z=0,r=0,sc=1): a=radians(r); s.m=np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])*sc; s.t=V(x,y,z)
    def __enter__(s): ST.append((M[0].copy(),M[1].copy())); M[1]=M[0]@s.t+M[1]; M[0]=M[0]@s.m
    def __exit__(s,*a): M[0],M[1]=ST.pop()
class dyn:
    """a movable piece with its pivot (local frame)"""
    def __init__(s,n,p): s.n,s.p=n,p
    def __enter__(s): G.append(s.n); PIV[s.n]=(M[0]@V(*s.p)+M[1]).tolist()
    def __exit__(s,*a): G.pop()
def face(v,uv,mat,tint=(1,1,1),chart=None,smooth=False): F_.append((np.asarray(v,float)@M[0].T+M[1],np.asarray(uv,float),mat,tint,G[-1],chart,smooth))
def quad(a,b,c,d,mat,tint=(1,1,1),art=None,off=(0,0),div=1,rot=False,s=1.):
    """a bottom left, then anticlockwise seen from outside"""
    a,b,c,d=(np.asarray(q,float) for q in(a,b,c,d))
    if art: x0,y0,x1,y1=tex.ART[art]; uv=[(x0,y1),(x1,y1),(x1,y0),(x0,y0)]; return face([a,b,c,d],uv,'art',tint)
    k=SC.get(mat,1.)*s; u=np.linalg.norm(b-a)/k; w=np.linalg.norm(d-a)/k; e1=nz(b-a); sh=np.dot(d-a,e1)/k; tw=np.linalg.norm((d-a)-e1*np.dot(d-a,e1))/k; tu=np.dot(c-a,e1)/k
    uv=np.array([(0,0),(u,0),(tu,-tw),(sh,-tw)])+off
    if rot: uv=uv[:,::-1]
    nx=max(1,int(np.ceil(np.linalg.norm(b-a)/div))) if div and div!=1 else 1
    for i in range(nx):
        q0,q1=i/nx,(i+1)/nx; L=lambda p,q,t:p+(q-p)*t; face([L(a,b,q0),L(a,b,q1),L(d,c,q1),L(d,c,q0)],[L(uv[0],uv[1],q0),L(uv[0],uv[1],q1),L(uv[3],uv[2],q1),L(uv[3],uv[2],q0)],mat,tint)
def tri(a,b,c,mat,tint=(1,1,1)):
    a,b,c=(np.asarray(q,float) for q in(a,b,c)); k=SC.get(mat,1.); e=nz(b-a); f=lambda p:(np.dot(p-a,e)/k,-np.linalg.norm((p-a)-e*np.dot(p-a,e))/k); face([a,b,c],[f(a),f(b),f(c)],mat,tint)
def tv(t,k=.08): return tuple(np.array(t)*(1+R.uniform(-k,k)))
def box(c,s,mat,tint=(1,1,1),rz=0,skip='b',bev=0,rot=False,top=None):
    x,y,z=(q/2 for q in s); o=(R.random(),R.random())
    with at(*c,rz):
        P=lambda a,b,e:V(a*x,b*y,e*z)
        for n,q in dict(f=[(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)],k=[(1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)],r=[(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)],l=[(-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1)],t=[(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],b=[(-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)]).items():
            if n in skip: continue
            if n=='t' and top: quad(*[P(*p) for p in q],None,art=top); continue
            quad(*[P(*p) for p in q],mat,tint,off=o,rot=rot)
def beam(p,q,w,h=None,mat='beam',tint=(1,1,1),up=(0,0,1),caps=True):
    p,q=V(*p),V(*q); h=h or w; d=nz(q-p); u=V(*up); u=u if abs(np.dot(d,u))<.97 else V(0,1,0); a=nz(np.cross(d,u)); b=np.cross(d,a); o=(R.random(),R.random()); c=[(-1,-1),(1,-1),(1,1),(-1,1)]; r=[a*x*w/2+b*y*h/2 for x,y in c]
    for i in range(4): j=(i+1)%4; quad(p+r[i],p+r[j],q+r[j],q+r[i],mat,tint,off=o)
    if caps: quad(p+r[3],p+r[2],p+r[1],p+r[0],mat,tint,off=o); quad(q+r[0],q+r[1],q+r[2],q+r[3],mat,tint,off=o)
def lathe(pf,mat,c=(0,0,0),n=10,tint=(1,1,1),ax='z',ph=0,smooth=True,arc=2*pi,uk=1):
    """profile [(radius,height)] from bottom to top"""
    k=SC.get(mat,1.); c=V(*c); rm=max(r for r,_ in pf); L=np.r_[0,np.cumsum([hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(pf,pf[1:])])]; nu=max(1,round(2*pi*rm/k*uk))
    def P(r,h,t): x,y=r*cos(t),r*sin(t); return c+(V(x,y,h) if ax=='z' else V(x,-h,y) if ax=='y' else V(h,x,y))
    for i in range(len(pf)-1):
        for j in range(n):
            t0,t1=ph+arc*j/n,ph+arc*(j+1)/n; (r0,h0),(r1,h1)=pf[i],pf[i+1]; u0,u1=nu*j/n,nu*(j+1)/n; v0,v1=-L[i]/k,-L[i+1]/k
            if r0<1e-6: face([P(r0,h0,t0),P(r1,h1,t1),P(r1,h1,t0)],[((u0+u1)/2,v0),(u1,v1),(u0,v1)],mat,tint,None,smooth)
            elif r1<1e-6: face([P(r0,h0,t0),P(r0,h0,t1),P(r1,h1,t0)],[(u0,v0),(u1,v0),((u0+u1)/2,v1)],mat,tint,None,smooth)
            else: face([P(r0,h0,t0),P(r0,h0,t1),P(r1,h1,t1),P(r1,h1,t0)],[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],mat,tint,None,smooth)
def pipe(pts,r,mat='iron',n=6,tint=(1,1,1),smooth=True):
    P=[V(*p) for p in pts]; pa=None; rs=[]; k=SC.get(mat,1.); L=np.r_[0,np.cumsum([np.linalg.norm(b-a) for a,b in zip(P,P[1:])])]
    for i,c in enumerate(P):
        d=nz(P[min(i+1,len(P)-1)]-P[max(i-1,0)]); u=V(0,0,1) if pa is None and abs(d[2])<.9 else V(1,0,0) if pa is None else pa; a=nz(u-d*np.dot(u,d)); pa=a; b=np.cross(d,a); q=r if np.isscalar(r) else r[i]; rs.append([c+(a*cos(t)+b*sin(t))*q for t in np.linspace(0,2*pi,n+1)])
    for i in range(len(P)-1):
        for j in range(n): face([rs[i][j],rs[i][j+1],rs[i+1][j+1],rs[i+1][j]],[(j/n,-L[i]/k),((j+1)/n,-L[i]/k),((j+1)/n,-L[i+1]/k),(j/n,-L[i+1]/k)],mat,tint,None,smooth)
def ico(sub):
    t=(1+5**.5)/2; v=[nz(V(*p)) for p in[(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]]; f=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for _ in range(sub):
        m={}; g=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in m: m[k]=len(v); v.append(nz(v[a]+v[b]))
            return m[k]
        for a,b,c in f: x,y,z=mid(a,b),mid(b,c),mid(c,a); g+=[(a,x,z),(b,y,x),(c,z,y),(x,y,z)]
        f=g
    return np.array(v),f
ICO=[ico(k) for k in range(3)]
def blob(c,r,mat='leaf',sub=2,wob=.22,tint=(1,1,1),flat=0):
    v,f=ICO[sub]; r=np.asarray(r,float)*np.ones(3); s=R.random(3)*50; w=1+wob*2*(fbm(v[:,0]*1.6+s[0]+v[:,2]*1.1,v[:,1]*1.6+s[1]-v[:,2]*.9,1.)-.5); p=v*w[:,None]*r+V(*c)
    if flat: p[:,2]=np.maximum(p[:,2],c[2]-r[2]*flat)
    k=SC.get(mat,1.); a=np.abs(v)
    for q in f:
        m=np.argmax(a[list(q)].sum(0)); ij=[i for i in(0,1,2) if i!=m]; face(p[list(q)],p[list(q)][:,ij]/k,mat,tint,('n',v[list(q)],p.mean(0),float(r.mean())),True)
    return p
def solid(w,d,x=0,y=0,pad=0): c=M[0]@V(x,y,0)+M[1]; ax=nz(M[0]@V(1,0,0)); s=np.linalg.norm(M[0]@V(1,0,0)); COL.append(('b',c[0],c[1],ax[0],ax[1],w/2*s+pad,d/2*s+pad))
def post(r,x=0,y=0): c=M[0]@V(x,y,0)+M[1]; COL.append(('c',c[0],c[1],r))
PROPS=[]      # small things that wobble when somebody bumps into them: x, height, z, radius, what they sound like
def prop(r,k,q=(0,0,0)): c=M[0]@V(*q)+M[1]; s=float(np.linalg.norm(M[0]@V(1,0,0))); PROPS.append([round(float(c[0]),2),round(float(c[2]),2),round(-float(c[1]),2),round(r*s,2),k])
def walk(*q): WALK.append([M[0]@V(*p)+M[1] for p in q])

# ------------------------------------------------------------------ props
def barrel(x,y,z=0,s=1.):
    with at(x,y,z,R.uniform(0,90),s):
        prop(.35,1); lathe([(.24,0),(.30,.18),(.32,.40),(.30,.62),(.24,.80)],'plank',n=10,tint=tv((.92,.86,.82))); lathe([(.24,.80),(.22,.77),(0,.77)],'plank',n=10)
        for h,r in((.10,.285),(.30,.325),(.52,.325),(.70,.285)): lathe([(r-.004,h-.025),(r+.006,h-.022),(r+.006,h+.022),(r-.004,h+.025)],'iron',n=10)
        post(.32)
def crate(x,y,z=0,s=.62,rz=None,top=None,col=True):
    with at(x,y,z,R.uniform(-12,12) if rz is None else rz):
        prop(s*.76,1); box((0,0,s/2),(s,s,s),'plank',tv((1,.95,.88)),top=top)
        for a in(-1,1):
            for b in(-1,1): box((a*s/2,b*s/2,s/2),(.07,.07,s+.02),'beam')
            for h in(.04,s-.04): box((0,a*s/2,h),(s,.05,.08),'beam',rot=True); box((a*s/2,0,h),(.05,s,.08),'beam',rot=True)
        if col: solid(s,s)
def sack(x,y,z=0,s=1.,t=(.80,.68,.50)):
    with at(x,y,z,R.uniform(0,360),s): prop(.29,2); lathe([(.17,0),(.25,.06),(.27,.22),(.22,.40),(.10,.50),(.06,.53),(.11,.60)],'cloth',n=9,tint=tv(t)); post(.25)
def pot(x,y,z=0,s=1.,plant=True,t=(.86,.50,.36)):
    with at(x,y,z,R.uniform(0,360),s):
        prop(.25,0); lathe([(.12,0),(.18,.10),(.20,.26),(.22,.28),(.22,.33),(.17,.33),(.16,.29),(0,.29)],'plaster',n=10,tint=t)
        if plant: blob((0,0,.46),(.24,.24,.20),'bloom' if plant=='b' else 'leaf',1)
class tilt:
    """rotate everything inside by a (degrees) about the x axis, then b about y, around point p"""
    def __init__(s,a,b=0,p=(0,0,0)): a,b=radians(a),radians(b); s.m=np.array([[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]])@np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]]); s.p=V(*p)
    def __enter__(s): ST.append((M[0].copy(),M[1].copy())); M[1]=M[0]@(s.p-s.m@s.p)+M[1]; M[0]=M[0]@s.m
    def __exit__(s,*a): M[0],M[1]=ST.pop()
def cartwheel(c,ax='y',r=.56,w=.045,n=16,ns=8,ph=.2):
    """solid from every side: a closed rim, spokes and a hub"""
    c=V(*c); lathe([(r-.10,-w),(r,-w),(r,w),(r-.10,w),(r-.10,-w)],'beam',c,n,ax=ax,smooth=False,tint=(1.1,1.05,1)); lathe([(r-.003,-w*.7),(r+.012,-w*.7),(r+.012,w*.7),(r-.003,w*.7)],'iron',c,n,ax=ax)
    lathe([(0,-w*1.9),(.085,-w*1.9),(.10,0),(.085,w*1.9),(0,w*1.9)],'beam',c,8,ax=ax,smooth=False)
    for t in np.arange(ns)*2*pi/ns+ph: d=V(cos(t),0,sin(t)) if ax=='y' else V(cos(t),sin(t),0); beam(c+d*.06,c+d*(r-.07),.05,.05)
def cart(broken=False):
    """two-wheeled cart, shafts toward +x; broken: one wheel is off and the bed lies tipped on its axle"""
    st=R.bit_generator.state; W=.60; B=lambda c,s_,**k: box(c,s_,k.pop('mat','plank'),skip='',**k)
    def body():
        for i in range(5): B((0,-W+W*.2+i*W*.4,.80+.004*(i%2)),(2.2,W*.4-.012,.055),rot=True,tint=tv((1,.96,.92)))
        for x in(-.85,-.1,.7): B((x,0,.735),(.09,2*W+.06,.075),mat='beam')
        for s in(-1,1):
            for x in(-1.02,0,1.02): B((x,s*(W+.0),1.05),(.075,.075,.56),mat='beam')
            for k,z in enumerate((.95,1.16)):
                if broken and s<0 and k: B((-.52,s*(W-.055),z),(1.05,.035,.19),rot=True); continue
                B((0,s*(W-.055),z),(2.2,.035,.19),rot=True,tint=tv((1,.95,.9)))
            if broken and s<0: beam((1.0,s*.42,.76),(1.55,s*.44,.74),.075)
            else: beam((-.95,s*.42,.76),(2.35,s*.40,.74),.075)
        for z in(.95,1.16): B((-1.06,0,z),(.035,2*W-.10,.19))
        if not broken: B((1.06,0,.95),(.035,2*W-.10,.19))
        beam((-.1,-.86,.56),(-.1,.86,.56),.08); [B((-.1,s*.42,.64),(.16,.08,.16),mat='beam') for s in(-1,1)]; cartwheel((-.1,.76,.56))
        if not broken: cartwheel((-.1,-.76,.56),ph=.5)
    if broken:
        with tilt(18.5,5,(-.1,.76,0)): body()
        with tilt(-7,4): cartwheel((.55,-1.62,.03),'z')
        beam((1.7,.75,.05),(2.85,.35,.05),.075); box((1.35,-1.0,.03),(.95,.19,.035),'plank',rz=24,rot=True,skip='')
    else: body()
    R.bit_generator.state=st
def lamp(x,y,z=0,rz=0):
    with at(x,y,z,rz):
        lathe([(.20,0),(.20,.10),(.12,.18),(.07,.30),(.055,.9),(.045,2.55),(.07,2.6),(.07,2.68)],'iron',n=8,tint=(.9,.9,1)); lathe([(.07,1.25),(.085,1.28),(.085,1.36),(.07,1.40)],'copper',n=8)
        pipe([(0,0,2.62),(.10,0,2.86),(.30,0,2.94),(.46,0,2.84)],.028,'iron',5); pipe([(0,0,2.3),(.14,0,2.42),(.24,0,2.66),(.22,0,2.9)],.018,'copper',5)
        with at(.46,0,2.36): lathe([(.0,.46),(.10,.44),(.17,.36),(.05,.40)][::-1],'copper',n=6); lathe([(.05,.0),(.085,.05),(.115,.36)],'glow',n=6,tint=(1.0,.80,.46)); lathe([(0,-.06),(.07,-.03),(.07,.02)],'copper',n=6); [beam((.09*cos(a),.09*sin(a),.03),(.13*cos(a),.13*sin(a),.38),.014,mat='iron') for a in np.arange(6)*pi/3]
        post(.2)
def bench(x,y,z=0,rz=0,L=1.6):
    with at(x,y,z,rz):
        for a in(-.13,.05): box((0,a,.44),(L,.15,.05),'plank',rot=True)
        box((0,.19,.74),(L,.04,.20),'plank',rot=True)
        for s in(-1,1): box((s*L*.4,-.02,.21),(.08,.34,.42),'iron'); beam((s*L*.4,.17,.4),(s*L*.4,.21,.86),.05,mat='iron')
        solid(L,.45)
def fence(pts,h=.85,z=None,mat='beam'):
    for a,b in zip(pts,pts[1:]):
        a,b=V(*a),V(*b); L=np.linalg.norm(b-a); n=max(1,round(L/1.5)); Z=z or (lambda x,y:0)
        for i in range(n+1): p=a+(b-a)*i/n; q=Z(*p); box((p[0],p[1],q+h/2),(.11,.11,h+R.uniform(-.05,.08)),mat,rz=R.uniform(-8,8)); 
        for i in range(n):
            p,q=a+(b-a)*i/n,a+(b-a)*(i+1)/n
            for k in(.42,.80): beam((*p,Z(*p)+h*k+R.uniform(-.03,.03)),(*q,Z(*q)+h*k+R.uniform(-.03,.03)),.045,.10,mat)
        m=(a+b)/2
        with at(m[0],m[1],0,np.degrees(atan2(*(b-a)[::-1]))): solid(L,.16)
def tree(x,y,z=0,s=1.,far=False,t=(1,1,1)):
    with at(x,y,z,R.uniform(0,360),s):
        h=R.uniform(2.0,2.7); lean=R.uniform(-.25,.25,2); pipe([(0,0,-.2),(.02,0,.25),(lean[0]*.4,lean[1]*.4,h*.5),(lean[0],lean[1],h)],[.34,.21,.17,.12],'bark',5 if far else 7)
        B=[(lean[0],lean[1],h+.9,1.45)]+[(lean[0]+cos(a)*R.uniform(.8,1.15),lean[1]+sin(a)*R.uniform(.8,1.15),h+R.uniform(.05,.7),R.uniform(.85,1.15)) for a in np.arange(2 if far else 4)*(pi if far else pi/2)+R.uniform(0,6)]
        t=tv(t,.13); T_=(t[0],t[1],t[2]*.95); cc=V(lean[0],lean[1],h+.6)
        for bx,by,bz,r in B:
            if not far: pipe([(lean[0]*.7,lean[1]*.7,h*.75),(bx*.8,by*.8,bz)],[.10,.05],'bark',4)
            p=blob((bx,by,bz),(r,r,r*.82),'leaf',1 if far else 2,.26,T_)
            for q in p[R.permutation(len(p))[:0 if far else 15]]:
                d=nz(q-V(bx,by,bz)); a=nz(np.cross(d,R.normal(size=3))); b=np.cross(d,a); d2=nz(d+R.normal(size=3)*.5); a=nz(np.cross(d2,V(0,0,1)+.1*a)); b=np.cross(a,d2); w=R.uniform(.34,.56); face([q-a*w-b*w,q+a*w-b*w,q+a*w+b*w,q-a*w+b*w],[(0,1),(1,1),(1,0),(0,0)],'leafc',T_,('n',[d]*4,cc,1.6),True)
        post(.30)
def bush(x,y,z=0,s=1.,mat='leaf',t=(1,1,1)):
    with at(x,y,z,R.uniform(0,360),s): t=tv(t,.12); blob((0,0,.30),(.52,.48,.42),mat,1,.3,t); blob((.42,.1,.22),(.36,.34,.30),mat,1,.3,t); post(.42)
def tuft(x,y,z=0,s=.5,t=(1,1,1)):
    a=R.uniform(0,pi); t=tv(t,.12)
    for k in(0,pi/2): d=V(cos(a+k),sin(a+k),0)*s*.55; p=V(x,y,z-.03); face([p-d,p+d,p+d+V(0,0,s),p-d+V(0,0,s)],[(0,1),(1,1),(1,0),(0,0)],'tuft',t,('n',[(0,0,1)]*4,p,1),False)
TREES_=[]      # where every pine stands: x, z, reach in game metres. The game takes whole trees out of the way of the battle camera
def pine(x,y,z=0,s=1.,near=True):
    """a snowy fir: trunk, a dark core of needles, and whorls of drooping branches. A branch is a sheet folded along its spine and bent down toward the tip, with snow painted on top"""
    L,n=(10,8) if near else (6,6); TREES_.append([round(float(x),2),round(-float(y),2),round(2.1*s,2)])
    with at(x,y,z,R.uniform(0,360),s):
        H_=R.uniform(4.9,5.7); lean=R.uniform(-.10,.10,2); ax=lambda h:V(lean[0]*h/H_,lean[1]*h/H_,h); W=R.uniform(1.45,1.75); rad=lambda h:W*(1-np.clip((h-.45)/(H_-.45),0,1))**.82+.10
        pipe([(0,0,-.3),(0,0,.5),tuple(ax(H_*.55))],[.17,.13,.06],'bark',6 if near else 4)
        # core: a few wide skirts, so nothing shines through and the shadow on the ground is full
        m=8 if near else 6; K=4 if near else 3; t_=V(.62,.70,.72)
        for i in range(K):
            h0=.62+(H_-.9)*i/K; h1=h0+(H_-.6)/K*1.35; r0,r1=rad(h0)*.62,rad(min(h1,H_))*.12; c0,c1=ax(h0),ax(min(h1,H_-.1))
            for j in range(m):
                a,b=2*pi*j/m+i,2*pi*(j+1)/m+i; q=[c0+V(cos(a)*r0,sin(a)*r0,0),c0+V(cos(b)*r0,sin(b)*r0,0),c1+V(cos(b)*r1,sin(b)*r1,0),c1+V(cos(a)*r1,sin(a)*r1,0)]
                face(q,[(j/2,h0),((j+1)/2,h0),((j+1)/2,h1),(j/2,h1)],'pine',[tuple(t_*.55)]*2+[tuple(t_)]*2,('n',[(cos(a),sin(a),.3),(cos(b),sin(b),.3),(cos(b),sin(b),.3),(cos(a),sin(a),.3)],c0,1.2),True)
        for i in range(L):
            f=i/(L-1); h=.70+(H_-1.05)*f**.92; r=rad(h)*R.uniform(.94,1.05); k=max(4,round(n*(1-.42*f))); o=R.uniform(0,6.3)
            for j in range(k):
                a=o+2*pi*(j+R.uniform(-.16,.16))/k; l=r*R.uniform(.84,1.13); d=V(cos(a),sin(a),0); e=V(-sin(a),cos(a),0); w=l*R.uniform(.36,.44)*(1+.25*f); c=ax(h)+V(0,0,R.uniform(-.09,.09)); dr=R.uniform(.46,.62)*(1-.30*f); g=R.uniform(.86,1.08)
                P=lambda u,v:c+d*(l*u*.98)+V(0,0,.13*l*sin(u*pi*.55)-dr*l*u**1.6)+e*(v*w)-V(0,0,abs(v)*w*.46)       # u along the branch, v across it
                sg=(0,.55,1.) if near else (0,1.)
                for u0,u1 in zip(sg,sg[1:]):
                    for v0,v1 in((-1,0),(0,1)):
                        X=lambda v:.25+.245*v; col=lambda u,v:tuple(V(1,1,1)*g*(.60+.40*u)*(1-.10*abs(v))); nn=lambda u,v:tuple(d*(.25+.45*u)+e*v*.35+V(0,0,.85))
                        face([P(u0,v1),P(u0,v0),P(u1,v0),P(u1,v1)],[(X(v1),1-u0),(X(v0),1-u0),(X(v0),1-u1),(X(v1),1-u1)],'bough',[col(u0,v1),col(u0,v0),col(u1,v0),col(u1,v1)],('n',[nn(u0,v1),nn(u0,v0),nn(u1,v0),nn(u1,v1)],V(0,0,h),1.2),True)
        for k in(0,pi/2,pi/4*3):      # the leader at the very top
            e=V(cos(k),sin(k),0)*.26; b=ax(H_-.62); face([b-e,b+e,b+e+V(0,0,.95),b-e+V(0,0,.95)],[(.005,.72),(.495,.72),(.495,.02),(.005,.02)],'bough',(1,1,1),('n',[(0,0,1)]*4,b,1.2),True)
        post(.34)
def rock(x,y,z=0,s=1.,mat='rock',snow=False,col=True):
    v,f=ICO[1]; q=R.random(3)*40; w=1+.55*(fbm(v[:,0]*1.4+q[0],v[:,1]*1.4+q[1]+v[:,2],1.)-.5)*2; p=v*w[:,None]*V(R.uniform(.8,1.2),R.uniform(.7,1.),R.uniform(.55,.85))*s+V(x,y,z+.15*s); t=tv((1,1,1),.1)
    for a in f:
        a=list(a); n=np.cross(p[a[1]]-p[a[0]],p[a[2]]-p[a[0]]); m='snow' if snow and nz(n)[2]>.62 else mat; i=np.argmax(np.abs(n)); ij=[k for k in(0,1,2) if k!=i]; face(p[a],p[a][:,ij]/SC[m]*1.6,m,t,None,False)
    if col: post(.9*s,x,y)

# ------------------------------------------------------------------ export
def walkgrid(ext,cell,floor,light):
    """floor height and what is solid. Beside the hand-placed solids, every piece of geometry is probed at body height: up to the
    knee it becomes a step to stand on, anything taller cannot be walked through"""
    x0,y0,x1,y1=ext; nx,ny=int((x1-x0)/cell),int((y1-y0)/cell); gx=x0+(np.arange(nx)+.5)*cell; gy=y1-(np.arange(ny)+.5)*cell; X,Y=np.meshgrid(gx,gy); Hf=floor(X,Y)*np.ones_like(X); bl=light['block'](X,Y) if 'block' in light else np.zeros_like(X,bool)
    if WALK:
        wv=[];wf=[]
        for q in WALK: wf.append(tuple(range(len(wv),len(wv)+len(q)))); wv+=[tuple(p) for p in q]
        bw=BVHTree.FromPolygons(wv,wf); wx=np.array(wv)
        for j in range(ny):
            for i in range(nx):
                if wx[:,0].min()<=gx[i]<=wx[:,0].max() and wx[:,1].min()<=gy[j]<=wx[:,1].max():
                    h_=bw.ray_cast(Vector((gx[i],gy[j],60)),Vector((0,0,-1)))[0]
                    if h_ is not None: Hf[j,i]=h_[2]; bl[j,i]=False
    for c in COL:
        if c[0]=='c': bl|=(X-c[1])**2+(Y-c[2])**2<c[3]**2
        else: dx,dy=X-c[1],Y-c[2]; bl|=(np.abs(dx*c[3]+dy*c[4])<c[5])&(np.abs(-dx*c[4]+dy*c[3])<c[6])
    SOFT={'sea','leafc','bough','tuft','far','flame','water','ground'}; LOOSE={'rock','pine','leaf','bloom','hay','bark','cloth','glow'}; pv=[];pf=[];pm=[]
    for f in F_:
        if f[2] in SOFT or f[4] in('door','homedoor','inndoor','wheel','sails','crystal'): continue
        b0=len(pv); pv+=[tuple(p) for p in f[0]]; pf.append(tuple(range(b0,b0+len(f[0])))); pm.append(f[2])
    pb=BVHTree.FromPolygons(pv,pf); r=cell*.6; auto=np.zeros_like(bl); up_=Hf.copy()
    for j in range(ny):
        for i in range(nx):
            if bl[j,i]: continue
            x,y,z=gx[i],gy[j],Hf[j,i]; h_,_,k,_=pb.ray_cast(Vector((x,y,z+1.62)),Vector((0,0,-1)),1.60)
            if h_ is not None:
                e=h_[2]-z
                if e>.50 or(e>.14 and pm[k] in LOOSE): auto[j,i]=True; continue
                if e>.03: z=up_[j,i]=h_[2]
            for q in(.55,1.0,1.45):
                if any(pb.ray_cast(Vector((x,y,z+q)),Vector(d),r)[0] is not None for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0))): auto[j,i]=True; break
    if 'free' in light: q=light['free'](X,Y); auto&=~q; up_=np.where(q,Hf,up_)      # known to be walkable whatever the probe says
    print('walk grid: hand-placed %d, found %d more, steps %d'%(bl.sum(),auto.sum(),(up_>Hf+.03).sum())); Hf=up_; bl=bl|auto
    bl[0]=bl[-1]=True; bl[:,0]=bl[:,-1]=True; D=np.where(bl,-ndi.distance_transform_edt(bl),ndi.distance_transform_edt(~bl))*cell; return x0,y1,nx,ny,gx,gy,X,Y,Hf,D
def regrid(area,ext,cell,floor,light):
    """GRID=1: renew only the walking grid of an area that is already baked"""
    o=sys.argv[1]; J=json.load(open(f'{o}/{area}.json')); B=bytearray(open(f'{o}/{area}.bin','rb').read()); _,_,nx,ny,_,_,_,_,Hf,D=walkgrid(ext,cell,floor,light); g=J['grid']; assert (g['nx'],g['nz'])==(nx,ny); g['zmin']=float(Hf.min())-1
    for k,a in(('h',np.clip((Hf-g['zmin'])*500,0,65535).astype(np.uint16)),('d',np.clip((D+2)/6*255,0,255).astype(np.uint8))): p,t,n=J['at'][k]; b=a.tobytes(); assert n==a.size and t==a.dtype.name; B[p:p+len(b)]=b
    open(f'{o}/{area}.bin','wb').write(B); json.dump(J,open(f'{o}/{area}.json','w'),separators=(',',':')); np.save(f'{o}/{area}_d.npy',D); np.save(f'{o}/{area}_h.npy',Hf); print(area,'grid renewed %.0fs'%(time.time()-T0)); sys.stdout.flush(); os._exit(0)
def finish(area,light,ext=None,cell=.25,samples=48,size=2048,ground=None,density=None,floor=None):
    if os.environ.get('PROPS'): open(os.environ['PROPS'],'w').write(json.dumps(PROPS)); sys.stdout.flush(); os._exit(0)
    print(area,'faces',len(F_),'%.0fs'%(time.time()-T0)); sc=bpy.context.scene
    if os.environ.get('GRID'): regrid(area,ext,cell,floor,light)
    for o in list(sc.objects): bpy.data.objects.remove(o)      # the startup cube would sit in the middle of the room and block the light
    # rectangles: every face owns a patch of the lightmap; the terrain shares one big chart
    lm=[i for i,f in enumerate(F_) if f[2] not in VC and f[5]!='ground']; lo,hi=2.,60.; gr=None
    S1=np.array([np.linalg.norm(F_[i][0][1]-F_[i][0][0]) for i in lm]); S2=np.array([np.linalg.norm(F_[i][0][-1]-F_[i][0][0]) if len(F_[i][0])==4 else np.linalg.norm(F_[i][0][2]-(F_[i][0][0]+F_[i][0][1])/2) for i in lm])
    def pack(k):
        w=np.maximum(2,np.ceil(S1*k)).astype(int)+2; h=np.maximum(2,np.ceil(S2*k)).astype(int)+2; w=np.minimum(w,1022); h=np.minimum(h,1022); o=np.argsort(-h,kind='stable'); y0=0; X0=0
        gw=gh=0
        if ground: gw,gh=ground
        x,y,rh=gw,0,0; pos=np.zeros((len(lm),2),int)
        for i in o:
            if x+w[i]>size: y+=rh; x=gw if y<gh else 0; rh=0
            if y+h[i]>size: return None
            rh=rh or h[i]; pos[i]=x,y; x+=w[i]
        return pos,w,h
    for _ in range(16):
        m=(lo+hi)/2; p=pack(m)
        if p: best,lo=p,m
        else: hi=m
    print('lightmap texels/m %.1f'%lo); pos,w,h=best; BU={};RU={}
    for k,i in enumerate(lm):
        x,y=pos[k]+1; a,b=w[k]-2,h[k]-2; n=len(F_[i][0]); f=lambda e:[(x+e,y+b-e),(x+a-e,y+b-e),(x+a-e,y+e),(x+e,y+e)] if n==4 else [(x+e,y+b-e),(x+a-e,y+b-e),(x+a/2,y+e)]; BU[i]=f(0); RU[i]=f(.5)
    if ground:
        g_=np.concatenate([f[0] for f in F_ if f[5]=='ground']); (x0,y0),(x1,y1)=g_[:,:2].min(0),g_[:,:2].max(0); gw,gh=ground
        for i,f in enumerate(F_):
            if f[5]=='ground': BU[i]=RU[i]=[(2+(p[0]-x0)/(x1-x0)*(gw-4),2+(y1-p[1])/(y1-y0)*(gh-4)) for p in f[0]]
    # --- one Blender object for everything that casts or receives
    vs=[];fs=[];uv=[];mi=[];sm=[]; names=sorted({f[2] for f in F_}); key={}
    for i,f in enumerate(F_):
        if f[2] in('leafc','bough','tuft','far','sea'): continue
        ids=[]
        for p in f[0]:
            q=(round(p[0],4),round(p[1],4),round(p[2],4),0 if f[6] else i+1)
            if q not in key: key[q]=len(vs); vs.append(q[:3])
            ids.append(key[q])
        if len(set(ids))<3: continue
        fs.append(ids); uv+=[(u/size,1-v/size) for u,v in BU.get(i,[(0,0)]*len(ids))]; mi.append(names.index(f[2])); sm.append(f[6])
    me=bpy.data.meshes.new('w'); me.from_pydata(vs,[],fs); ob=bpy.data.objects.new('w',me); sc.collection.objects.link(ob); l=me.uv_layers.new(name='u'); l.data.foreach_set('uv',np.array(uv,np.float32).ravel()); me.polygons.foreach_set('use_smooth',sm); me.polygons.foreach_set('material_index',mi)
    im=bpy.data.images.new('lm',size,size,float_buffer=True); EM=dict(glow=2.2,flame=5.)
    for n in names:
        mt=bpy.data.materials.new(n); mt.use_nodes=True; nt=mt.node_tree; b=[q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'][0]; c=(tex.MEAN[n]/255)**2.2 if n in tex.MEAN else V(.4,.4,.4); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0
        if n in EM: b.inputs['Emission Color'].default_value=(1,.62,.28,1); b.inputs['Emission Strength'].default_value=EM[n]
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.nodes.active=t; me.materials.append(mt)
    me.update(); sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=int(os.environ.get('SPP',samples)); sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=3; sc.cycles.sample_clamp_indirect=4
    W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; bg=[q for q in W.node_tree.nodes if q.type=='BACKGROUND'][0]; bg.inputs[0].default_value=(*light['sky'],1); bg.inputs[1].default_value=light['sky_k']
    sd=None
    if 'sun' in light:
        L=bpy.data.lights.new('s','SUN'); L.energy=light['sun_k']; L.color=light['sun_c']; L.angle=radians(light.get('soft',2.)); o=bpy.data.objects.new('s',L); sd=nz(V(*light['sun'])); o.rotation_euler=Vector(sd).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(o)
    for a in light.get('area',[]):
        L=bpy.data.lights.new('a','AREA'); L.shape='RECTANGLE'; L.size,L.size_y=a['size']; L.energy=a['k']; L.color=a['c']; o=bpy.data.objects.new('a',L); o.location=a['p']; o.rotation_euler=(-Vector(a['d'])).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(o)
    for a in light.get('point',[]): L=bpy.data.lights.new('p','POINT'); L.energy=a['k']; L.color=a['c']; L.shadow_soft_size=a.get('r',.15); o=bpy.data.objects.new('p',L); o.location=a['p']; sc.collection.objects.link(o)
    bpy.context.view_layer.objects.active=ob; ob.select_set(True); b=sc.render.bake; b.margin=2; b.margin_type='EXTEND'; b.use_pass_direct=True; b.use_pass_indirect=True; b.use_pass_color=False
    bpy.ops.object.bake(type='DIFFUSE'); px=np.array(im.pixels[:],np.float32).reshape(size,size,4)[::-1,:,:3]; print('baked %.0fs'%(time.time()-T0))
    if ground: g=px[:ground[1],:ground[0]]; g[:]=ndi.gaussian_filter(g,(.7,.7,0))
    if light.get('smooth'):      # many small lamps make grain: take out single hot texels, then blur a little inside what is covered
        from scipy.ndimage import median_filter,gaussian_filter
        on=(px.sum(2)>0).astype(np.float32); med=np.stack([median_filter(px[...,c],5) for c in range(3)],2); med=np.where(on[...,None]*(med.sum(2,keepdims=True)>0),med,px); w=gaussian_filter(on,light['smooth'])+1e-6; px=np.stack([gaussian_filter(med[...,c]*on,light['smooth'])/w for c in range(3)],2)*(w>.12)[...,None]
    lum=px[px.sum(2)>0]; K=float(np.percentile(lum,99.3)); print('light p50 %.2f p99 %.2f'%(np.median(lum),K)); K=light.get('exp',K); LMP=Image.fromarray((np.clip(px/K,0,1)**(1/2.2)*255).astype(np.uint8))
    # --- leaves, needles and lamps: light worked out per corner
    tris=[]; tv_=[]
    for f in F_:
        if f[2] in('tuft','far','sea'): continue
        b0=len(tv_); tv_+=[tuple(p) for p in f[0]]; tris.append(tuple(range(b0,b0+len(f[0]))))
    bv=BVHTree.FromPolygons(tv_,tris); sky=np.array(light['sky'])*light['sky_k']; sunv=np.array(light.get('sun_c',(1,1,1)))*light.get('sun_k',0)/pi; cache={}
    def lit(p,n,c,r):
        k=(round(p[0],2),round(p[1],2),round(p[2],2))
        if k not in cache:
            sh=1.
            if sd is not None: sh=float(np.mean([bv.ray_cast(Vector(p+nz(p-c)*.30*min(r,1)+sd*.25),Vector(nz(sd+j)))[0] is None for j in((0,0,0),(.05,.03,0),(-.04,.05,.02))]))
            cache[k]=sh
        nd=max(0,np.dot(nz(n),sd))*.75+.25 if sd is not None else 0; ao=.42+.58*np.clip(.5+.5*nz(n)[2],0,1); return sky*ao*1.1+sunv*nd*cache[k]
    P=[];U=[];U2=[];C_=[];FA=[];IDX={}; nv=0
    ar=lambda t,n:np.array(t,float) if np.ndim(t)==2 else np.tile(np.array(t,float),(n,1))
    for i,f in enumerate(F_):
        n=len(f[0]); t=ar(f[3],n)
        if f[2] in VC and f[2] not in('glow','flame','far') and f[5]: t=t*np.array([lit(p,V(*q),np.asarray(f[5][2])@np.eye(3) if False else p-nz(V(*q)),f[5][3]) for p,q in zip(f[0],f[5][1])])/light.get('vk',1.)
        w_=np.asarray(f[1],float); w_=w_*0 if f[2] in('ground','far') else w_-np.floor(w_.min(0)) if np.abs(w_).max()>30 else w_; assert np.abs(w_).max()<40,(f[2],np.abs(w_).max(),np.asarray(f[0]).tolist())
        P.append(f[0]);U.append(w_);U2.append(np.array(RU.get(i,[(size-.5,size-.5)]*n))/size);C_.append(t); FA.append(np.full(n,f[2] in('far','sea'))); k=(f[4],f[2]); IDX.setdefault(k,[]).extend([nv,nv+1,nv+2]+([nv,nv+2,nv+3] if n==4 else [])); nv+=n
    P=np.concatenate(P); g=np.stack([P[:,0],P[:,2],-P[:,1]],1).astype(np.float32); U=np.concatenate(U).astype(np.float32); U2=np.clip(np.concatenate(U2)*65535,0,65535).astype(np.uint16); CM=2.; C_=np.clip(np.concatenate(C_)/CM*255,0,255).astype(np.uint8)
    # weld identical corners
    FA=np.concatenate(FA); PS=min(400,int(32000/np.abs(g[~FA]).max())); g=np.where(FA[:,None],np.round(g*62.5)/62.5,np.round(g*PS)/PS); q=np.concatenate([FA[:,None].astype(np.int64),np.round(g*500).astype(np.int64),np.round(U*2000).astype(np.int64),U2.astype(np.int64),C_.astype(np.int64)],1); _,first,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); g,U,U2,C_,FA=g[first],U[first],U2[first],C_[first],FA[first]
    ix=[];parts=[]
    for (gn,m),l in sorted(IDX.items()): l=inv[np.array(l)].reshape(-1,3); l=l[(l[:,0]!=l[:,1])&(l[:,1]!=l[:,2])&(l[:,0]!=l[:,2])]; parts.append(dict(g=gn,m=m,s=sum(len(a) for a in ix)*3,n=len(l)*3)); ix.append(l)
    ix=np.concatenate(ix).astype(np.uint32).ravel(); print('verts',len(g),'tris',len(ix)//3,'parts',len(parts))
    x0,y1,nx,ny,gx,gy,X,Y,Hf,D=walkgrid(ext,cell,floor,light); top=np.zeros_like(X); su=np.ones_like(X)
    hv=[];hf=[]
    for f in F_:
        if f[2] in('leafc','bough','tuft','far','sea','leaf','glow','flame','bloom'): continue
        if f[4]=='' or f[4]: b0=len(hv); hv+=[tuple(p) for p in f[0]]; hf.append(tuple(range(b0,b0+len(f[0]))))
    bh=BVHTree.FromPolygons(hv,hf)
    for j in range(ny):
        for i in range(nx):
            h_=bh.ray_cast(Vector((gx[i],gy[j],60)),Vector((0,0,-1)))[0]; top[j,i]=h_[2] if h_ is not None else 0
            if sd is not None and D[j,i]>-.3: su[j,i]=bv.ray_cast(Vector((gx[i],gy[j],Hf[j,i]+.9)),Vector(sd))[0] is None
    su=ndi.gaussian_filter(su,1.6); zmin=float(Hf.min())-1; q8=lambda a,lo_,hi_:np.clip((a-lo_)/(hi_-lo_)*255,0,255).astype(np.uint8)
    hq=np.clip((Hf-zmin)*500,0,65535).astype(np.uint16)
    piv={k:[round(v[0],3),round(v[2],3),round(-v[1],3)] for k,v in PIV.items()}; o=sys.argv[1]; extra=dict(light.get('extra',{})); LMP.save(f'{o}/{area}_light.jpg','JPEG',quality=88,subsampling=0)
    if 'mask' in extra: open(f'{o}/{area}_mask.jpg','wb').write(extra.pop('mask'))
    gp=np.round(g*np.where(FA[:,None],62.5,PS)); print('largest coordinate',np.abs(gp).max(),'largest uv',np.abs(U).max()); assert np.abs(gp).max()<32767 and np.abs(U).max()<40
    bl_=[('pos',gp.astype(np.int16)),('uv',np.round(U*800).astype(np.int16)),('uv2',U2),('col',C_),('far',FA.astype(np.uint8)),('idx',ix),('h',hq),('d',q8(D,-2,4)),('top',q8(top,-2,28)),('sun',q8(su,0,1))]; at_={}; buf=b''
    for k,a in bl_: buf+=b'\0'*(-len(buf)%4); at_[k]=[len(buf),a.dtype.name,int(a.size)]; buf+=a.tobytes()
    open(f'{o}/{area}.bin','wb').write(buf)
    json.dump(dict(n=len(g),ps=PS,at=at_,parts=parts,piv=piv,cm=CM,lk=K,vk=light.get('vk',1.),grid=dict(x0=x0,z0=-y1,nx=nx,nz=ny,c=cell,zmin=zmin),**extra),open(f'{o}/{area}.json','w'),separators=(',',':')); np.save(f'{o}/{area}_d.npy',D); vb={}
    for p in parts: vb[p['m']]=vb.get(p['m'],0)+p['n']//3
    print(area,'bin MB %.2f'%(len(buf)/1e6),'%.0fs'%(time.time()-T0),'triangles',sorted(vb.items(),key=lambda a:-a[1])[:12])
def mask(ext,size,f):
    """ground blend map: r = first layer, g = second, b = third"""
    x0,y0,x1,y1=ext; X,Y=np.meshgrid(x0+(np.arange(size)+.5)/size*(x1-x0),y1-(np.arange(size)+.5)/size*(y1-y0)); a=np.stack(f(X,Y),-1); im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); b=io.BytesIO(); im.save(b,'JPEG',quality=90,subsampling=0); return b.getvalue()
def terrain(ext,step,H,mat='ground'):
    x0,y0,x1,y1=ext; nx,ny=round((x1-x0)/step),round((y1-y0)/step); xs=np.linspace(x0,x1,nx+1); ys=np.linspace(y0,y1,ny+1); X,Y=np.meshgrid(xs,ys); Z=H(X,Y)
    for j in range(ny):
        for i in range(nx): q=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]; face([(X[a],Y[a],Z[a]) for a in q],[(X[a],-Y[a]) for a in q],mat,(1,1,1),'ground',True)

def gwin(w,h,lit=0,t=(.95,.97,1.08),d=.16):
    """a pointed castle window on a wall that faces -y, standing on z=0: leaded glass deep between dressed stones, with a sill. lit: 0 dark, 1 candle light, 2 cold light"""
    a=w*.85; n=5; e=[(w/2*(1-(i/n)**1.7),h-a+a*sin(pi/2*i/n)**.92) for i in range(n+1)]; L=[(-w/2,0)]+[(-x,z) for x,z in e]; Rr=[(w/2,0)]+e
    lo,hi=(((.07,.10,.19),(.30,.42,.62)),((.95,.46,.12),(1.5,1.05,.48)),((.12,.50,.62),(.55,1.15,1.25)))[lit]; col=lambda z:tuple(np.array(lo)+(np.array(hi)-np.array(lo))*(z/h if lit!=1 else 1-abs(z/h-.4)))
    for i in range(len(L)-1):
        (x0,z0),(x1,z1)=L[i],L[i+1]; f=[V(x0,-.02,z0),V(-x0,-.02,z0),V(-x1,-.02,z1),V(x1,-.02,z1)]; c=[col(z0),col(z0),col(z1),col(z1)]
        if abs(x1)<1e-6: face(f[:3],[(0,0)]*3,'glow',c[:3])
        else: face(f,[(0,0)]*4,'glow',c)
    k=w*.045; [box((0,-.05,(h-a*.15)/2),(k,.03,h-a*.15),'iron',(.5,.5,.6))]; m=max(2,int(round(h/w*1.5)))
    for i in range(1,m): z=(h-a)*i/(m-1) if m>1 else 0; box((0,-.045,z),(w,.025,k),'iron',(.5,.5,.6))
    b=w*.24
    for s in(-1,1):
        q=max(2,int(round((h-a)/(w*.55)))); zz=(h-a)/q
        for i in range(q): box((s*(w/2+b*(.5+.18*(i%2))),-d/2,zz*(i+.5)),(b*(1+.36*(i%2)),d,zz*.95),'stone',tuple(np.array(t)*(1.0 if i%2 else .92)))
        for i in range(n):
            (x0,z0),(x1,z1)=e[i],e[i+1]; g=lambda x,z:(x+b*1.05*cos(pi/2*((z-(h-a))/a)),z+b*1.15*(z-(h-a))/a); o0,o1=g(x0,z0),g(x1,z1); P=[(s*x0,-d,z0),(s*o0[0],-d,o0[1]),(s*o1[0],-d,o1[1]),(s*x1,-d,z1)]; tt=tuple(np.array(t)*(.94+.12*(i%2)))
            quad(*(P if s>0 else P[::-1]),'stone',tt); U=[(s*x0,-.02,z0),(s*x0,-d,z0),(s*x1,-d,z1),(s*x1,-.02,z1)]; quad(*(U if s>0 else U[::-1]),'stone',tuple(np.array(t)*.6)); O=[(s*o0[0],-d,o0[1]),(s*o0[0],0,o0[1]),(s*o1[0],0,o1[1]),(s*o1[0],-d,o1[1])]; quad(*(O if s>0 else O[::-1]),'stone',tuple(np.array(t)*.9))
    box((0,-d*.75,-b*.42),(w+b*3.2,d*1.5,b*.8),'stone',tuple(np.array(t)*1.06))

def fruit(kind,x,y,z,r=.055):
    if kind=='bread': blob((x,y,z),(r*1.9,r*1.25,r*.95),'plaster',1,.06,tv((1.30,.74,.32),.08)); return
    t={'apple':(1.45,.17,.12),'gold':(1.62,1.18,.16),'green':(.62,1.12,.20)}[kind]; blob((x,y,z),{'apple':(r,r,r*.92),'gold':(r*1.18,r*.88,r*.88),'green':(r*.90,r*.90,r*1.18)}[kind],'plaster',1,.03,tv(t,.10)); beam((x,y,z+r*.8),(x+r*.2,y,z+r*1.35),.010,mat='beam')
def fruitbowl(kind,x,y,z,r=.30):
    """a clay bowl with a heap of real fruit in it"""
    lathe([(r*.42,0),(r*.50,.02),(r*.92,.12),(r*1.04,.17),(r*.96,.175),(r*.80,.10),(0,.08)],'plaster',(x,y,z),14,{'apple':(.50,.78,.98),'gold':(.92,.52,.34),'green':(1.1,.92,.66),'bread':(.96,.66,.42)}[kind]); q=.058 if kind!='bread' else .066
    for n,rr,h in((8,.72,.135),(5,.42,.205),(1,0,.285)):
        if kind=='bread' and n==8: n=5
        o=R.uniform(0,6.28)
        for i in range(n): a=o+i*2*pi/n; fruit(kind,x+cos(a)*r*rr,y+sin(a)*r*rr,z+h+R.uniform(-.008,.008),q*R.uniform(.93,1.08))
def daisies(x,y,z=0,s=.5,n=5,cols=((1.75,1.72,1.62),),g=(.46,.92,.24)):
    """a clump of real flowers: bent blades of grass, thin stems, heads with separate cupped petals round a raised yellow middle"""
    p=V(x,y,z-.03); up=lambda v,m,t:face(v,[(.1,.1),(.9,.1),(.5,.9),(.1,.9)][:len(v)],m,t,('n',[(0,0,1)]*len(v),p,1),False)
    for i in range(11):
        a=R.uniform(0,2*pi); r=R.uniform(0,.42)*s; h=R.uniform(.45,.95)*s; o=p+V(cos(a)*r,sin(a)*r,0); b=a+R.uniform(-.8,.8); w=V(-sin(b),cos(b),0)*.030*(.6+s); lean=V(cos(b),sin(b),0)*h*R.uniform(.12,.40); m=o+lean*.35+V(0,0,h*.62); t=o+lean+V(0,0,h); c=tv(g,.16); lo=tuple(np.array(c)*.62)
        up([o-w,o+w,m+w*.7,m-w*.7],'bloom',lo); up([m-w*.7,m+w*.7,t],'bloom',tuple(np.array(c)*1.18))
    for i in range(n):
        a=R.uniform(0,2*pi); r=R.uniform(.05,.46)*s; h=R.uniform(.75,1.15)*s; o=p+V(cos(a)*r*.6,sin(a)*r*.6,0); c=p+V(cos(a)*r,sin(a)*r,h); w=V(-sin(a),cos(a),0)*.007; up([o-w,o+w,c+w,c-w],'bloom',tuple(np.array(g)*.8))
        nn=nz(V(cos(a)*.45+R.uniform(-.25,.25),sin(a)*.45+R.uniform(-.25,.25),1)); e1=nz(np.cross(nn,V(.3,.9,.1))); e2=np.cross(nn,e1); q=R.uniform(.040,.056)*(.75+.5*s); col=cols[int(R.integers(len(cols)))]; a0=R.uniform(0,6.28)
        for k in range(7):
            u=a0+k*2*pi/7; d=e1*cos(u)+e2*sin(u); v=e1*-sin(u)+e2*cos(u); A=c+d*q*.22; T=c+d*q*1.12+nn*q*.26; mid=c+d*q*.72+nn*q*.06; cc=tuple(np.array(col)*(.90+.14*(k%2)))
            up([A,mid-v*q*.30,T],'bloom',cc); up([A,T,mid+v*q*.30],'bloom',tuple(np.array(cc)*.93))
        for k in range(5): u,u2=k*2*pi/5,(k+1)*2*pi/5; up([c+(e1*cos(u)+e2*sin(u))*q*.34+nn*q*.05,c+(e1*cos(u2)+e2*sin(u2))*q*.34+nn*q*.05,c+nn*q*.30],'bloom',(1.75,1.12,.16))
