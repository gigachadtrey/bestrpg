"""In front of the ruined castle: a broken causeway up to the gatehouse. One leaf of the gate lies on the ground, the other hangs half open. Player comes from the south."""
from worldkit import *
EXT=(-70,-108,70,46); C=(.80,.83,.95); DK=(.52,.54,.64); CR=(.42,.48,.66)
rx=lambda Y:8*ss(-30,-58,np.asarray(Y,float))-30*ss(-84,-114,np.asarray(Y,float))      # where the road runs, south of the castle
RIV=lambda X:-76+5*np.sin(np.asarray(X,float)*.045+.4); WET=-3.7        # the river, and how high the water stands
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); n=fbm(X,Y,.10)-.5; m=fbm(X+30,Y,.4)-.5; d=np.abs(X-rx(Y)); side=ss(3.2,9,d); up=ss(17,34,np.abs(X))*(3.4+5*n)*ss(16,-4,Y)*ss(-62,-28,Y); slope=-.072*np.clip(-26-Y,0,42)
    far=ss(100,330,np.hypot(X,Y))*(6+46*(fbm(X+20,Y,.013)-.28)); z=side*(1.5*n+.30*m)+m*.05+up+slope+far; q=np.abs(Y-RIV(X)); return z*ss(5.5,11,q)+(-3.05)*(1-ss(5.5,11,q))-2.3*ss(6.4,3.6,q)
F0=lambda x,y:float(H(x,y))
def ground(X,Y): n=fbm(X,Y,.8)-.5; k=fbm(X,Y,.25)-.5; w=np.abs(X-rx(Y)+k*2); cob=ss(-58,-38,Y+8*n); c,d,z=(ss(2.9+n*2.6,1.7+n*2.0,w)*ss(12,9,Y)*(.72+.5*n)*cob,np.maximum(ss(5.8+n*4,3.2+n*3,w)*ss(12,9,Y)*.9,ss(.60,.74,fbm(X,Y,.18)))*.9,0*X); q=np.abs(Y-RIV(X)); return c,np.maximum(d,ss(8.6+n*3,6.4+n*2,q)),z
terrain((-46,-34,46,46),1.0,H); terrain((-70,-108,70,-34),2.0,H); terrain((-70,-34,-46,46),2.0,H); terrain((46,-34,70,46),2.0,H)
def tower(x,y,r,h,z=None,roof=False,broken=0,n=16):
    z=F0(x,y) if z is None else z
    with at(x,y,z):
        lathe([(r*1.22,-1),(r*1.12,.8),(r,1.2),(r*.95,h)],'stone',n=n,tint=C,smooth=False)
        if broken:
            for i in range(n): a=2*pi*(i+.5)/n; k=max(.15,broken*(.5+.5*sin(a*1.0+x))+R.uniform(-.3,.3)); box((cos(a)*r*.86,sin(a)*r*.86,h+k/2-.1),(.45,2*pi*r/n*.96,k+.2),'stone',tv(C,.06),rz=float(np.degrees(a)))
            lathe([(r*.8,h),(0,h-.02)],'iron',n=n,tint=(.12,.12,.16)); 
        else:
            lathe([(r*.95,h),(r*1.18,h+.35),(r*1.18,h+1.0),(r*1.02,h+1.0),(r*1.0,h+.2),(0,h+.2)],'stone',n=n,tint=C,smooth=False); [box((cos(a)*r*1.10,sin(a)*r*1.10,h+1.3),(.34,.62*r/1.6,.62),'stone',C,rz=float(np.degrees(a))) for a in 2*pi*np.arange(int(5*r**.5+3))/int(5*r**.5+3) if R.random()<.8]
        if roof: lathe([(r*1.25,0),(r*.72,1.15*r),(.04,2.9*r)],'roof',(0,0,h+1.0),n,CR)
        for a,q in((-pi/2,.45),(-pi/2+.7,.72),(-pi/2-.6,.62),(-pi/2+.2,.86)):
            if h>5:
                rr=(r+(r*.95-r)*q)*cos(pi/n)+.02
                with at(cos(a)*rr,sin(a)*rr,h*q-.75,float(np.degrees(a))+90): gwin(.50,1.5,int((a*7.3+q*13.1+x)%1<.24))
        post(r*1.2)
def curtain(p,q,h,gap=()):
    p,q=V(*p),V(*q); L=np.hypot(*(q-p)); n=int(round(L/2.0)); r=float(np.degrees(np.arctan2(*(q-p)[::-1])))
    for i in range(n):
        c=p+(q-p)*(i+.5)/n; k=h if i not in gap else R.uniform(1.0,h*.55)
        with at(c[0],c[1],F0(*c),r):
            box((0,0,k/2-.5),(L/n+.01,1.2,k+1),'stone',C); solid(L/n,1.3); box((0,-.62,.35),(L/n+.01,.22,.9),'stone',DK)
            if i in gap: [box((R.uniform(-.7,.7),0,k+.18),(R.uniform(.5,.9),1.0,R.uniform(.3,.7)),'stone',tv(C),rz=R.uniform(-9,9)) for _ in range(2)]; [rock(R.uniform(-1,1),R.uniform(-3.2,-1),0,R.uniform(.25,.7),'stone') for _ in range(5)]
            else: [box((a*.5*L/n,-.38,k+.38),(.62,.36,.8),'stone',C) for a in(-.5,.5) if R.random()<.8]; box((0,-.66,k-.12),(L/n+.01,.16,.24),'stone',DK)
# gatehouse
G=10.
# the end of the wall walk, right beside the gate: high, wide enough for somebody very big, and with a gap in the teeth where they jump down into the hay
BX,BW,BT=10.4,6.6,9.0
def bastion():
    y0,y1=G-.3,G+4.1; z=min(F0(BX-3,y0),F0(BX+3,y0))-.4
    box((BX,(y0+y1)/2,(BT+z)/2),(BW,y1-y0,BT-z),'stone',C); box((BX,y0-.06,z+.75),(BW+.12,.22,1.5),'stone',DK); box((BX,y0-.07,BT-.45),(BW+.10,.20,.26),'stone',DK)
    for s in(-1,1): box((BX+s*(BW/2+.05),(y0+y1)/2,BT-.45),(.16,y1-y0+.1,.26),'stone',DK)
    for x in(-2.95,-2.05,2.05,2.95): box((BX+x,y0+.22,BT+.42),(.62,.44,.88),'stone',C); box((BX+x,y0+.22,BT+.90),(.74,.56,.12),'stone',DK)
    for s in(-1,1): [box((BX+s*(BW/2-.22),y,BT+.42),(.44,.62,.88),'stone',C) for y in(G+.9,G+2.0,G+3.1)]
    for x in(-1.9,1.9):
        with at(BX+x,y0-.02,5.0): gwin(.50,1.5,int(x>0))
for s in(-1,1): tower(s*4.1,G,2.0,9.2,0,s>0,0 if s>0 else 1.6)
box((0,G+.5,7.0),(4.6,2.6,5.2),'stone',C); [box((x,G-.9,9.9),(.62,.40,.7),'stone',C) for x in(-1.6,-.5,1.7)]; box((0,G-.85,9.45),(4.6,.3,.25),'stone',DK)
for s in(-1,1): box((s*1.95,G+.2,1.7),(.9,2.0,5.4),'stone',(.92,.94,1.05)); solid_=None
bastion()
for i in range(7):       # arch stones
    a=pi*(i+.5)/7; box((cos(a)*1.62,G-.86,3.0+sin(a)*1.35),(.62,.26,.72),'stone',(1,1.02,1.14),rz=0)
[beam((x,G-.55,3.55),(x,G-.55,4.5),.07,mat='iron') for x in(-1.2,-.72,-.24,.24,.72,1.2)]
def leaf(w=1.5,h=3.5):
    box((w/2,0,h/2),(w,.13,h),'plank',(.66,.50,.44),skip=''); [box((w/2,-.08,q),(w+.02,.05,.16),'iron',(1.1,1,1),skip='') for q in(.5,1.75,3.0)]; [box((k,-.09,q),(.07,.06,.07),'brass') for k in(.2,.75,1.3) for q in(.5,1.75,3.0)]; lathe([(.10,-.02),(.13,0),(.10,.02)],'iron',(w-.25,-.16,1.55),9,ax='y')
with dyn('gate',(1.54,G-.42,0)):
    with at(1.54,G-.42,.04,180-38):
        with tilt(0,0): leaf()
with at(-1.0,G-4.6,.10,24):      # the fallen one, broken across
    with tilt(88): leaf()
[beam((x,G-1.7,.06),(x+.5,G-1.2,.10),.12,mat='plank') for x in(-1.2,-.8)]
with at(-.95,G-2.9,0,24): walk((-.05,-1.6,.18),(1.55,-1.6,.18),(1.55,1.8,.18),(-.05,1.8,.18))
for s,c in((-1,(.52,.12,.16)),(1,(.56,.13,.17))):
    beam((s*4.1-.7,G-2.12,7.0),(s*4.1+.7,G-2.12,7.0),.07,mat='iron'); n=6
    for i in range(n): u0,u1=s*4.1-.6+1.2*i/n,s*4.1-.6+1.2*(i+1)/n; b=[7-3.0*(1-.45*R.random()) for _ in(0,1)]; quad((u0,G-2.16,b[0]),(u1,G-2.16,b[1]),(u1,G-2.12,7),(u0,G-2.12,7),'cloth',c)
    with at(s*2.2,G-1.5,0): lathe([(.10,0),(.05,.1),(.045,1.25),(.22,1.35),(.26,1.55),(.20,1.55),(0,1.45)],'iron',n=8); lathe([(.05,0),(.17,.14),(.10,.36),(0,.62)],'flame',(0,0,1.48),6,(.70,1.3,1.6)); post(.25)
# a plain, small copy of the entrance hall, for looking in from outside
PT=[]
def hall():
    a,b=G+1.25,22.7; w=6.6; h=5.5; q=lambda *k,**o:quad(*k,**o); W2=(.62,.64,.76)
    quad((-1.55,G-.1,.05),(1.55,G-.1,.05),(1.55,a,.05),(-1.55,a,.05),'floor' if 0 else 'stone',(.62,.62,.72),div=2.4); quad((-w,a,.05),(w,a,.05),(w,b,.05),(-w,b,.05),'stone',(.62,.62,.72),div=2.4)
    quad((-w,b,.05),(w,b,.05),(w,b,h),(-w,b,h),'stone',W2,div=2.4); quad((-w,a,.05),(-w,b,.05),(-w,b,h),(-w,a,h),'stone',W2,div=2.4); quad((w,b,.05),(w,a,.05),(w,a,h),(w,b,h),'stone',W2,div=2.4); quad((-w,b,h),(w,b,h),(w,a,h),(-w,a,h),'plank',(.34,.28,.30),div=2.4)
    for s in(-1,1): quad((s*1.5+(w-1.5)*(s>0),a,.05),(s*1.5-(w-1.5)*(s<0),a,.05),(s*1.5-(w-1.5)*(s<0),a,h),(s*1.5+(w-1.5)*(s>0),a,h),'stone',W2,div=2.4)
    quad((1.5,a,4.4),(-1.5,a,4.4),(-1.5,a,h),(1.5,a,h),'stone',W2); quad((-1.5,a,4.4),(1.5,a,4.4),(1.5,G-.8,4.4),(-1.5,G-.8,4.4),'stone',DK)
    n=9; RED=(.60,.13,.18)
    for i in range(n): box((0,17.6+.45*i+(b-17.6-.45*i)/2,.05+.26*(i+.5)),(5.4,b-17.6-.45*i,.26),'stone',(.74,.76,.88)); quad((-1.0,17.58+.45*i,.05+.26*i),(1.0,17.58+.45*i,.05+.26*i),(1.0,17.58+.45*i,.07+.26*(i+1)),(-1.0,17.58+.45*i,.07+.26*(i+1)),'cloth',RED); quad((-1.0,17.58+.45*i,.07+.26*(i+1)),(1.0,17.58+.45*i,.07+.26*(i+1)),(1.0,18.05+.45*i,.07+.26*(i+1)),(-1.0,18.05+.45*i,.07+.26*(i+1)),'cloth',RED)
    quad((-1.0,G+.4,.075),(1.0,G+.4,.075),(1.0,17.6,.075),(-1.0,17.6,.075),'cloth',RED,div=2)
    for x in(-3.6,0,3.6): box((x,b-.03,4.1),(.9,.05,1.7),'glow',(.62,.80,1.10)); box((x,b-.07,4.1),(.07,.05,1.7),'iron')
    for s in(-1,1):
        for y in(13.2,16.6): lathe([(.62,.05),(.60,.35),(.42,.5),(.40,4.7),(.62,5.1),(.62,h)],'stone',(s*4.6,y,0),10,C); lathe([(.02,0),(.10,.10),(.06,.27),(0,.44)],'flame',(s*4.6-s*.62,y-.1,2.35),6,(2,1.15,.42)); PT.append(dict(p=(s*4.6-s*1.0,y-.3,2.8),k=120,c=(1,.56,.26),r=.2))
        lathe([(.36,0),(.30,.9),(.40,1.1)],'stone',(s*2.9,17.7,0),8,C); lathe([(.20,-.2),(.26,0),(.16,.2),(0,.25)],'brass',(s*2.9,17.7,1.3),8,smooth=False)
    PT.append(dict(p=(0,20.4,4.6),k=90,c=(.62,.78,1.),r=.5))
hall()
# walls, towers and the keep behind
curtain((6.0,G+.4),(20,G+1.4),5.4,(4,5)); curtain((-20,G+1.4),(-6.0,G+.4),5.4,(1,2,3)); tower(21,G+1.5,2.3,8.6,None,False,2.2); tower(-21.4,G+1.5,2.5,9.6,None,True); curtain((23,G+3),(36,G+10),4.6,(2,3)); curtain((-36,G+10),(-23.6,G+3),4.6,(3,))
box((0,30,8),(20,14,17),'stone',C); [box((x,22.95,17),(1.2,.6,1.2),'stone',C) for x in np.arange(-9,9.1,2.2) if abs(x-4)>2]; tower(-11,23.5,3.0,21,0,True); tower(11,23.5,2.8,15,0,False,3.4); tower(3.5,30,3.2,27,0,True); box((0,33,17.6),(14,8,3),'stone',C)
for x in(-6,-2,2,6):
    for z in(7.5,12.5):
        with at(x,23.0,z-1.35): gwin(1.1,2.7,2 if (x,z)==(2,12.5) else int((x,z) in((-6,7.5),(6,12.5))))
# rubble, dead trees, graves of old carts
for _ in range(46): x,y=R.uniform(-19,19),R.uniform(-22,7.5); rock(x,y,F0(x,y)-.05,R.uniform(.12,.55),'stone' if R.random()<.7 else 'rock') if abs(x)>2.9 else None
def dead(x,y,s=1.):
    z=F0(x,y)-.1; a0=R.uniform(0,6.28); t=(.80,.76,.80); L=R.uniform(-.4,.4,2); q=lambda k:V(x+L[0]*k*k*s,y+L[1]*k*k*s,z+3.6*s*k); pipe([q(k) for k in(0,.3,.6,.85,1)],[.24*s,.17*s,.13*s,.07*s,.015],'bark',7,t); post(.32*s,x,y)
    for i in range(7):
        k=.42+.08*i; a=a0+i*2.4; p=q(k); l=(1.5-.9*k)*s; d=V(cos(a),sin(a),.75); e=p+d*l; pipe([p,p+d*l*.5+V(0,0,-.10),e],[.075*s,.045*s,.01],'bark',5,t); g=nz(d+V(sin(a)*.8,-cos(a)*.8,.2)); pipe([p+d*l*.55,p+d*l*.55+g*l*.5],[.035*s,.006],'bark',4,t)
for x,y,s in((-7,-3,1.2),(8.4,-6,1.4),(-11,-12,1.5),(12.5,3,1.1),(-13,4,1.2),(7.2,-16,1.2),(-7.6,-19,1.1),(15,-14,1.4)): dead(x,y,s)
for _ in range(900):
    x,y=R.uniform(-22,22),R.uniform(-25,9); 
    if abs(x)>3.4: z=F0(x,y); h=R.uniform(.25,.55); a=R.uniform(0,3.14); c,s=cos(a)*h*.8,sin(a)*h*.8; t=tv((.86,.86,.62),.15); face([(x-c,y-s,z-.03),(x+c,y+s,z-.03),(x+c,y+s,z+h),(x-c,y-s,z+h)],[(0,1),(1,1),(1,0),(0,0)],'tuft',t)
for s in(-1,1):
    for y in(-20,-13,-6): 
        with at(s*3.3,y,F0(s*3.3,y),R.uniform(-8,8)): box((0,0,.55),(.7,.7,1.3),'stone',C); box((0,0,1.28),(.86,.86,.16),'stone',DK); post(.5); (lathe([(.24,0),(.34,.2),(.28,.5),(0,.62)],'stone',(0,0,1.36),9,C) if R.random()<.6 else rock(.7,.3,0,.3,'stone'))
with at(9.5,-1.5,F0(9.5,-1.5),200): cart(True)
for i in range(34):      # hills in the mist
    a=pi*(i/33)*1.3-.45; x,y=cos(a)*170,sin(a)*170-20; h=R.uniform(16,46); w=26; face([(x-sin(a)*w,y+cos(a)*w,-4),(x+sin(a)*w,y-cos(a)*w,-4),(x*1.02,y*1.02,h)],[(0,0)]*3,'far',(.24,.27,.36)); face([(x+sin(a)*w,y-cos(a)*w,-4),(x-sin(a)*w,y+cos(a)*w,-4),(x*1.02,y*1.02,h)],[(0,0)]*3,'far',(.24,.27,.36))
# ---- looking back: the road goes down through the woods to the river and the bridge, and the country lies behind it in the haze
HZ=V(.275,.296,.413); hz=lambda x,y:np.clip((np.hypot(np.asarray(x,float),np.asarray(y,float)+12)-28)/250,0,.80)[...,None]
def country():
    st=7.; xs=np.arange(-343,343.1,st); ys=np.arange(-430,-9,st); X,Y=np.meshgrid(xs,ys); inn=(np.abs(X)<71)&(Y>-109); edge=(np.abs(X)<63)&(Y>-101); Z=H(X,Y)-inn*1.2; e=3.; gx=(H(X+e,Y)-H(X-e,Y))/(2*e); gy=(H(X,Y+e)-H(X,Y-e))/(2*e); L=(.62+.45*np.clip((gx*.62+gy*.50+.55)/np.sqrt(1+gx*gx+gy*gy),0,1))[...,None]
    n=(fbm(X,Y,.05)-.5)[...,None]; wood=ss(.50,.60,fbm(X+70,Y,.022))[...,None]; c=V(.095,.205,.060)*(1+.6*n)*(1-wood)+V(.040,.100,.040)*wood; rd=ss(4.5,2.,np.abs(X-rx(Y)-8*np.sin((Y+108)*.03)*(Y<-108)))[...,None]*(Y<-90)[...,None]; c=(c*(1-rd)+V(.26,.17,.09)*rd)*L; h=hz(X,Y); c=c*(1-h)+HZ*h
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            q=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
            if all(edge[a] for a in q): continue
            face([(X[a],Y[a],Z[a]) for a in q],[(0,0)]*4,'far',[tuple(c[a]) for a in q],None,True)
    xs=np.arange(-343,343,7.)            # the water
    for a,b in zip(xs,xs[1:]):
        f=lambda x,o:(x,float(RIV(x))+o,WET); k=[f(a,-7.5),f(b,-7.5),f(b,7.5),f(a,7.5)]; w=[V(.17,.25,.35)*(1-float(hz(V(x),V(y))[0,0]))+HZ*1.1*float(hz(V(x),V(y))[0,0]) for x,y,_ in k]; face(k,[(0,0)]*4,'far',[tuple(q) for q in w],None,True)
    v,fc=ICO[1]; s_=nz(V(-.62,-.50,.55)); cnt=0
    for _ in range(9000):                # woods far away
        x,y=R.uniform(-260,260),R.uniform(-330,-20)
        if abs(x)<69 and y>-107 or float(ss(.46,.58,fbm(x+70,y,.022)[0] if np.ndim(fbm(x+70,y,.022)) else fbm(x+70,y,.022)))<R.random() or abs(y-float(RIV(x)))<13 or abs(x-float(rx(y))-8*np.sin((y+108)*.03))<8: continue
        r_=R.uniform(3.2,5.4); z=F0(x,y)+r_*.55; k=R.uniform(.8,1.2); h=float(hz(V(x),V(y))[0,0])
        for q in fc:
            p=v[list(q)]*V(r_,r_,r_*.85)*R.uniform(.93,1.07)+V(x,y,z); m=nz(v[list(q)].mean(0)); 
            if m[2]<-.45: continue
            l=.45+.75*max(0,float(m@s_)); c=V(.060,.150,.050)*k*l*(1-h)+HZ*h; face(p,[(0,0)]*3,'far',tuple(c))
        cnt+=1
        if cnt>330: break
    print('far woods',cnt)
country()
pl=[]
for _ in range(9000):                    # leafy trees again, the further from the castle the more
    x,y=R.uniform(-68,68),R.uniform(-106,-24); d=abs(x-float(rx(y))); k=float(ss(-24,-62,y))
    if d<4.6+3*k or abs(y-float(RIV(x)))<11 or abs(x)<19 and y>-30 or R.random()>.12+.6*k*float(ss(.42,.56,fbm(x,y,.05))) or any((x-a)**2+(y-b)**2<3.3**2 for a,b in pl): continue
    if d<14 and y<-34 and R.random()<.6: continue      # keeps the view down the road open
    pl.append((x,y)); tree(x,y,F0(x,y)-.05,R.uniform(1.0,1.55),y<-46,(R.uniform(.72,.98),R.uniform(.80,.98),R.uniform(.66,.9)))
    if len(pl)>150: break
print('trees',len(pl))
for x,y,s_ in((-9,-31,1.3),(13,-36,1.2),(-4,-45,1.1)): dead(x,y,s_)
for s in(-1,1):
    for y in(-29,-38,-48,-58):
        x=float(rx(y))+s*3.5
        with at(x,y,F0(x,y),R.uniform(-12,12)): box((0,0,.45),(.7,.7,1.3),'stone',C); box((0,0,1.18),(.86,.86,.16),'stone',DK)
# the bridge they came over
bx_,by_=float(rx(-76)),float(RIV(rx(-76))); L_=9.; dz=lambda t:-2.95+.85*float(ss(L_,4.5,abs(t)))
for i in range(38): t=-L_+(i+.5)*2*L_/38; beam((bx_-2.4,by_+t,dz(t)),(bx_+2.4,by_+t,dz(t)),.44,.12,'plank',tv((1.05,.96,.86),.07))
for s in(-1,1):
    x=bx_+s*2.4; ts=np.linspace(-L_,L_,13); pipe([(x,by_+t,dz(t)+1.05) for t in ts],.12,'beam',5); [box((x,by_+t,dz(t)+.4),(.24,.24,1.5),'beam') for t in ts[1:-1]]
    for t in(-L_-.2,L_+.2): box((x+s*.3,by_+t,-2.6),(.95,.95,2.6),'stone',C)
    for t in(-3.4,3.4): beam((x-s*.3,by_+t,-6),(x-s*.3,by_+t,dz(t)-.1),.36)
# an old watchtower that lost its top
tower(-25,-56,2.5,9.5,None,False,2.6); [rock(-25+R.uniform(-5,5),-56+R.uniform(-5,5),F0(-25,-56)-.1,R.uniform(.3,.8),'stone') for _ in range(12)]
finish('court',dict(sun=(-.62,-.50,.55),sun_k=2.2,sun_c=(.86,.86,1.0),soft=7.,sky=(.50,.58,.86),sky_k=.95,exp=2.3,vk=1.4,point=PT,block=lambda X,Y:(np.abs(X)>19)|(Y<-26)|(Y>G+1.8)|((Y>G-.7)&((X>.62)|(X<-1.45)))|(H(X,Y)>2.4),extra=dict(mask=mask(EXT,1600,ground),ext=[EXT[0],-EXT[3],EXT[2],-EXT[1]])),ext=(-24,-30,24,16),cell=.25,samples=26,ground=(1240,1364),floor=H)
