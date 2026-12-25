"""Where desert fights take place: a flat of rippled sand between dunes, some bones and cacti."""
from worldkit import *
EXT=(-40,-40,40,40)
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); r=np.hypot(X*.80,Y); n=fbm(X,Y,.05); return ss(7.5,24,r)*(1.2+4.0*n+2.0*np.sin(X*.16+Y*.10+5*n))+(fbm(X,Y,.35)-.5)*.10+.028*np.sin((X*.5+Y*1.7)*1.5+4*n)*ss(3,7,r)
F0=lambda x,y:float(H(x,y)); terrain(EXT,1.0,H); 
def ground(X,Y): n=fbm(X,Y,.6)-.5; m=fbm(X,Y,.12); return ss(.56,.70,m+n*.12)*.45,0*n,0*n
def cactus(x,y,s):
    z=F0(x,y); g=tv((.52,.98,.46),.1); lathe([(.22*s,-.2),(.27*s,.6*s),(.26*s,1.9*s),(.17*s,2.4*s),(0,2.55*s)],'pine',(x,y,z),9,g)
    for q,h in((1,.9),(-1,1.3)): pipe([(x,y,z+h*s),(x+q*.56*s,y,z+(h+.04)*s),(x+q*.64*s,y,z+(h+.30)*s),(x+q*.64*s,y,z+(h+1.0)*s)],[.14*s,.15*s,.15*s,.09*s],'pine',7,g)
for x,y,s in((-7.6,6.4,1.25),(-11,-7.6,1.4),(5.2,9.4,1.1),(12,4.6,1.3),(-15,2.5,1.5),(9,-10,1.2),(-3,14,1.3),(-20,10,1.5),(17,-4,1.4)): cactus(x,y,s)
# ribs of something very large, half under the sand
for i in range(6):
    x=-13.2+i*1.15; y=8.6-.12*i; k=1-.10*abs(i-2)
    for s in(-1,1): pipe([(x,y+s*.95*k,F0(x,y)-.3),(x+.05,y+s*1.10*k,F0(x,y)+.8*k),(x+.12,y+s*.80*k,F0(x,y)+1.6*k),(x+.2,y+s*.18,F0(x,y)+2.0*k)],[.13*k,.12*k,.09*k,.03],'plaster',6,(1.3,1.24,1.08))
for _ in range(60): x,y=R.uniform(-28,28),R.uniform(-28,28); np.hypot(x,y)>7.4 and rock(x,y,F0(x,y)-.08,R.uniform(.12,.75),'rock',False)
for _ in range(160): x,y=R.uniform(-22,22),R.uniform(-22,22); np.hypot(x,y)>5.6 and tuft(x,y,F0(x,y),R.uniform(.18,.42),(1.35,1.02,.55))
exec(open(os.path.dirname(os.path.abspath(__file__))+'/oasis.py').read().split('def far():')[1].join(['def far():','']).split('SUN=')[0].replace('49+','37+').replace('ss(40,90,R_)','ss(30,80,R_)'))
SUN=(-.46,-.58,.66); far()
finish('dunes',dict(sun=SUN,sun_k=4.6,sun_c=(1,.92,.74),soft=1.4,sky=(.52,.66,1.0),sky_k=.80,exp=2.5,vk=1.6,block=lambda X,Y:np.hypot(X*.8,Y)>9,extra=dict(mask=mask(EXT,512,ground),ext=[EXT[0],-EXT[3],EXT[2],-EXT[1]])),ext=(-12,-10,12,10),cell=.25,samples=40,ground=(1000,1000),floor=H)
