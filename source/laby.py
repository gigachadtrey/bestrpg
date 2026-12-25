"""The maze below the keep: the third run from the giant. Corridors 4 m wide on a 5 m grid, dead ends, and a hall at the way out. Blender axes, +Y is further in.
On the right way a red pennant hangs behind every fork."""
import ast
from math import degrees,atan2,radians,cos,sin,pi
from worldkit import *
HERE=os.path.dirname(os.path.abspath(__file__)); C=(.74,.84,.84); DK=(.46,.55,.60); DECO=[]; PT=[]; AL=[]; VI=(.7,.4,1.)
exec(compile(ast.Module([n for n in ast.parse(open(HERE+'/castle.py').read()).body if isinstance(n,ast.FunctionDef) and n.name not in('room','door','H','inside','wall')],[]),'castle.py','exec'))
NX,NY,P,W,Hh=8,7,5.,2.,4.8; D4=((0,1),(1,0),(0,-1),(-1,0)); S0=(3,0); FILL=1.3
cx=lambda i:(i-(NX-1)/2)*P; cy=lambda j:j*P+2.5
def gen(seed):
    g=np.random.default_rng(seed); L=set(); seen={S0}; st=[S0]
    while st:
        c=st[-1]; o=[(c[0]+a,c[1]+b) for a,b in D4 if 0<=c[0]+a<NX and 0<=c[1]+b<NY and (c[0]+a,c[1]+b) not in seen]
        if not o or g.random()<.22 and len(st)>3 and any((q[0]+a,q[1]+b) not in seen and 0<=q[0]+a<NX and 0<=q[1]+b<NY for q in st[:-1] for a,b in D4): st.pop(); continue
        n=o[g.integers(len(o))]; L.add(frozenset((c,n))); seen.add(n); st.append(n)
    if len(seen)<NX*NY: return None
    nb=lambda c:[(c[0]+a,c[1]+b) for a,b in D4 if frozenset((c,(c[0]+a,c[1]+b))) in L]
    def way(e):
        fr={S0:None}; q=[S0]
        for c in q:
            for n in nb(c):
                if n not in fr: fr[n]=c; q.append(n)
        r=[e]
        while fr[r[-1]]: r.append(fr[r[-1]])
        return r[::-1]
    best=None
    for i in range(1,NX-1):
        w=way((i,NY-1)); d=[c for c in seen if len(nb(c))==1 and c not in(S0,w[-1])]; f=sum(len(nb(c))>2 for c in w[1:-1]); sc=f*2+len(d)-abs(len(w)-25)*1.2-(4 if len(nb(S0))>1 else 0)
        if best is None or sc>best[0]: best=(sc,w,d,L,nb)
    return best
Z=max((q for q in map(gen,range(4000)) if q),key=lambda q:q[0]); _,WAY,DEAD,LK,nb=Z; EX=WAY[-1]; ex=cx(EX[0])
print('maze: way',len(WAY),'dead ends',len(DEAD),'forks',sum(len(nb(c))>2 for c in WAY))
for j in range(NY-1,-1,-1): print(' '.join(('S' if (i,j)==S0 else 'E' if (i,j)==EX else 'x' if (i,j) in DEAD else 'o' if (i,j) in WAY else '.')+('-' if frozenset(((i,j),(i+1,j))) in LK else ' ') for i in range(NX))); print(' '.join('| ' if frozenset(((i,j),(i,j-1))) in LK else '  ' for i in range(NX)))
if os.environ.get('LOOKAT')=='count': sys.exit()
FT=(.56,.62,.66)
def face_(x0,x1,y,z0,z1,t=C):      # a wall seen from the south
    quad((x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),'stone',t,div=2.4)
def slab(x0,y0,x1,y1): quad((x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0),'stone',FT,div=2.2); quad((x0,y1,Hh),(x1,y1,Hh),(x1,y0,Hh),(x0,y0,Hh),'stone',(.50,.56,.60),div=2.2)
def gate_(y):      # an old portcullis over a walled-up arch: nothing opens it
    for x in np.arange(-1.2,1.21,.3): beam((x,y-.14,0),(x,y-.14,3.1),.06,mat='iron',tint=(1.3,1.2,1.2))
    for z in(.5,1.4,2.3,3.1): beam((-1.3,y-.14,z),(1.3,y-.14,z),.05,.09,'iron',(1.3,1.2,1.2))
    quad((-1.3,y-.02,0),(1.3,y-.02,0),(1.3,y-.02,3.1),(-1.3,y-.02,3.1),'far',(.006,.007,.010)); [beam((s*1.42,y-.1,0),(s*1.42,y-.1,3.3),.30,.28,'stone',(1,1,1.08)) for s in(-1,1)]; beam((-1.7,y-.1,3.35),(1.7,y-.1,3.35),.32,.32,'stone',(1,1,1.08))
n_=0
for i in range(NX):
    for j in range(NY):
        c=(i,j); slab(cx(i)-W,cy(j)-W,cx(i)+W,cy(j)+W); shut=[]
        for k,(a,b) in enumerate(D4):
            o=(i+a,j+b); link=frozenset((c,o)) in LK or c==EX and k==0
            with at(cx(i),cy(j),0,-90*k):
                if link and (k<2):
                    for s in(-1,1):
                        q=((-W,W),(-W,W+1)) if s<0 else ((W,W+1),(W,W)); quad((*q[0],0),(*q[1],0),(*q[1],Hh),(*q[0],Hh),'stone',C)
                        box((s*(W-.10),W+.5,Hh/2),(.22,.62,Hh),'stone',(.92,.98,1.04)); box((s*(W-.14),W+.5,.22),(.34,.80,.44),'stone',DK); box((s*(W-.14),W+.5,Hh-.62),(.36,.80,.26),'stone',DK)
                    beam((-W,W+.5,Hh-.24),(W,W+.5,Hh-.24),.62,.46,'stone',DK); quad((-W,W,0),(W,W,0),(W,W+1,0),(-W,W+1,0),'stone',DK); quad((-W,W+1,Hh),(W,W+1,Hh),(W,W,Hh),(-W,W,Hh),'stone',DK)
                elif not link:
                    face_(-W,W,W,0,Hh/2); face_(-W,W,W,Hh/2,Hh,tuple(np.array(C)*.9)); beam((-W,W-.03,.16),(W,W-.03,.16),.10,.32,'stone',DK); shut.append(k)
        n_+=1; AL.append(dict(p=(cx(i),cy(j),Hh-.4),d=(0,0,-1),size=(3,3),k=17*FILL,c=(.50,.72,.95)))
        def on_(k,f,x,z,d=.02): r=radians(-90*k); f_=lambda u,v:(cx(i)+u*cos(r)-v*sin(r),cy(j)+u*sin(r)+v*cos(r)); X_,Y_=f_(x,W-d); return f(X_,Y_,z,-90*k-90)
        if c in DEAD:
            k=D4.index(tuple(np.array(c)-np.array(nb(c)[0]))) if tuple(np.array(c)-np.array(nb(c)[0])) in D4 else shut[0]
            with at(cx(i),cy(j),0,-90*k): gate_(W); rubble(-1.4,1.0,0,.4,5,.24); (barrel(1.5,1.3,0) if n_%2 else crate(1.45,1.35,0,.7))
            on_([q for q in shut if q!=k][0],lambda *a:torch(*a,52),0,2.3)
        elif shut:
            k=shut[n_%len(shut)]
            if (i+j)%2==0 or c in WAY: on_(k,lambda *a:torch(*a,66),0,2.4)
            if len(shut)>1 and n_%3==0:
                k2=[q for q in shut if q!=k][0]; on_(k2,lambda x,y,z,a:armor(x,y,z,a,n_%2==0),1.2,0,.40)
            elif n_%4==1: on_(k,lambda *a:rubble(a[0],a[1],0,.35,5,.24),-1.5,0,.4)
for a_,b_ in zip(WAY,WAY[1:]):      # the pennants
    if len(nb(a_))>2:
        k=D4.index((b_[0]-a_[0],b_[1]-a_[1]))
        with at(cx(a_[0]),cy(a_[1]),0,-90*k):
            for y,f in((W+.16,1),(W+.84,-1)):
                for u in(-1.05,0,1.05):
                    q=[(u-.40,y,Hh-.45),(u-.40,y,Hh-1.15),(u,y,Hh-1.55),(u+.40,y,Hh-1.15),(u+.40,y,Hh-.45)]; q=q if f>0 else q[::-1]
                    quad(q[1],q[3],q[4],q[0],'cloth',(.95,.10,.14)) if f>0 else quad(q[1],q[3],q[4],q[0],'cloth',(.95,.10,.14)); tri(q[1],q[2],q[3],'cloth',(.95,.10,.14))
# ---- the hall at the way out
hw,y0,y1,h=8.6,cy(NY-1)+W+1.,cy(NY-1)+W+25.,7.4; Yh=y0; m=8; HX=ex
with at(ex,0,0):
    for i in range(m):
        a,b=y0+(y1-y0)*i/m,y0+(y1-y0)*(i+1)/m
        for q in range(4): u0,u1=-hw+hw/2*q,-hw+hw/2*(q+1); quad((u0,a,0),(u1,a,0),(u1,b,0),(u0,b,0),'stone',(.58,.62,.70),div=2.4)
        for z0,z1 in((0,h/2),(h/2,h)): quad((-hw,a,z0),(-hw,b,z0),(-hw,b,z1),(-hw,a,z1),'stone',C,div=2.4); quad((hw,b,z0),(hw,a,z0),(hw,a,z1),(hw,b,z1),'stone',C,div=2.4)
        for q in(0,1): quad((-hw+hw*q,b,h),(hw*q,b,h),(hw*q,a,h),(-hw+hw*q,a,h),'plank',(.62,.50,.46),div=2.4)
        [beam((s*(hw-.03),a,.16),(s*(hw-.03),b,.16),.10,.32,'stone',DK) for s in(-1,1)]; beam((-hw,a+.01,h-.2),(hw,a+.01,h-.2),.34,.40,'beam',(.78,.70,.72)); AL.append(dict(p=(ex,(a+b)/2,h-.6),d=(0,0,-1),size=(hw*1.7,3),k=hw*6*FILL,c=(.55,.68,1.)))
    def ends(y,back,w,zt):
        q=lambda x0,x1,z0,z1:quad((x1,y,z0),(x0,y,z0),(x0,y,z1),(x1,y,z1),'stone',C,div=2.4) if back else quad((x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),'stone',C,div=2.4)
        for s0,s1 in((-hw,-w),(w,hw)): q(s0,s1,0,h/2); q(s0,s1,h/2,h)
        q(-w,w,zt,h); o=.10 if back else -.10
        for s in(-1,1): beam((s*(w+.17),y+o,0),(s*(w+.17),y+o,zt+.1),.36,.34,'stone',(1,1,1.08))
        beam((-w-.44,y+o,zt+.17),(w+.44,y+o,zt+.17),.36,.36,'stone',(1,1,1.08))
    ends(y0,True,W,Hh-.5); ends(y1,False,1.7,3.8); quad((-1.7,y1+.35,0),(1.7,y1+.35,0),(1.7,y1+.35,3.8),(-1.7,y1+.35,3.8),'far',(.03,.035,.05))
    for y in(y0+4.5,y0+12,y0+19.5):
        for s in(-1,1): torch(s*(hw-.02),y,2.5,180 if s>0 else 0,120); pillar(s*(hw-1.5),y+3.4,0,h-.2,.42)
    for y in(y0+8.2,y0+15.8):
        for s in(-1,1): banner(s*(hw-.02),y,5.6,180 if s>0 else 0,1.4,3.4)
    for s in(-1,1): armor(s*4.6,y1-.45,0,-90)
    rubble(-6.6,y0+2.0,0,1.0,9,.34); ringlight(0,y0+12,5.8,1.5,h,12,240); quad((-1.3,y0+13,.012),(1.3,y0+13,.012),(1.3,y1,.012),(-1.3,y1,.012),'cloth',(.52,.10,.15),div=3)
PT=[dict(p,p=(p['p'][0],p['p'][1],p['p'][2])) for p in PT]
def inside(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); k=np.zeros(np.broadcast(X,Y).shape,bool)
    for i in range(NX):
        for j in range(NY):
            k|=(abs(X-cx(i))<W-.05)&(abs(Y-cy(j))<W-.05)
            if frozenset(((i,j),(i+1,j))) in LK: k|=(abs(X-cx(i)-P/2)<1.)&(abs(Y-cy(j))<W-.22)
            if frozenset(((i,j),(i,j+1))) in LK or (i,j)==EX: k|=(abs(Y-cy(j)-P/2)<1.)&(abs(X-cx(i))<W-.22)
    return k|(abs(X-ex)<hw-.15)&(Y>y0+.1)&(Y<y1-.15)
xy=lambda c:[round(cx(c[0]),2),round(-cy(c[1]),2)]
finish('laby',dict(sky=(.40,.52,.80),sky_k=.3,exp=1.75,smooth=1.1,vk=1.4,block=lambda X,Y:~inside(X,Y),free=lambda X,Y:np.zeros(np.shape(X),bool),area=[dict(a,k=a['k']*1.4) for a in AL],point=[dict(a,k=a['k']*1.9) for a in PT],extra=dict(way=[xy(c) for c in WAY],dead=[xy(c)+xy(nb(c)[0]) for c in DEAD],hall=[round(ex,2),round(-y0,2),round(-y1,2)])),ext=(-22,-2,22,64),cell=.25,samples=24,size=2048,floor=lambda X,Y:np.zeros(np.broadcast(np.asarray(X,float),np.asarray(Y,float)).shape))
