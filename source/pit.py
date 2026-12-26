"""The antlion's pit, seen from the inside: a steep funnel of loose sand in the desert. The fight stands on its slope."""
from worldkit import *
EXT=(-40,-40,40,40)
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); r=np.hypot(X*.80,Y); n=fbm(X,Y,.05); return ss(16,34,r)*(1.2+4.0*n+2.0*np.sin(X*.16+Y*.10+5*n))+(fbm(X,Y,.35)-.5)*.10+.028*np.sin((X*.5+Y*1.7)*1.5+4*n)*ss(3,7,r)
CX,DEEP,RIM=-9.,8.6,17.                       # the middle of the funnel, how deep, how wide
FLAT=H
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); r=np.hypot(X-CX,Y); a=np.arctan2(Y,X-CX); k=np.clip(1-r/RIM,0,1); return FLAT(X,Y)*ss(RIM*.6,RIM*1.12,r)-DEEP*np.clip(k*1.10-.02,0,1)**.92+.55*np.exp(-((r-RIM-.45)/1.1)**2)*(.75+.35*np.sin(a*3+1))+.035*np.sin(r*5.2+2.4*np.sin(a*4)+a)*ss(1.2,3,r)*ss(RIM*1.2,RIM*.86,r)
F0=lambda x,y:float(H(x,y))
def rings():
    # the funnel gets its own fine mesh; the wide ground keeps clear of it
    n,na=78,150; rr=np.r_[0,np.linspace(.25,RIM+2.7,n)]; P=[[(CX+r*cos(2*pi*j/na),r*sin(2*pi*j/na)) for j in range(na+1)] for r in rr]
    for i in range(len(rr)-1):
        for j in range(na):
            q=[P[i][j],P[i+1][j],P[i+1][j+1],P[i][j+1]]; v=[(x,y,F0(x,y)+.03*(1-ss(RIM+1.1,RIM+2.7,np.hypot(x-CX,y)))) for x,y in q]; uv=[(x*.5,y*.5) for x,y in q]
            if i==0: v,uv=v[:3],uv[:3]
            face(v,uv,'ground',smooth=True)
terrain(EXT,1.0,lambda X,Y:H(X,Y)-1.6*ss(RIM+1.9,RIM+.3,np.hypot(np.asarray(X,float)-CX,Y))); rings()

def ground(X,Y): n=fbm(X,Y,.6)-.5; m=fbm(X,Y,.12); return ss(.56,.70,m+n*.12)*.45,0*n,0*n
def cactus(x,y,s):
    z=F0(x,y); g=tv((.52,.98,.46),.1); lathe([(.22*s,-.2),(.27*s,.6*s),(.26*s,1.9*s),(.17*s,2.4*s),(0,2.55*s)],'pine',(x,y,z),9,g)
    for q,h in((1,.9),(-1,1.3)): pipe([(x,y,z+h*s),(x+q*.56*s,y,z+(h+.04)*s),(x+q*.64*s,y,z+(h+.30)*s),(x+q*.64*s,y,z+(h+1.0)*s)],[.14*s,.15*s,.15*s,.09*s],'pine',7,g)
for x,y,s in((9.6,8.4,1.25),(8.2,-13.6,1.4),(4.2,16.6,1.1),(14.5,3.6,1.3),(17,-9,1.5),(12.2,-6.2,1.2),(-3,21.5,1.3),(-1,-21,1.5),(19,9,1.4),(12.6,13.6,1.35),(-20,20,1.4),(-24,-17,1.4)): cactus(x,y,s)
# ribs of something very large, half under the sand
for i in range(6):
    x=11.0+i*1.15; y=-3.4-.12*i-6; k=1-.10*abs(i-2)
    for s in(-1,1): pipe([(x,y+s*.95*k,F0(x,y)-.3),(x+.05,y+s*1.10*k,F0(x,y)+.8*k),(x+.12,y+s*.80*k,F0(x,y)+1.6*k),(x+.2,y+s*.18,F0(x,y)+2.0*k)],[.13*k,.12*k,.09*k,.03],'plaster',6,(1.3,1.24,1.08))
for _ in range(60): x,y=R.uniform(-28,28),R.uniform(-28,28); np.hypot(x-CX,y)>RIM+2.4 and rock(x,y,F0(x,y)-.08,R.uniform(.12,.75),'rock',False)
for _ in range(160): x,y=R.uniform(-22,22),R.uniform(-22,22); np.hypot(x-CX,y)>RIM+2.0 and tuft(x,y,F0(x,y),R.uniform(.18,.42),(1.35,1.02,.55))
exec(open(os.path.dirname(os.path.abspath(__file__))+'/oasis.py').read().split('def far():')[1].join(['def far():','']).split('SUN=')[0].replace('49+','37+').replace('ss(40,90,R_)','ss(30,80,R_)'))
SUN=(-.46,-.58,.66); far()
# what earlier guests left behind
for x,y,r in((-1.0,3.6,.12),(.4,-6.4,.14),(-4.4,5.9,.13),(-12.0,7.4,.14),(3.4,2.6,.12),(-14,-5,.13)): blob((x,y,F0(x,y)+r*.6),(r,r*1.25,r*.9),'plaster',2,.06,(1.3,1.24,1.08))
for x,y,a in((-3.4,6.6,.5),(1.9,4.9,2.2),(-.2,-7.2,1.2),(3.2,-3.2,2.8),(-13,8,.9),(-15,-6.5,2.0)): pipe([(x-.3*cos(a),y-.3*sin(a),F0(x-.3*cos(a),y-.3*sin(a))+.03),(x+.3*cos(a),y+.3*sin(a),F0(x+.3*cos(a),y+.3*sin(a))+.10)],[.045,.035],'plaster',6,(1.3,1.24,1.08))
finish('pit',dict(sun=SUN,sun_k=4.6,sun_c=(1,.92,.74),soft=1.4,sky=(.52,.66,1.0),sky_k=.80,exp=2.5,vk=1.6,block=lambda X,Y:np.hypot(X-CX,Y)>RIM+3,extra=dict(mask=mask(EXT,512,ground),ext=[EXT[0],-EXT[3],EXT[2],-EXT[1]])),ext=(-30,-21,16,21),cell=.3,samples=40,ground=(1000,1000),floor=H)
