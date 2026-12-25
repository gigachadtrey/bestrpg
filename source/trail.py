"""The road up the mountain: a packed path between snow banks and cliffs, two clearings where the wolves wait, a drop with a view on the west side, and the old shrine at the top."""
from worldkit import *
EXT=(-36,-66,36,120); px=lambda y:8.5*np.sin((np.asarray(y,float))*.062)*ss(0,14,np.asarray(y,float))-3.6*np.sin((np.asarray(y,float)+4)*.105)*ss(-4,-12,np.asarray(y,float))
white=lambda X,Y:ss(-25,-9,np.asarray(Y,float)+16*(fbm(X,Y,.12)-.5)+7*(fbm(np.asarray(X,float)+9,Y,.5)-.5))      # 0 = green foothill, 1 = snow; the snow starts in patches
BASE=lambda y:np.interp(y,[-66,-50,-42,-26,-12,2,16,30,46,61,80,89,106,120],[-7.6,-7.2,-6.6,-3.4,-.8,.2,2.8,2.8,8.7,8.7,15.4,16.4,16.4,17.2]); SPOT=[(23,4.6),(54,5.4),(98,9.5)]
wd=lambda y:2.7+sum(r*np.exp(-((np.asarray(y,float)-c)/(r*1.05))**4) for c,r in SPOT)
lev=lambda X,Y:np.maximum.reduce([ss(r+2.4,r+1.0,np.hypot(X-px(c),(Y-c)*1.15)) for c,r in SPOT])      # clearings are level: the battles are fought there
drop=lambda X,Y:ss(60,66,Y)*ss(86,79,Y)*(X<px(Y))          # where the west bank falls away
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); d=np.abs(X-px(Y)); w=wd(Y); n=fbm(X,Y,.10); m=fbm(X+30,Y,.27); up=ss(w+.4,w+7.5,d)*(5.5+7*n)+ss(w+7,w+22,d)*7*(.4+n)+(m-.5)*1.5*ss(w,w+3,d); dn=-ss(w-.2,w+4.5,d)*13-(m-.5)*2; k=drop(X,Y); end=ss(107,117,Y)*10; ent=ss(-46,-56,Y)*3*ss(2,5,d); up=up*(.45+.55*ss(-34,-6,Y))
    return BASE(Y)+up*(1-k)+dn*k*ss(w-.2,w+1,d)+(m-.5)*.30*ss(1.0,2.5,d)*(1-lev(X,Y))+end*(.5+n)+ent
def road(X,Y):
    d=np.abs(X-px(Y)); n=fbm(X,Y,1.1)-.5; m=fbm(X,Y,.35)-.5; q=(d+n*1.0)/(1.55+.30*(wd(Y)-2.7)); path=ss(1.15,.55,q)*(.62+.9*m)*ss(100,92,Y); e=.4; gx,gy=(H(X+e,Y)-H(X-e,Y))/(2*e),(H(X,Y+e)-H(X,Y-e))/(2*e); st=np.hypot(gx,gy); return np.clip(path,0,1)*.9,ss(.85,1.35,st+n*.5)*(.35+.65*white(X,Y)),1-white(X,Y)
F0=lambda x,y:float(H(x,y))
# gate at the foot, with a warning board
with at(float(px(1)),1,F0(px(1),1)):
    for s in(-1,1): box((s*2.4,0,1.7),(.30,.30,3.4),'beam'); box((s*2.4,0,.25),(.8,.8,.7),'stone')
    beam((-3.0,0,3.3),(3.0,0,3.3),.28,.30); beam((-2.6,0,2.9),(2.6,0,2.9),.16,.18); [lathe([(.05,0),(.10,.06),(.13,.38),(.03,.46)],'glow',(s*1.5,0,2.35),6,(1.1,.86,.5)) for s in(-1,1)]; quad((-3.2,-.55,3.45),(3.2,-.55,3.45),(3.2,0,3.95),(-3.2,0,3.95),'snow'); quad((3.2,.55,3.45),(-3.2,.55,3.45),(-3.2,0,3.95),(3.2,0,3.95),'snow'); [post(.45,s*2.4,0) for s in(-1,1)]
with at(3.2,4.4,F0(3.2,4.4),-16): box((0,0,.7),(.11,.11,1.5),'beam'); box((0,-.08,1.28),(1.05,.07,.66),'plank'); quad((-.28,-.125,1.0),(.28,-.125,1.0),(.28,-.125,1.56),(-.28,-.125,1.56),None,art='mount'); post(.3)
for y in(-30,-12,12,38,48,70,84):      # way lanterns
    s=1 if y in(-12,12,48,70,84) else -1; x=float(px(y))+s*(float(wd(y))-.35)
    with at(x,y,F0(x,y),0): box((0,0,.62),(.42,.42,1.3),'stone'); box((0,0,1.33),(.60,.60,.14),'stone',(.9,.9,.95)); lathe([(.13,0),(.17,.10),(.15,.34),(.05,.42)],'glow',(0,0,1.40),6,(1.1,.86,.5)); lathe([(.34,0),(.08,.24),(0,.26)],'snow' if y>-20 else 'stone',(0,0,1.80),8); post(.34)
ys=np.arange(61,86,2.4)        # rope rail along the drop
pts=[(float(px(y))-float(wd(y))+.15,float(y)) for y in ys]
for x,y in pts: box((x,y,F0(x,y)+.5),(.11,.11,1.15),'beam'); post(.22,x,y)
for z in(.95,.6): pipe([q for (a,b),(c,d) in zip(pts,pts[1:]) for q in((a,b,F0(a,b)+z),((a+c)/2,(b+d)/2,(F0(a,b)+F0(c,d))/2+z-.10))]+[(*pts[-1],F0(*pts[-1])+z)],.022,'hay',4)
# broken supply cart at the first clearing
with at(float(px(23))-4.4,24.6,F0(px(23)-4.4,24.6)+.0,35):
    cart(True); R.random(22); solid(2.5,1.7)
crate(float(px(23))-2.7,26.4,F0(px(23)-2.7,26.4),.6); sack(float(px(23))-3.3,22.9,F0(px(23)-3.3,22.9))
# the shrine: a stone fork over a cracked dais, ringed by standing stones
sx,sy=float(px(98)),101.5; sz=F0(sx,98)
with at(sx,sy,sz):
    lathe([(4.1,-.6),(4.1,.16),(3.7,.18)],'stone',n=14,smooth=False,tint=(.9,.92,1)); lathe([(3.7,.18),(3.4,.38),(0,.38)],'stone',n=14,smooth=False,tint=(.95,.96,1.04))
    box((0,.9,.75),(2.6,1.3,.9),'stone',(.86,.88,.96)); box((0,.9,1.27),(2.9,1.6,.2),'stone',(.95,.95,1.02))
    for s in(-1,1): box((s*.70,.9,1.70),(1.40,.72,.68),'stone',(.88,.9,.98)); beam((s*1.0,.9,1.8),(s*1.1,.9,6.2 if s<0 else 4.7),.50,.55,'stone',(.88,.9,.98)); 
    box((-1.1,.9,6.3),(.62,.7,.24),'stone'); lathe([(0,0),(.26,.4),(.20,.9),(0,1.5)],'glow',(0,.9,2.5),6,(.45,1.35,1.3),smooth=False); beam((2.6,-1.0,.55),(3.6,.3,.75),.48,.5,'stone',(.88,.9,.98)); post(1.7,0,.9); quad((-1.5,-.15,1.38),(1.5,-.15,1.38),(1.5,1.7,1.38),(-1.5,1.7,1.38),'snow')
    for k in range(9):
        a=pi*.02+k*pi*.96/8; r=7.0
        with at(r*cos(a),r*sin(a)*.95,F0(sx+r*cos(a),sy+r*sin(a)*.95)-sz-.2,np.degrees(a)+R.uniform(-10,10)): h=R.uniform(1.7,3.1); beam((0,0,0),(R.uniform(-.2,.2),R.uniform(-.2,.2),h),.62,.95,'stone',(.80,.83,.92)); box((0,0,h+.02),(.7,1.0,.10),'snow'); post(.65)
# trees and rocks
pl=[]
for _ in range(20000):
    x,y=R.uniform(-35,35),R.uniform(-62,118); d=abs(x-float(px(y)))-float(wd(y)); k=float(drop(x,y))
    if d<1.0 or k>.1 and d<16 or R.random()>.85-.55*ss(3,14,d) or any((x-a)**2+(y-b)**2<(1.75+.05*d)**2 for a,b in pl) or hypot(x-sx,y-sy)<9: continue
    pl.append((x,y))
    if len(pl)>310: break
for x,y in pl:
    near=abs(x-float(px(y)))-float(wd(y))<5; k=float(white(x,y))
    if k<.45 and (y<-20 or R.random()<.5): tree(x,y,F0(x,y),R.uniform(.95,1.4),not near,(R.uniform(.72,1.0),R.uniform(.86,1.05),R.uniform(.7,.95))); continue
    pine(x,y,F0(x,y)-.15,R.uniform(.80,1.38),near)
for y in np.arange(-46,114,2.1):
    for s in(-1,1):
        if R.random()<.62:
            x=float(px(y))+s*(float(wd(y))+R.uniform(.1,1.3)); k=float(drop(x-.5,y))
            if k<.2 and not(abs(y-1)<2) and hypot(x-sx,y-sy)>5: rock(x,y,F0(x,y)-.12,R.uniform(.35,1.05),'rock',float(white(x,y))>.5)
# grass along the lower road, thinning out where the snow begins
for _ in range(2600):
    y=R.uniform(-48,-6); x=float(px(y))+R.choice([-1,1])*(1.5+abs(R.normal(0,5)))
    if abs(x)<34 and float(white(x,y))<R.uniform(.1,.6): tuft(x,y,F0(x,y),R.uniform(.2,.44))
terrain(EXT,1.0,H)
def far():
    na,nr=176,34; A=np.linspace(-pi,pi,na+1); Q=np.linspace(0,1,nr+1); rr=58+(Q**1.25)*330; A_,R_=np.meshgrid(A,rr); X,Y=R_*np.sin(A_),52+R_*np.cos(A_)
    bmp=lambda cx,cy,sx,sy,h:h*np.exp(-np.abs((X-cx)/sx)**1.6-np.abs((Y-cy)/sy)**1.6); rid=lambda s,o:1-np.abs(2*fbm(X+o,Y-o,s)-1)*1.7; west=ss(-.2,-.75,np.sin(A_)); back=ss(-.3,-.8,np.cos(A_)); low=np.maximum(west,back)
    pk=np.maximum.reduce([bmp(20,235,90,80,150),bmp(-90,260,60,66,92),bmp(130,190,66,80,105),bmp(175,80,70,80,78),bmp(-190,170,60,70,74),bmp(100,-60,60,60,30)]); r1,r2,r3=rid(.013,40),rid(.031,90),rid(.075,13)
    Z=(14+10*fbm(X,Y,.03)+12*ss(60,120,R_))*(1-low)+low*(-26+16*fbm(X,Y,.02)+34*ss(170,330,R_)*fbm(X+40,Y,.012))+pk*(.50+.34*r1+.20*r2+.09*r3)+3*r3*(1-low); Z[:,-1]=Z[:,0]; P=np.stack([X,Y,Z],-1)
    W=np.concatenate([P[:,-2:-1],P,P[:,1:2]],1); N=np.cross(np.gradient(P,axis=0),np.gradient(W,axis=1)[:,1:-1]); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9; N*=np.sign(N[...,2:3]+1e-9); s_=nz(V(*SUN)); n=fbm(X,Y,.05)
    snow=ss(-2,14,Z+16*(n-.5))*ss(.40,.58,N[...,2]+.10*(r3-.5)); rock=V(.36,.35,.44)*(.80+.45*r3[...,None]); g_=V(.20,.34,.22)*(.7+.8*n[...,None]); gr=ss(20,0,Z); al=rock*(1-gr[...,None])+g_*gr[...,None]; al=al*(1-snow[...,None])+V(.90,.92,1.04)*snow[...,None]
    dist=np.hypot(X,Y-52); hz_=np.clip((dist-40)/520+.45*ss(30,-20,Z),0,.72)[...,None]; li=np.clip(N@s_,0,1)
    for j in range(nr):
        for i in range(na):
            q=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]; p=[P[a] for a in q]; fn=np.cross(p[1]-p[0],p[3]-p[0]); up=fn[2]>0; fn=nz(fn)*(1 if up else -1); lf=max(0,float(fn@s_)); c=[al[a]*(V(.46,.50,.78)*.72+(.35*li[a]+.65*lf)*V(1.20,.84,.66)*1.0)*(1-hz_[a])+V(.72,.72,.86)*hz_[a] for a in q]
            face(p if up else p[::-1],[(0,0)]*4,'far',[tuple(a) for a in(c if up else c[::-1])],None,True)
SUN=(-.80,-.34,.42); far()
finish('trail',dict(sun=SUN,sun_k=4.0,sun_c=(1,.78,.60),soft=1.6,sky=(.52,.60,1.0),sky_k=.85,exp=2.3,vk=1.7,block=lambda X,Y:(np.abs(X-px(Y))>wd(Y)+.35)|(Y>99.5)|(Y<-42.5),extra=dict(trees=TREES_,mask=mask(EXT,1400,road),ext=[EXT[0],-EXT[3],EXT[2],-EXT[1]],spots=[[float(px(c)),round(F0(px(c),c),2),-c] for c,r in SPOT],path=[[round(float(px(y)),2),-float(y)] for y in range(-44,104,4)])),ext=(-24,-48,24,112),cell=.25,samples=26,ground=(800,1950),floor=H)
