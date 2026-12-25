"""The elder's house in Sunwell, inside: one low clay room with a bed, a corner hearth, shelves of jars, and a very old key on the wall. Seen from the open south side, door in the back wall, like the inn."""
from worldkit import *
W,D,H=7.4,5.4,2.85; x0,x1=-W/2,W/2; y0,y1=-D/2,D/2; DX=-1.9; CL=(1.02,.80,.58)
quad((x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0),'dirt',(1.10,.92,.74),div=1.1); quad((x0,y0,-.35),(x1,y0,-.35),(x1,y0,0),(x0,y0,0),'plaster',CL)
def wall(p,q,n):
    p,q=V(*p,0),V(*q,0); u=lambda z:V(0,0,z); i=V(*n,0); quad(p,q,q+u(.8),p+u(.8),'plaster',tuple(np.array(CL)*(.72,.70,.68)),div=1.3); quad(p+u(.8),q+u(.8),q+u(H),p+u(H),'plaster',CL,div=1.3); beam(p+u(.80)+i*.02,q+u(.80)+i*.02,.05,.05,mat='plaster',tint=(.62,.40,.30))
wall((x0,y1),(DX-.5,y1),(0,-1)); wall((DX+.5,y1),(x1,y1),(0,-1)); wall((x0,y0),(x0,y1),(1,0)); wall((x1,y1),(x1,y0),(-1,0))
quad((DX-.5,y1,2.0),(DX+.5,y1,2.0),(DX+.5,y1,H),(DX-.5,y1,H),'plaster',CL); box((0,y1+.12,H+.02),(W+.5,.26,.14),'plaster',CL); [box((s*(W/2+.12),0,H+.02),(.26,D,.14),'plaster',CL) for s in(-1,1)]
for x in np.arange(-3.2,3.3,.92): beam((x,y1,H-.10),(x,y0+1.9,H-.12+.03*sin(x*7)),.15,.16,tint=(.86,.74,.62))
# where the plaster has come off there are mud bricks, and long cracks run up from the floor
def scab(c,ax,r,sd):
    q=np.random.default_rng(sd); P=[(cos(a)*r*q.uniform(.6,1.1)*1.3,sin(a)*r*q.uniform(.6,1.1)) for a in np.arange(8)*pi/4]; L=lambda a,b:V(*c)+V(*ax)*a+V(0,0,b)
    [tri(L(0,0),L(*P[i]),L(*P[(i+1)%8]),'stone',(1.12,.78,.54)) for i in range(8)]
def crack(p,ax,n,sd):
    q=np.random.default_rng(sd); a,z=0.,0.; X=V(*ax)
    for i in range(n):
        a2=a+q.uniform(-.16,.16); z2=z+q.uniform(.12,.26); w=.020*(1-i/n)+.004; f=lambda u,v:V(*p)+X*u+V(0,0,v); quad(f(a-w,z),f(a+w,z),f(a2+w*.8,z2),f(a2-w*.8,z2),'iron',(.13,.09,.07)); a,z=a2,z2
scab((-3.2,y1-.012,2.05),(1,0,0),.34,1); scab((3.15,y1-.012,.42),(1,0,0),.36,2); scab((x0+.012,.6,1.9),(0,1,0),.42,3); scab((x1-.012,-1.2,1.75),(0,-1,0),.34,4)
crack((-.85,y1-.014,.85),(1,0,0),9,5); crack((x0+.014,-.9,.2),(0,1,0),11,6); crack((3.0,y1-.014,1.0),(1,0,0),8,7)
with dyn('door',(DX-.47,y1-.02,0)): [box((DX-.47+.94*(k+.5)/5,y1-.02,1.01),(.18,.05,2.0),'plank',tv((.62,.50,.40),.12)) for k in range(5)]; [box((DX,y1-.055,z),(.90,.03,.12),'plank',(.48,.38,.30)) for z in(.4,1.6)]; lathe([(.03,0),(.03,.05)],'iron',(DX+.36,y1-.10,1.0),8,ax='y')
quad((DX-.6,y1+.6,0),(DX+.6,y1+.6,0),(DX+.6,y1+.6,2.2),(DX-.6,y1+.6,2.2),'plaster',(.4,.33,.26)); box((DX,y1-.03,2.08),(1.3,.14,.17),'beam',rot=True); [box((DX+s*.58,y1-.03,1.0),(.14,.13,2.05),'beam') for s in(-1,1)]
# one window with a board across it: the sun comes through anyway
wx=1.75; quad((wx-.42,y1-.02,1.2),(wx+.42,y1-.02,1.2),(wx+.42,y1-.02,2.05),(wx-.42,y1-.02,2.05),'glow',(1.35,1.12,.80)); [box((wx+s*.47,y1-.04,1.62),(.10,.10,1.0),'beam') for s in(-1,1)]; [box((wx,y1-.04,z),(1.04,.12,.09),'beam',rot=True) for z in(1.15,2.10)]; beam((wx-.5,y1-.10,1.42),(wx+.5,y1-.10,1.72),.035,.15,mat='plank',tint=(.7,.56,.44)); beam((wx,y1-.05,1.2),(wx,y1-.05,2.05),.03)
# the key, as long as a forearm, on two pegs over a strip of red cloth
KX=.05; quad((KX-.24,y1-.02,1.05),(KX+.24,y1-.02,1.05),(KX+.24,y1-.02,2.15),(KX-.24,y1-.02,2.15),'cloth',(.42,.10,.12)); [quad((KX-.24,y1-.026,z),(KX+.24,y1-.026,z),(KX+.24,y1-.026,z+.05),(KX-.24,y1-.026,z+.05),'brass') for z in(1.10,2.05)]; beam((KX-.32,y1-.05,2.17),(KX+.32,y1-.05,2.17),.035)
[pipe([(KX+s*.09,y1-.02,1.88),(KX+s*.09,y1-.13,1.90)],.014,'iron') for s in(-1,1)]
with dyn('key',(KX,y1-.09,1.6)):
    pipe([(KX+cos(a)*.115,y1-.09,1.80+sin(a)*.115) for a in np.linspace(0,2*pi,17)],.022,'brass',7,(1.9,1.65,1.1)); beam((KX,y1-.09,1.70),(KX,y1-.09,1.20),.045,.045,mat='brass',tint=(1.9,1.65,1.1)); [box((KX+.075,y1-.09,z),(.13,.035,h),'brass',(1.9,1.65,1.1)) for z,h in((1.24,.07),(1.36,.05))]; lathe([(.04,0),(.055,.03),(.04,.06)],'brass',(KX,y1-.09,1.64),8,(1.9,1.65,1.1)); [beam((KX+a,y1-.09,1.90),(KX+b,y1-.09,1.97),.03,.025,mat='brass',tint=(1.9,1.65,1.1)) for a,b in((-.06,-.09),(0,0),(.06,.09))]
# --- hearth in the east corner: a clay beehive with embers
hx,hy=x1-.62,.95; lathe([(.66,0),(.66,.30),(.60,.34)],'stone',(hx,hy,0),14,(1.1,.86,.66),smooth=False); solid(1.3,1.3,hx,hy)
lathe([(.60,.34),(.58,.75),(.44,1.10),(.22,1.32),(.17,1.6),(.17,H)],'plaster',(hx,hy,0),16,(.96,.72,.54),ph=pi*1.28,arc=2*pi*.80); lathe([(.50,.36),(.0,.37)],'iron',(hx,hy,0),14,(.2,.14,.12)); lathe([(.46,.37),(.44,.75),(.2,1.05),(0,1.1)],'iron',(hx,hy,0),12,(.10,.07,.06))
for i in range(5): a=i*1.3; beam((hx-.2*cos(a),hy-.2*sin(a),.41),(hx+.2*cos(a),hy+.2*sin(a),.47),.07,mat='bark',tint=(.35,.25,.2))
for i in range(6): a=i*2.1; lathe([(.07,0),(.05,.10),(0,.26+.05*(i%3))],'flame',(hx+.13*cos(a)-.10,hy+.13*sin(a)-.10,.42),6,(2.0,1.05,.35))
lathe([(.13,0),(.17,.08),(.15,.2),(.10,.24),(.12,.27),(0,.27)],'copper',(hx-.62,hy-.62,0),10); lathe([(.28,0),(.30,.05),(.0,.05)],'stone',(hx-.62,hy-.62,-.01),10)
# --- the elder's chair, a small round table with tea
with at(2.05,-.75,0,-52):
    [beam((a*.24,b*.22,0),(a*.22,b*.20,.95 if b>0 else .42),.055) for a in(-1,1) for b in(-1,1)]; box((0,0,.44),(.56,.52,.06),'plank',(.9,.72,.56),rot=True); [box((0,.215,z),(.46,.035,.10),'plank',(.9,.72,.56),rot=True) for z in(.62,.80,.95)]; box((0,0,.50),(.46,.42,.07),'cloth',(.86,.40,.30)); solid(.62,.58)
with at(.65,-.55):
    lathe([(0,.40),(.46,.40),(.47,.43),(.46,.46),(0,.465)],'plank',n=16,tint=(1.0,.78,.6),smooth=False); [beam((cos(a)*.34,sin(a)*.34,0),(cos(a)*.24,sin(a)*.24,.41),.05) for a in(.5,2.6,4.7)]; post(.50)
    lathe([(.06,0),(.12,.05),(.12,.11),(.05,.17),(.03,.19),(0,.20)],'copper',(-.12,.08,.465),12); pipe([(-.01,.08,.53),(.07,.08,.58),(.10,.08,.64)],.014,'copper',6); [lathe([(.028,0),(.045,.05),(.040,.05),(.022,.01)],'plaster',(x,y,.465),9,(.5,.8,1.0)) for x,y in((.18,-.10),(.02,-.24),(.22,.16))]
# --- bed on the west side with a striped blanket, a chest at its foot
with at(x0+.62,-.55):
    box((0,0,.20),(1.05,2.0,.40),'plaster',(.9,.70,.52)); box((0,0,.45),(1.0,1.94,.12),'cloth',(1.0,.92,.74)); box((0,-.28,.53),(1.03,1.36,.07),'stripe',(.95,.62,.46)); blob((0,.72,.57),(.34,.20,.10),'cloth',2,.05,(1.1,1.0,.84)); solid(1.1,2.05)
with at(x0+.55,-2.05): box((0,0,.22),(.9,.5,.42),'plank',(.78,.56,.42)); box((0,0,.46),(.94,.54,.09),'plank',(.9,.66,.5),rot=True); [box((s*.3,-.26,.24),(.06,.03,.44),'iron') for s in(-1,1)]; solid(.95,.55)
# --- shelves with jars, herbs drying on a line, rugs, and things that were meant to be fixed
with at(-3.0+.02,y1-.16):
    for z in(1.05,1.45): box((0,0,z),(1.0,.26,.045),'plank',(.92,.70,.54),rot=True)
    for z in(1.075,1.475): [lathe([(.05*s,0),(.075*s,.05*s),(.07*s,.14*s),(.04*s,.18*s),(.05*s,.20*s),(0,.20*s)],m,(x,0,z),9,t) for x,s,m,t in((-.38,1.,'plaster',(1.,.56,.38)),(-.17,1.25,'plaster',(.46,.72,.86)),(.06,.9,'copper',(1,1,1)),(.25,1.2,'plaster',(1.1,.86,.5)),(.42,.8,'plaster',(.7,.42,.34)))]
pipe([(.8,y1-.35,2.42),(1.8,y1-.42,2.34),(2.9,y1-.35,2.42)],.010,'hay',4)
for i in range(7): x=.95+.29*i; beam((x,y1-.39,2.38),(x+.01,y1-.39,2.24),.016,mat='hay'); blob((x,y1-.39,2.12),(.065,.06,.14),'leaf' if i%2 else 'hay',1,.25,(.9,1.0,.6) if i%2 else (1.1,.9,.6))
def rug(x,y,w,h,r,c): 
    with at(x,y,.006,r): quad((-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0),'stripe',c); [beam((s*w/2,-h/2+h*(k+.5)/12,.004),(s*(w/2+.09),-h/2+h*(k+.5)/12,.004),.012,mat='hay') for s in(-1,1) for k in range(12)]
rug(.75,-.75,2.9,1.9,-4,(1.05,.46,.36)); rug(-1.9,1.55,1.1,1.5,90,(.52,.74,.90))
cartwheel((x1-.10,-1.75,.52),ax='x'); pot(x1-.45,-2.25,0,1.0,False,(.92,.60,.42)); pot(-1.0,y1-.35,0,1.15,False,(.80,.50,.36)); pot(-.62,y1-.28,0,.7,False,(.52,.70,.80)); sack(x1-.5,2.25,0,.7); crate(x0+.4,2.0,0,.5,12)
beam((2.72,y1-.12,0),(2.62,y1-.04,1.35),.035,mat='bark',tint=(1.2,1.0,.8))
[lathe([(.05,0),(.06,.012),(.022,.02),(.02,.10),(0,.10)],'plaster',(x,y,z),7,(1.2,1.1,.9)) or lathe([(.006,0),(.016,.025),(0,.065)],'flame',(x,y,z+.115),5,(2,1.2,.45)) for x,y,z in((.42,-.40,.465),(-2.60,y1-.12,1.075))]
bx=lambda X,Y:(X<x0+.1)|(X>x1-.1)|(Y>y1-.02)|(Y<y0+.15)
finish('hut',dict(sky=(.70,.66,.74),sky_k=.34,exp=3.0,vk=1.5,block=bx,area=[dict(p=(wx,y1-.22,1.75),d=(-.25,-1,-.75),size=(.8,.8),k=95,c=(1,.84,.58)),dict(p=(0,-5.2,4.8),d=(0,1,-.72),size=(6,3),k=150,c=(1,.86,.70))],
  point=[dict(p=(hx-.55,hy-.50,.62),k=70,c=(1,.46,.17),r=.22),dict(p=(.42,-.40,.75),k=7,c=(1,.70,.36)),dict(p=(-2.60,y1-.25,1.4),k=7,c=(1,.70,.36))]),ext=(-3.9,-2.9,3.9,2.9),cell=.1,samples=160,size=1280,floor=lambda X,Y:0*X)
