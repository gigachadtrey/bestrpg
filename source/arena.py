"""The bridge of the world map at full size: the same river, banks, woods, castle and mountains, taken from the map's own shape and scaled up until a person is a person.
The bridge runs along +X, from the beach road to the castle. Used for walking across and for the fight on it."""
from worldkit import *
# ---- the country, copied from map.py: keep the two alike
def line(X,Y,P):
    d=np.full(np.shape(X),1e9)
    for (a,b),(c,e) in zip(P,P[1:]): t=np.clip(((X-a)*(c-a)+(Y-b)*(e-b))/((c-a)**2+(e-b)**2),0,1); d=np.minimum(d,np.hypot(X-a-t*(c-a),Y-b-t*(e-b)))
    return d
RIVER=[(-27,14),(-14,3),(-6,-9),(6,-17),(9,-31),(16,-44),(15,-80)]; WEST=[(-72,34),(-52,40),(-30,45),(-10,42)]; EAST=[(6,40),(24,46),(46,40),(62,28),(72,12)]; SPUR=[(-58,8),(-50,-8)]
ROAD=[(-16,-55),(-16,-47),(-15,-34),(-9,-20),(-1.5,-13.2),(8,-5),(14.5,.7),(20.7,5.6)]; ROAD2=[(14.2,.4),(12.2,8),(12,20),(-1,36),(-2,54),(4,62)]; ROAD3=[(14.8,.9),(24,-2),(42,-4),(60,-22)]; TOWN=(25,9); PEAK=(26,62); CRYS=(63,-26); TOWER=(-70,-20)
def coast(X,Y): r=np.hypot((X+2)/93,(Y-3)/68); a=(fbm(X,Y,.030)-.5)*.62+(fbm(X+50,Y,.09)-.5)*.20; b=.20*np.exp(-((X+44)/13)**2-((Y+62)/22)**2)+.16*np.exp(-((X-50)/11)**2-((Y+66)/20)**2); return (1-r+a*.9-b)*66     # metres inland, more or less
def HM(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); c=coast(X,Y); n=fbm(X,Y,.07); m=fbm(X+30,Y,.22)-.5; rd=1-np.abs(2*fbm(X+11,Y-7,.10)-1); r2=1-np.abs(2*fbm(X-5,Y+17,.23)-1)
    base=np.where(c<0,np.maximum(-4.,c*.16),np.minimum(.14*c,.75)+ss(4,20,c)*(n*1.7-.2)); flat=lambda P,r:1-ss(r*.6,r*1.5,np.hypot(X-P[0],Y-P[1]))
    mt=lambda P,w,h:ss(w,w*.12,line(X,Y,P)+(n-.5)*9)*h*(.38+.44*rd+.34*r2); up=np.maximum.reduce([mt(WEST,12,14),mt(EAST,13,15),mt(SPUR,8,8),24*ss(20,1,np.hypot(X-PEAK[0],Y-PEAK[1])+(rd-.5)*5)**1.35*(.62+.42*rd)]); up=up*ss(1.5,8,c)*ss(2.0,5.5,line(X,Y,ROAD2))
    z=base+up+m*.22*ss(2,6,c); dune=ss(34,46,X)*ss(12,2,Y)*ss(3,9,c); z=z+dune*(.55*np.sin((X*.42+Y*.20)+3*n)*(.6+n)+.35)
    f=np.maximum(flat(TOWN,10.5),np.maximum(flat(CRYS,4),flat(TOWER,4.5))); z=z*(1-f)+1.35*f; rv=line(X,Y,RIVER)+(fbm(X,Y,.16)-.5)*2.0; w=1.5+.03*np.maximum(0,14-Y); lake=np.hypot((X+31)/9.5,(Y-17)/6.5)+(n-.5)*.5
    cut=np.maximum(ss(w+2.4,w-.4,rv),ss(1.32,.92,lake))*ss(-3,2,c); return z*(1-cut)-1.05*cut
def slope(X,Y,e=.7): return np.hypot((HM(X+e,Y)-HM(X-e,Y))/(2*e),(HM(X,Y+e)-HM(X,Y-e))/(2*e))
def groundM(X,Y):
    z=HM(X,Y); c=coast(X,Y); n=fbm(X,Y,.5)-.5; st=slope(X,Y); rd=np.minimum(np.minimum(line(X,Y,ROAD),line(X,Y,ROAD2)),line(X,Y,ROAD3))+n*.7; sand=np.maximum.reduce([ss(.46+n*.16,.26,z),ss(34+n*7,41+n*7,X)*ss(13+n*6,5+n*6,Y)*ss(3.6,2.4,z),ss(1.0,.55,rd)*.95])
    rock=np.maximum(ss(.75,1.15,st+n*.4),ss(3.6,6.2,z+n*2)); snow=ss(7.2,9.6,z+n*3.2)*ss(1.9,1.1,st+n*.3); return sand*(1-rock),rock,snow

# ---- from the map to here
K=1/.42; bx,by,ba,BM,ZB=-1.5,-13.2,atan2(8.2,9.5),0,0; bd=V(cos(ba),sin(ba)); fm=lambda x,y:float(HM(x,y)); ks=np.arange(0,9,.1); hz=lambda k:fm(bx+bd[0]*k,by+bd[1]*k)
ends=[next(k for k in ks if min(hz(s*k),hz(s*(k+.5)))>.62 and all(fm(bx+bd[0]*s*k-bd[1]*o,by+bd[1]*s*k+bd[0]*o)>.45 for o in(-.8,0,.8)))+.55 for s in(-1,1)]; mid=(ends[1]-ends[0])/2; bx,by=bx+bd[0]*mid,by+bd[1]*mid; BL=(ends[0]+ends[1])/2*K
toM=lambda X,Y:(bx+(np.asarray(X,float)*bd[0]-np.asarray(Y,float)*bd[1])/K,by+(np.asarray(X,float)*bd[1]+np.asarray(Y,float)*bd[0])/K)
def fromM(x,y): d=V(x-bx,y-by)*K; return float(d[0]*bd[0]+d[1]*bd[1]),float(-d[0]*bd[1]+d[1]*bd[0])
Z0=(hz(-BL/K)+hz(BL/K))/2*K; W=5.4; WET=-Z0; RISE=.95; FLAT=6.2; print('half length',BL,'water at',WET)
dk=lambda x:RISE*float(ss(BL,FLAT,abs(x)))           # up at each end, level where they fight
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); z=HM(*toM(X,Y))*K-Z0; near=ss(60,20,np.hypot(X,Y)); z=z+(fbm(X,Y,.35)-.5)*.35*near*ss(3.2,5,np.abs(Y))*ss(WET+.3,WET+1.2,z)
    a=ss(5.4,3.2,np.abs(Y))*ss(BL-1.4,BL-.2,np.abs(X))*ss(BL+17,BL+9,np.abs(X)); return z*(1-a)+(-.02)*a      # level ground where the road meets the planks
F0=lambda x,y:float(H(x,y))
def ground(X,Y):
    s,r,w=groundM(*toM(X,Y)); n=fbm(X,Y,.8)-.5; z=H(X,Y); on=ss(2.1+n,1.3+n,np.abs(Y))*ss(BL+22,BL+10,np.abs(X))*(np.abs(X)>BL-1); wet=ss(WET+1.5+n,WET+.6+n,z); return np.maximum(s*(1-.6*wet),on*.95),np.maximum(r*(1-on),wet*.8*(1-on)),w
EXT=(-66,-60,66,60); FAR=(-190,-190,250,290)
terrain(EXT,1.2,H)
def far():      # the rest of the country, coarse, cut out around the middle
    st=5.; xs=np.arange(FAR[0],FAR[2]+.1,st); ys=np.arange(FAR[1],FAR[3]+.1,st); X,Y=np.meshgrid(xs,ys); inn=(X>EXT[0]-1)&(X<EXT[2]+1)&(Y>EXT[1]-1)&(Y<EXT[3]+1); edge=(X>EXT[0]+6)&(X<EXT[2]-6)&(Y>EXT[1]+6)&(Y<EXT[3]-6); Z=H(X,Y)-inn*1.0; s,r,w=groundM(*toM(X,Y)); e=2.; gx=(H(X+e,Y)-H(X-e,Y))/(2*e); gy=(H(X,Y+e)-H(X,Y-e))/(2*e); L=np.clip((gx*.55+gy*.42+.60)/np.sqrt(1+gx*gx+gy*gy),.0,1); L=.50+.62*L
    n=(fbm(X,Y,.05)-.5)[...,None]; g=np.array((.30,.52,.16))*(1+n*.5); ro=np.array((.56,.50,.52))*(1+n*.6); sa=np.array((.80,.74,.62)); sn=np.array((.96,.97,1.03)); C_=g*(1-s[...,None])+sa*s[...,None]; C_=C_*(1-r[...,None])+ro*r[...,None]; C_=C_*(1-w[...,None])+sn*w[...,None]; C_=C_*L[...,None]
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            q=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
            if all(edge[a] for a in q) or all(Z[a]<WET-3 for a in q): continue
            face([(X[a],Y[a],Z[a]) for a in q],[(0,0)]*4,'far',[tuple(C_[a]) for a in q])
far()
def sea(ext,st,hole=None):
    xs=np.arange(ext[0],ext[2]+.1,st); ys=np.arange(ext[1],ext[3]+.1,st); X,Y=np.meshgrid(xs,ys); Q=np.clip(WET-H(X,Y)+.5,0,5)/5
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            c=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
            if max(Q[a] for a in c)<.012 or hole and hole[0]-.1<=xs[i]<hole[2]-.1 and hole[1]-.1<=ys[j]<hole[3]-.1: continue
            face([(xs[a[1]],ys[a[0]],WET) for a in c],[(0,0)]*4,'sea',[(float(Q[a]),0,0) for a in c])
sea((-60,-60,60,60),2.); sea((-180,-180,240,240),6.,(-60,-60,60,60))
# ---- the bridge: bright planks, dark rails on posts, four square stone posts. The same as the little one
n=int(2*BL/.46); xs=[-BL+(i+.5)*2*BL/n for i in range(n)]
for x in xs:
    e=BL/n*.94; sl=(dk(x+e)-dk(x-e))/(2*e)
    o=R.uniform(-.04,.04); beam((x,-W/2+o,dk(x)-.055),(x,W/2+o,dk(x)-.055),2*BL/n-.035,.11,'plank',tv((1.1,1,.9),.07),up=(-sl,0,1))
q=np.linspace(-BL,BL,33)
for y in(-W*.40,0,W*.40): [beam((a,y,dk(a)-.30),(b,y,dk(b)-.30),.24,.34) for a,b in zip(q,q[1:])]
def fence(s):
    y=s*(W/2+.02); PX=np.linspace(-BL,BL,13)[1:-1]
    pipe([(x,y,dk(x)+1.02) for x in q],.095,'beam',8,smooth=True)
    for x in PX: box((x,y,dk(x)+.30),(.22,.22,1.50),'beam',tv((1,1,1),.08),skip=''); box((x,y,dk(x)+1.02),(.27,.27,.24),'beam',tv((.95,.95,.95),.05),skip='')
fence(-1)
with dyn('rail',(0,0,0)): fence(1)
for x in(-BL*.36,BL*.36):
    for y in(-W*.42,W*.42): beam((x,y,WET-3.2),(x,y,dk(x)-.25),.34)
    beam((x,-W*.42,WET+.2),(x,W*.42,dk(x)-.7),.18); beam((x,W*.42,WET+.2),(x,-W*.42,dk(x)-.7),.18)
for s in(-1,1):
    for t in(-1,1): box((s*(BL+.25),t*(W/2+.42),.42),(.86,.80,2.3),'stone',(.86,.88,.98),skip=''); box((s*(BL+.25),t*(W/2+.42),1.62),(1.0,.94,.16),'stone',(.92,.94,1.02),skip='')
    box((s*(BL-.10),0,-.92),(1.1,W+.7,1.80),'stone',(.86,.88,.98),skip='')
# ---- round leafy trees like the ones on the map, where the map has woods
def broad(x,y,z,s,c=2): t=tv((.92,1.12,.72),.16); pipe([(x,y,z-.3),(x+.05*s,y,z+.6*s),(x,y,z+1.25*s)],[.24*s,.17*s,.14*s],'bark',7); blob((x,y,z+2.05*s),(1.24*s,1.24*s,1.28*s),'leaf',c,.22,t); post(.34*s,x,y)
pl=[]
for _ in range(9000):
    x,y=R.uniform(-150,150),R.uniform(-90,170); z=F0(x,y); mx,my=toM(x,y); d=hypot(x,y)
    if not WET+1.4<z<9 or min(float(line(V(mx),V(my),P)[0]) for P in(ROAD,ROAD2,ROAD3))<1.7 or np.hypot(mx-TOWN[0],my-TOWN[1])<8.6 or float(slope(mx,my))>.9: continue
    w=float(fbm(mx,my,.045)); k=ss(.47,.58,w)*.95+.05
    if R.random()>k or (abs(y)<6.5 and abs(x)<BL+9) or (y<-3 and abs(x)<BL+4 and y>-22) or any((x-a)**2+(y-b)**2<(2.6 if d<55 else 3.6)**2 for a,b in pl): continue
    pl.append((x,y)); broad(x,y,z-.05,R.uniform(.95,1.55),2 if d<45 else 1)
    if len(pl)>250: break
print('trees',len(pl))
for _ in range(1500):
    x,y=R.uniform(-40,40),R.uniform(-22,34); z=F0(x,y)
    if z>WET+1.5 and not(abs(y)<2.6) and float(slope(*toM(x,y)))<.7: tuft(x,y,z)
for _ in range(420):
    x,y=R.uniform(-30,30),R.uniform(-30,44); z=F0(x,y)
    if WET-.8<z<WET+1.2 and abs(y)>W/2+1.2: rock(x,y,z-.05,R.uniform(.25,.95))
# ---- the castle at the end of the road, the map's own model at its real size
cx,cy=fromM(*TOWN); CZ=1.35*K-Z0
def castle_():
    global CS,CR,turret,degrees_; CS=(.80,.80,.90); CR=(.62,.66,.86)
    def turret(x,y,r,h,roof=True,t=CS):
        lathe([(r*1.18,-.4),(r*1.08,.3),(r,.4),(r*.96,h),(r*1.2,h+.12),(r*1.2,h+.42),(r*1.0,h+.42),(r*.98,h+.1)],'stone',(x,y,0),10,t,smooth=False)
        if roof: lathe([(r*1.28,0),(r*.7,.9*r+.35),(.03,2.5*r+.5)],'roof',(x,y,h+.40),10,CR)
        else: [box((x+cos(a)*r*1.08,y+sin(a)*r*1.08,h+.42+k*.10),(.22*r+.10,.20,.30+k*.2),'stone',t,rz=degrees_(a)) for a,k in((.2,1),(1.0,.2),(2.6,.9),(3.5,1.4),(4.4,.1))]
        [box((x+cos(a)*r*.99,y+sin(a)*r*.99,h*q),(.06,.12,.30),'glow',(.50,1.0,1.05),rz=degrees_(a)) for a,q in((pi,.72),(pi+.9,.5))] if roof else None
        post(r*1.15,x,y)
    degrees_=lambda a:float(np.degrees(a))
    with at(cx,cy,CZ,38.3-float(np.degrees(ba)),1.12*K):
        c4=[(-3.6,-3.3),(3.4,-3.4),(3.5,3.3),(-3.5,3.4)]
        turret(*c4[0],.72,2.3); turret(*c4[1],.72,1.5,False); turret(*c4[2],.78,2.7); turret(*c4[3],.72,1.9,False)
        def curtain(p,q,h=1.35,gap=()):
            p,q=V(*p),V(*q); L=np.hypot(*(q-p)); n=int(L/.55); r=float(np.degrees(np.arctan2(*(q-p)[::-1])))
            for i in range(n):
                c=p+(q-p)*(i+.5)/n; k=h if i not in gap else R.uniform(.25,.7)
                with at(c[0],c[1],0,r):
                    box((0,0,k/2-.2),(L/n+.01,.36,k+.4),'stone',tv(CS,.05)); solid(L/n,.40)
                    if i%2 and i not in gap: box((0,-.10,k+.12),(.30,.16,.26),'stone',CS)
                    if i in gap: [rock(R.uniform(-.3,.3),R.uniform(-1.0,1.0),0,R.uniform(.12,.24),'stone') for _ in range(3)]
        curtain(c4[0],c4[1],gap=(5,6,7)); curtain(c4[1],c4[2]); curtain(c4[2],c4[3],gap=(8,9)); curtain((-3.55,-3.3),(-3.55,-1.0)); curtain((-3.5,1.0),(-3.5,3.4))
        turret(-3.7,-.95,.46,1.9,False); turret(-3.7,.95,.46,2.0); box((-3.62,0,1.75),(.62,1.6,.75),'stone',CS); box((-3.70,0,.62),(.30,1.2,1.5),'iron',(.12,.11,.16))     # gatehouse
        with at(-3.95,.34,0,24): box((0,0,.62),(.07,.55,1.2),'plank',(.62,.46,.40))
        with at(-4.45,-.60,.02,20): box((0,0,.05),(1.15,.56,.07),'plank',(.62,.46,.40))
        box((.7,.2,1.3),(3.0,2.8,3.0),'stone',tv(CS)); [box((.7+a*1.36,.2+b*1.26,3.0),(.42,.42,.5),'stone',CS) for a in(-1,0,1) for b in(-1,0,1) if a or b]
        quad((-.75,-1.25,2.82),(2.15,-1.25,2.82),(2.15,1.65,2.82),(-.75,1.65,2.82),'roof',CR); turret(1.5,1.1,.62,4.3); turret(-.45,-.85,.55,3.6); turret(1.9,-.9,.45,3.3,False)
        [box((-.82,y,z),(.06,.24,.46),'glow',(.50,1.0,1.05)) for y in(-.2,.6,1.2) for z in(1.3,2.2)]
        solid(3.0,2.8,.7,.2)
        for x,y,k in((-2.4,-1.9,.8),(-2.2,2.3,.7),(2.6,2.6,.6)): pipe([(x,y,0),(x+.05,y,.5*k),(x-.10,y+.1,1.0*k),(x+.1,y+.3,1.5*k)],[.10*k,.08*k,.05*k,.01],'bark',5); pipe([(x-.03,y,.7*k),(x-.35,y-.1,1.2*k)],[.05*k,.01],'bark',4)
        for _ in range(16): a=R.uniform(0,6.28); r_=R.uniform(4.6,6.0); rock(cos(a)*r_,sin(a)*r_,-.05,R.uniform(.10,.30),'stone',False) if not 2.7<a<3.6 else None
    
castle_()
def bl(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); deck=(np.abs(X)<BL+.8)&(np.abs(Y)<W/2-.22); road=(np.abs(X)>=BL+.8-.3)&(np.abs(X)<BL+15)&(np.abs(Y)<4.0); return ~(deck|road)
fl=lambda X,Y:np.where(np.abs(X)<BL+.3,RISE*ss(BL,FLAT,np.abs(X)),H(X,Y))
finish('bridge',dict(sun=(-.55,-.42,.60),sun_k=4.3,sun_c=(1,.92,.80),soft=1.,sky=(.50,.66,1.0),sky_k=1.0,exp=2.7,vk=1.7,block=bl,extra=dict(mask=mask(EXT,1400,ground),ext=[EXT[0],-EXT[3],EXT[2],-EXT[1]],half=round(BL,2),castle=[round(cx,1),round(CZ,1),round(-cy,1)])),ext=(-BL-16,-6,BL+16,6),cell=.2,samples=26,ground=(1100,1000),floor=fl)
