"""The maze below the keep: the third run from the giant, at full speed. Corridors 6.4 m wide, six forks, four dead ends and a loop, and a hall at the way out. Blender axes, +Y is further in.
On the wall behind every fork hang two flags: the red one is on the side of the way out. What lies in the way is put there by battle/flight.js, which also reads the EDGES."""
import ast
from math import degrees,atan2,radians,cos,sin,pi
from worldkit import *
HERE=os.path.dirname(os.path.abspath(__file__)); C=(.74,.84,.84); DK=(.46,.55,.60); DECO=[]; PT=[]; AL=[]; VI=(.7,.4,1.)
exec(compile(ast.Module([n for n in ast.parse(open(HERE+'/castle.py').read()).body if isinstance(n,ast.FunctionDef) and n.name not in('room','door','H','inside','wall')],[]),'castle.py','exec'))
U_,W,Hh,OX=8.,3.2,4.8,-12.; D4=((0,1),(1,0),(0,-1),(-1,0)); FILL=1.3; N=lambda p:(p[0]*U_+OX,p[1]*U_)
A_,B_,C_,D_,E_,F__=(0,3),(-3,5),(0,8),(3,6),(6,9),(3,12); END=13.5
# way: its corners. l, r: what follows on the left and on the right at its end. ok: the side of the way out
EDGES={'0':dict(way=[(0,-1),A_],l='1',r='a',ok='l'),'1':dict(way=[A_,(-3,3),B_],l='3',r='2',ok='r'),'2':dict(way=[B_,(0,5),C_],l='5',r='4',ok='r'),
 '3':dict(way=[B_,(-6,5),(-6,8),(3,8),D_],l='6',r='d',ok='l'),'4':dict(way=[C_,(3,8),D_],l='6',r='d',ok='l'),'5':dict(way=[C_,(-6,8),(-6,5),(0,5),C_],l='5',r='4',ok='r'),
 '6':dict(way=[D_,(6,6),E_],l='7',r='e',ok='l'),'7':dict(way=[E_,(3,9),F__],l='f',r='8',ok='r'),'8':dict(way=[F__,(6,12),(6,END),(6,END+3)],hall=1),
 'a':dict(way=[A_,(3,3),(3,4.5)],dead=1),'d':dict(way=[D_,(1.5,6),(1.5,4.4)],dead=1),'e':dict(way=[E_,(9,9),(9,11)],dead=1),'f':dict(way=[F__,(0,12),(0,10)],dead=1)}
FORK=[(A_,0,'l'),(B_,0,'r'),(C_,0,'r'),(D_,2,'l'),(E_,0,'l'),(F__,0,'r')]
SEG=set()
for e in EDGES.values():
    for a,b in zip(e['way'],e['way'][1:]):
        if b[1]>END: continue
        SEG.add((min(a,b),max(a,b)))
R_=[]
for a,b in SEG: (x0,y0),(x1,y1)=N(a),N(b); R_.append((x0-W,y0-W,x1+W,(y1 if b[1]==END else y1+W)))
def isin(x,y): return any(a<x<c and b<y<d for a,b,c,d in R_)
if os.environ.get('LOOKAT')=='count':
    for y in np.arange(112,-16,-2.): print(''.join('#' if not isin(x,y) else '.' for x in np.arange(-66,70,1.)))
    sys.exit()
FT=(.56,.62,.66)
def cuts(v): 
    v=sorted({round(q,3) for q in v}); o=[]
    for a,b in zip(v,v[1:]): n=max(1,int(np.ceil((b-a)/3.3))); o+=[a+(b-a)*i/n for i in range(n)]
    return o+[v[-1]]
XS=cuts([q for r in R_ for q in(r[0],r[2])]); YS=cuts([q for r in R_ for q in(r[1],r[3])])
def face_(x0,x1,y,z0,z1,t=C): quad((x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),'stone',t,div=2.4)      # a wall seen from the south
for x0,x1 in zip(XS,XS[1:]):
    for y0,y1 in zip(YS,YS[1:]):
        x,y=(x0+x1)/2,(y0+y1)/2
        if not isin(x,y): continue
        quad((x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0),'stone',FT,div=2.2); quad((x0,y1,Hh),(x1,y1,Hh),(x1,y0,Hh),(x0,y0,Hh),'stone',(.50,.56,.60),div=2.2)
        ar=(x1-x0)*(y1-y0)
        if ar>3: AL.append(dict(p=(x,y,Hh-.4),d=(0,0,-1),size=(x1-x0,y1-y0),k=.80*ar*FILL,c=(.50,.72,.95)))
        for k,(a,b) in enumerate(D4):
            hx=(x1-x0)/2 if a==0 else (y1-y0)/2; px,py=x+a*(x1-x0)/2,y+b*(y1-y0)/2
            if isin(px+a*.05,py+b*.05) or (b==1 and abs(py-END*U_)<.01): continue
            with at(px,py,0,-90*k): face_(-hx,hx,0,0,Hh/2); face_(-hx,hx,0,Hh/2,Hh,tuple(np.array(C)*.9)); beam((-hx,-.03,.16),(hx,-.03,.16),.10,.32,'stone',DK)
def gate_():      # an old portcullis over a walled-up arch: nothing opens it
    for x in np.arange(-1.5,1.51,.3): beam((x,-.14,0),(x,-.14,3.3),.06,mat='iron',tint=(1.3,1.2,1.2))
    for z in(.5,1.4,2.3,3.2): beam((-1.6,-.14,z),(1.6,-.14,z),.05,.09,'iron',(1.3,1.2,1.2))
    quad((-1.6,-.02,0),(1.6,-.02,0),(1.6,-.02,3.3),(-1.6,-.02,3.3),'far',(.006,.007,.010)); [beam((s*1.74,-.1,0),(s*1.74,-.1,3.5),.32,.28,'stone',(1,1,1.08)) for s in(-1,1)]; beam((-2.0,-.1,3.55),(2.0,-.1,3.55),.32,.32,'stone',(1,1,1.08))
def flag(u,c):      # a long pennant on the wall behind a fork, seen from the way that leads there
    y=-.10; beam((u-.80,y,3.92),(u+.80,y,3.92),.07,mat='beam'); w=.68
    quad((u-w,y,2.3),(u+w,y,2.3),(u+w,y,3.9),(u-w,y,3.9),'cloth',c); tri((u-w,y,2.3),(u,y,1.45),(u+w,y,2.3),'cloth',c)
n_=0
for a,b in sorted(SEG):      # beams overhead, torches and what stands along the walls
    (x0,y0),(x1,y1)=N(a),N(b); L=abs(x1-x0)+abs(y1-y0); ud=x0==x1; m=int(L//8)
    for i in range(m+1):
        t=min(i*8+4.,L-1) ; x,y=(x0,y0+t) if ud else (x0+t,y0)
        ks=[k for k in((1,3) if ud else (0,2)) if not isin(x+D4[k][0]*(W+.3),y+D4[k][1]*(W+.3))]
        if len(ks)<2 or L-t<W: continue
        with at(x,y,0,0 if ud else 90): beam((-W,0,Hh-.24),(W,0,Hh-.24),.50,.46,'stone',DK); [box((s*(W-.10),0,Hh/2),(.22,.62,Hh),'stone',(.92,.98,1.04)) for s in(-1,1)]; [box((s*(W-.13),0,.22),(.32,.80,.44),'stone',DK) for s in(-1,1)]
        n_+=1; k=ks[n_%2]; d=D4[k]; r=radians(-90*k); f_=lambda u,v=.02:(x+d[0]*(W-v)+u*cos(r),y+d[1]*(W-v)+u*sin(r))
        X_,Y_=f_(2.0); torch(X_,Y_,2.4,-90*k-90,90)
        if n_%3==0: X_,Y_=f_(-2.0,.40); armor(X_,Y_,0,-90*k-90,n_%2==0)
        elif n_%3==1: X_,Y_=f_(-1.9,.3); rubble(X_,Y_,0,.35,5,.22)
for c,k,ok in FORK:
    x,y=N(c); d=D4[k]
    with at(x+d[0]*W,y+d[1]*W,0,-90*k): s=-1 if ok=='l' else 1; flag(s*2.0,(1.,.07,.11)); flag(-s*2.0,(.10,.22,.72))
    r=radians(-90*k); torch(x+d[0]*(W-.02),y+d[1]*(W-.02),2.3,-90*k-90,150)
for e in EDGES.values():
    if e.get('dead'):
        a,b=e['way'][-2:]; k=D4.index((int(np.sign(b[0]-a[0])),int(np.sign(b[1]-a[1])))); x,y=N(b); d=D4[k]
        with at(x+d[0]*W,y+d[1]*W,0,-90*k): gate_()
        for s in(-1,1): r=radians(-90*k); torch(x+d[0]*(W-.02)+s*2.5*cos(r),y+d[1]*(W-.02)+s*2.5*sin(r),2.4,-90*k-90,70)
# the way in: they fell through here
x,y=N((0,-1)); quad((x-1.6,y-W+.03,0),(x+1.6,y-W+.03,0),(x+1.6,y-W+.03,3.4),(x-1.6,y-W+.03,3.4),'far',(.006,.007,.010)) if False else rubble(x-1.4,y-W+.8,0,1.0,9,.34)
# ---- the hall at the way out
ex=N((6,0))[0]; hw,y0,y1,h=8.6,END*U_,END*U_+24.,7.4; m=8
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
        for s in(-1,1): torch(s*(hw-.02),y,2.5,180 if s>0 else 0,120); box((s*(hw-.14),y+3.4,h/2),(.28,.6,h),'stone',(.92,.98,1.04))
    for y in(y0+8.2,y0+15.8):
        for s in(-1,1): banner(s*(hw-.02),y,5.6,180 if s>0 else 0,1.4,3.4)
    for s in(-1,1): armor(s*4.6,y1-.45,0,-90)
    rubble(-6.6,y0+2.0,0,1.0,9,.34); ringlight(0,y0+12,5.8,1.5,h,12,240); quad((-1.3,y0+13,.012),(1.3,y0+13,.012),(1.3,y1,.012),(-1.3,y1,.012),'cloth',(.52,.10,.15),div=3)
PT=[dict(p,p=(p['p'][0],p['p'][1],p['p'][2])) for p in PT]
def inside(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); k=np.zeros(np.broadcast(X,Y).shape,bool)
    for a,b,c,d in R_: k|=(X>a+.05)&(X<c-.05)&(Y>b+.05)&(Y<d+(.3 if abs(d-y0)<.01 else -.05))
    return k|(abs(X-ex)<hw-.15)&(Y>y0+.1)&(Y<y1-.15)
E3={k:dict(e,way=[[round(N(p)[0],2),round(-N(p)[1],2)] for p in e['way']]) for k,e in EDGES.items()}
print('lights',len(AL),len(PT),'faces',len(F_))
finish('laby',dict(sky=(.40,.52,.80),sky_k=.3,exp=1.75,smooth=1.1,vk=1.4,block=lambda X,Y:~inside(X,Y),free=lambda X,Y:np.zeros(np.shape(X),bool),area=[dict(a,k=a['k']*1.4) for a in AL],point=[dict(a,k=a['k']*1.9) for a in PT],extra=dict(edges=E3,hall=[round(ex,2),round(-y0,2),round(-y1,2)])),ext=(-66,-16,68,136),cell=.5,samples=16,size=2560,floor=lambda X,Y:np.zeros(np.broadcast(np.asarray(X,float),np.asarray(Y,float)).shape))
