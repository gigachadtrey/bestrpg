"""The world map: a whole country in miniature. A person is 70 cm tall here, a tree a little more, a mountain 10 to 16 metres. Blender axes: +Y is north."""
from worldkit import *
EXT=(-112,-90,112,90)
def line(X,Y,P):
    d=np.full(np.shape(X),1e9)
    for (a,b),(c,e) in zip(P,P[1:]): t=np.clip(((X-a)*(c-a)+(Y-b)*(e-b))/((c-a)**2+(e-b)**2),0,1); d=np.minimum(d,np.hypot(X-a-t*(c-a),Y-b-t*(e-b)))
    return d
RIVER=[(-27,14),(-14,3),(-6,-9),(6,-17),(9,-31),(16,-44),(15,-80)]; WEST=[(-72,34),(-52,40),(-30,45),(-10,42)]; EAST=[(6,40),(24,46),(46,40),(62,28),(72,12)]; SPUR=[(-58,8),(-50,-8)]
ROAD=[(-16,-55),(-16,-47),(-15,-34),(-9,-20),(-1.5,-13.2),(8,-5),(14.5,.7),(20.7,5.6)]; ROAD2=[(14.2,.4),(12.2,8),(12,20),(-1,36),(-2,54),(4,62)]; ROAD3=[(14.8,.9),(24,-2),(42,-4),(60,-22)]; ROAD4=[(11.6,21.6),(14.5,25.5),(16.6,31.5)]; ROAD5=[(40,-3.8),(42,-12),(41.5,-20),(45,-29)]; ROAD6=[(49,-35),(55,-36),(59,-37)]; OASIS=(47,-34); PIT=(62,-38); TOWN=(25,9); PEAK=(26,62); CRYS=(63,-26); TOWER=(-70,-20)
def coast(X,Y): r=np.hypot((X+2)/93,(Y-3)/68); a=(fbm(X,Y,.030)-.5)*.62+(fbm(X+50,Y,.09)-.5)*.20; b=.20*np.exp(-((X+44)/13)**2-((Y+62)/22)**2)+.16*np.exp(-((X-50)/11)**2-((Y+66)/20)**2); return (1-r+a*.9-b)*66     # metres inland, more or less
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); c=coast(X,Y); n=fbm(X,Y,.07); m=fbm(X+30,Y,.22)-.5; rd=1-np.abs(2*fbm(X+11,Y-7,.10)-1); r2=1-np.abs(2*fbm(X-5,Y+17,.23)-1)
    base=np.where(c<0,np.maximum(-4.,c*.16),np.minimum(.14*c,.75)+ss(4,20,c)*(n*1.7-.2)); flat=lambda P,r:1-ss(r*.6,r*1.5,np.hypot(X-P[0],Y-P[1]))
    mt=lambda P,w,h:ss(w,w*.12,line(X,Y,P)+(n-.5)*9)*h*(.38+.44*rd+.34*r2); up=np.maximum.reduce([mt(WEST,12,14),mt(EAST,13,15),mt(SPUR,8,8),24*ss(20,1,np.hypot(X-PEAK[0],Y-PEAK[1])+(rd-.5)*5)**1.35*(.62+.42*rd)]); up=up*ss(1.5,8,c)*ss(2.0,5.5,line(X,Y,ROAD2))*ss(.9,3.6,line(X,Y,ROAD4))
    z=base+up+m*.22*ss(2,6,c); dune=ss(34,46,X)*ss(12,2,Y)*ss(3,9,c); z=z+dune*(.55*np.sin((X*.42+Y*.20)+3*n)*(.6+n)+.35)
    f=np.maximum(np.maximum(flat(TOWN,10.5),flat(OASIS,7.5)),np.maximum(flat(CRYS,4),flat(TOWER,4.5))); z=z*(1-f)+1.35*f; pr=np.hypot(X-PIT[0],Y-PIT[1])+(n-.5)*.7; pk=ss(8.6,6.2,pr); z=z*(1-pk)+1.75*pk+.42*np.exp(-((pr-5.3)/.9)**2)-2.35*ss(4.9,.2,pr); rv=line(X,Y,RIVER)+(fbm(X,Y,.16)-.5)*2.0; w=1.5+.03*np.maximum(0,14-Y); lake=np.hypot((X+31)/9.5,(Y-17)/6.5)+(n-.5)*.5
    cut=np.maximum(ss(w+2.4,w-.4,rv),ss(1.32,.92,lake))*ss(-3,2,c); return z*(1-cut)-1.05*cut
# the way up the mountain, cut into the slope with the same bends, clearings and cliff as the real trail (peak.py). TU: metres of the real trail
YS=.205; GX,GY=16.6,31.5; SPOT=[(33,5.2),(63,5.6),(94,7.6)]; tu=lambda Y:(np.asarray(Y,float)-GY)/YS; wy=lambda t:GY+YS*np.asarray(t,float)
px=lambda t:GX+.30*6.4*np.sin(np.asarray(t,float)*.075)*ss(0,14,np.asarray(t,float))+.042*np.maximum(0,np.asarray(t,float))
wd=lambda t:.26*(2.5+sum(r*.72*np.exp(-((np.asarray(t,float)-c)/(r*1.05))**4) for c,r in SPOT)); BASE=lambda t:1.62+.37*np.interp(t,[0,8,24,27,39,54,57,69,84,88,104],[0,.8,4.2,4.4,4.4,9.0,9.2,9.2,14.0,14.4,14.4]); CT=102.6
H0_=H
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); z=H0_(X,Y); t=tu(Y); d=X-px(t); a=np.abs(d); w=wd(t); n=fbm(X,Y,.5); m=fbm(X+9,Y,1.3)-.5; fl=BASE(t); west=d<0
    drop=ss(40,47,t)*ss(82,75,t)*west; side=fl+ss(w+.10,w+2.2,a)*(1.3+1.5*n)*np.where(west,.75,1.)+m*.30*ss(w,w+.7,a); far_=np.where(west,np.minimum(z,fl+3.2+2.5*n),np.maximum(z,fl+3.)); g=side+(far_-side)*ss(w+1.2,w+np.where(west,7.5,5.),a)
    dn=fl-ss(w,w+1.6,a)*(1.6+1.2*n)+m*.3*ss(w,w+.6,a); g=g*(1-drop)+(dn+(np.minimum(z,fl+1.)-dn)*ss(w+2.2,w+6,a))*drop; wall=ss(CT+.6,CT+5,t+2*m); g=np.maximum(g,g*(1-wall)+np.maximum(z,fl+3.6+1.4*n)*wall)
    k=ss(-1,6,t)*ss(9.5,6.5,a)*ss(CT+26,CT+10,t); return z*(1-k)+g*k
def slope(X,Y,e=.7): return np.hypot((H(X+e,Y)-H(X-e,Y))/(2*e),(H(X,Y+e)-H(X,Y-e))/(2*e))
def ground(X,Y):
    z=H(X,Y); c=coast(X,Y); n=fbm(X,Y,.5)-.5; st=slope(X,Y); rd=np.minimum.reduce([line(X,Y,P) for P in(ROAD,ROAD2,ROAD3,ROAD4,ROAD5,ROAD6)])+n*.7; sand=np.maximum.reduce([ss(.46+n*.16,.26,z),ss(34+n*7,41+n*7,X)*ss(13+n*6,5+n*6,Y)*ss(3.6,2.4,z),ss(1.0,.55,rd)*.95])
    t=tu(Y); a_=np.abs(X-px(t)); up_=ss(-1,4,t)*ss(CT+2,CT-1,t); gr=up_*ss(wd(t)+.75,wd(t)+.10,a_+n*.6); st=st*(1-gr); hi=ss(9,7,a_)*ss(-1,6,t)*ss(CT+20,CT+8,t)*.75; sand=np.maximum(sand,up_*ss(96,90,t)*ss(.46,.24,a_+n*.35)*.95)
    pit_=ss(9.4,7.4,np.hypot(X-PIT[0],Y-PIT[1])); sand=np.maximum(sand,pit_); rock=np.maximum(ss(.75,1.15,st+n*.4),ss(3.6,6.2,z+n*2))*(1-pit_)*(1-gr); snow=(1-hi)*ss(7.2,9.6,z+n*3.2)*ss(1.9,1.1,st+n*.3); return sand*(1-rock),rock,snow
F0=lambda x,y:float(H(x,y))
def ground_mesh(step=1.25,k=4,box_=(96,96,115,118)):      # the whole country, with a finer net where the mountain path is
    x0,y0,x1,y1=EXT; nx,ny=round((x1-x0)/step),round((y1-y0)/step); xs=np.linspace(x0,x1,nx+1); ys=np.linspace(y0,y1,ny+1); X,Y=np.meshgrid(xs,ys); Z=H(X,Y)-1.1*ss(6.0,4.9,np.hypot(X-PIT[0],Y-PIT[1])); I0,J0,I1,J1=box_; f=lambda q:face(q,[(p[0],-p[1]) for p in q],'ground',(1,1,1),'ground',True)
    for j in range(ny):
        for i in range(nx):
            if not(I0<=i<I1 and J0<=j<J1): f([(X[a],Y[a],Z[a]) for a in((j,i),(j,i+1),(j+1,i+1),(j+1,i))])
    u=np.linspace(xs[I0],xs[I1],(I1-I0)*k+1); v=np.linspace(ys[J0],ys[J1],(J1-J0)*k+1); U,W_=np.meshgrid(u,v); Q=H(U,W_)
    Q[0]=np.interp(u,xs,Z[J0]); Q[-1]=np.interp(u,xs,Z[J1]); Q[:,0]=np.interp(v,ys,Z[:,I0]); Q[:,-1]=np.interp(v,ys,Z[:,I1])      # the seam follows the coarse net
    for j in range(len(v)-1):
        for i in range(len(u)-1): f([(U[a],W_[a],Q[a]) for a in((j,i),(j,i+1),(j+1,i+1),(j+1,i))])
ground_mesh()
def sea():
    xs=np.arange(-112,112.1,2.); ys=np.arange(-90,90.1,2.); X,Y=np.meshgrid(xs,ys); Q=np.clip(-H(X,Y)+.4,0,4)/4; T=lambda q:(float(q),0,0)
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            c=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
            if max(Q[a] for a in c)>.012: face([(xs[a[1]],ys[a[0]],0) for a in c],[(0,0)]*4,'sea',[T(Q[a]) for a in c])
    I=[(-112,90),(-112,-90),(112,-90),(112,90),(-112,90)]; O=[(-500,500),(-500,-500),(500,-500),(500,500),(-500,500)]
    for a,b,c,d in zip(I,I[1:],O,O[1:]):
        for i in range(8):
            for k in range(5): L=lambda p,q,t:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t); f=lambda s,t:(*L(L(a,b,s),L(c,d,s),t**1.6),0); face([f(i/8,k/5),f(i/8,(k+1)/5),f((i+1)/8,(k+1)/5),f((i+1)/8,k/5)],[(0,0)]*4,'sea',(1.,0,0))
sea()
# --- woods: broad trees in the west and along the road, firs up north, palms by the sand
def broad(x,y,z,s): t=tv((.92,1.12,.72),.16); pipe([(x,y,z-.1),(x,y,z+.45*s)],[.09*s,.06*s],'bark',4); blob((x,y,z+.85*s),(.52*s,.52*s,.55*s),'leaf',1,.26,t); post(.30*s,x,y)
def fir(x,y,z,s,snow):
    for k,(r,h) in enumerate(((.50,.28),(.38,.70),(.24,1.10))):
        for i in range(6): a,b=2*pi*i/6+k,2*pi*(i+1)/6+k; q=lambda t:V(x+cos(t)*r*s,y+sin(t)*r*s,z+h*s); top=V(x,y,z+(h+.72)*s); lo=(.10,.17,.15); hi=(.88,.90,.98) if snow else (.20,.36,.24); face([q(a),q(b),top],[(0,0)]*3,'pine',[lo,lo,hi],('n',[(cos(a),sin(a),.6),(cos(b),sin(b),.6),(0,0,1)],V(x,y,z+h),1),True)
    post(.26*s,x,y)
pl=[]; roads=lambda x,y:min(float(line(V(x),V(y),P)[0]) for P in(ROAD,ROAD2,ROAD3,ROAD4,ROAD5))
for _ in range(60000):
    x,y=R.uniform(-96,96),R.uniform(-72,78); z=F0(x,y)
    if not .75<z<6.5 or roads(x,y)<1.5: continue
    w=float(fbm(x,y,.045)); north=y>30+8*w; desert=x>31 and y<14; t_=float(tu(y))
    if -1<t_<CT+4 and abs(x-float(px(t_)))<float(wd(t_))+2.6: continue
    k=ss(.50,.60,w) if not north else ss(.36,.50,w); k=k*.95+.012
    if desert or R.random()>k or float(slope(x,y))>.95 or any(np.hypot(x-p[0],y-p[1])<r for p,r in((TOWN,11.5),(CRYS,6),(TOWER,5),((-16,-52),7.5))): continue
    if any((x-a)**2+(y-b)**2<.80 for a,b in pl[-900:]): continue
    pl.append((x,y)); fir(x,y,z-.05,R.uniform(.60,.95),z>4.2) if north or z>3.3 else broad(x,y,z-.05,R.uniform(.55,.95))
    if len(pl)>1150: break
print('trees',len(pl))
for _ in range(500):
    x,y=R.uniform(-95,95),R.uniform(-72,72); z=F0(x,y)
    if .5<z<4 and R.random()<.22 and roads(x,y)>1.6: rock(x,y,z-.08,R.uniform(.15,.5),'rock',False)
# --- the bridge
bx,by=-1.5,-13.2; ba=atan2(8.2,9.5); bd=V(cos(ba),sin(ba)); ks=np.arange(0,9,.1); hz=lambda k:F0(bx+bd[0]*k,by+bd[1]*k)
ends=[next(k for k in ks if min(hz(s*k),hz(s*(k+.5)))>.62 and all(F0(bx+bd[0]*s*k-bd[1]*o,by+bd[1]*s*k+bd[0]*o)>.45 for o in(-.8,0,.8)))+.55 for s in(-1,1)]; mid=(ends[1]-ends[0])/2; bx,by=bx+bd[0]*mid,by+bd[1]*mid; BL=(ends[0]+ends[1])/2; za,zb=hz(-BL),hz(BL); print('bridge half length',BL,'ends',za,zb)
dk=lambda x:za+(zb-za)*(x+BL)/(2*BL)+.05+.42*max(0,1-(x/BL)**2)
with at(bx,by,0,float(np.degrees(ba))):
    n=int(2*BL/.40); xs=[-BL+(i+.5)*2*BL/n for i in range(n)]; [box((x,0,dk(x)-.045),(2*BL/n-.04,1.5,.09),'plank',tv((1.1,1,.9))) for x in xs]
    for s in(-1,1):
        q=np.linspace(-BL,BL,11); pipe([(x,s*.74,dk(x)+.42) for x in q],.04,'beam',5); [beam((a,s*.60,dk(a)-.14),(b,s*.60,dk(b)-.14),.10,.14) for a,b in zip(q,q[1:])]; [box((x,s*.74,dk(x)-.10),(.10,.10,1.1),'beam') for x in q[1:-1:2]]; [beam((x,s*.66,-.9),(x,s*.66,dk(x)-.1),.13) for x in(-BL*.34,BL*.34)]
        [box((s*(BL+.02),t*.86,(za if s<0 else zb)+.12),(.34,.30,.90),'stone',(.86,.88,.98)) for t in(-1,1)]; box((s*(BL-.10),0,(za if s<0 else zb)-.32),(.5,1.7,.62),'stone',(.86,.88,.98))
    q=np.linspace(-BL-.5,BL+.5,17); [walk((a,-1.3,dk(max(-BL,min(BL,a)))),(b,-1.3,dk(max(-BL,min(BL,b)))),(b,1.3,dk(max(-BL,min(BL,b)))),(a,1.3,dk(max(-BL,min(BL,a))))) for a,b in zip(q,q[1:])]
# --- a ruined castle on its low hill, no bigger than a garden. The gate looks west down the road (local -X)
CS=(.80,.80,.90); CR=(.62,.66,.86)
def turret(x,y,r,h,roof=True,t=CS):
    lathe([(r*1.18,-.4),(r*1.08,.3),(r,.4),(r*.96,h),(r*1.2,h+.12),(r*1.2,h+.42),(r*1.0,h+.42),(r*.98,h+.1)],'stone',(x,y,0),10,t,smooth=False)
    if roof: lathe([(r*1.28,0),(r*.7,.9*r+.35),(.03,2.5*r+.5)],'roof',(x,y,h+.40),10,CR)
    else: [box((x+cos(a)*r*1.08,y+sin(a)*r*1.08,h+.42+k*.10),(.22*r+.10,.20,.30+k*.2),'stone',t,rz=degrees_(a)) for a,k in((.2,1),(1.0,.2),(2.6,.9),(3.5,1.4),(4.4,.1))]
    [box((x+cos(a)*r*.99,y+sin(a)*r*.99,h*q),(.06,.12,.30),'glow',(.50,1.0,1.05),rz=degrees_(a)) for a,q in((pi,.72),(pi+.9,.5))] if roof else None
    post(r*1.15,x,y)
degrees_=lambda a:float(np.degrees(a))
# the same ground plan as court.py, seen from the outside: court metres times KS, with the gate looking down the road
KS=.19; CX=(.80,.83,.95); CD=(.52,.54,.64); CF=(.46,.52,.70); KR=np.radians(38.3-90)
def kw(x,y): y=y-18; return TOWN[0]+KS*(x*cos(KR)-y*sin(KR)),TOWN[1]+KS*(x*sin(KR)+y*cos(KR))
kz=lambda x,y:(F0(*kw(x,y))-1.35)/KS
kpost=lambda r,x=0,y=0:post(r*KS,x,y)
def ktower(x,y,r,h,z=None,roof=False,broken=0,n=14):
    z=kz(x,y) if z is None else z
    with at(x,y,z):
        lathe([(r*1.22,-2),(r*1.12,.8),(r,1.2),(r*.95,h)],'stone',n=n,tint=CX,smooth=False)
        if broken:
            for i in range(n): a=2*pi*(i+.5)/n; k=max(.15,broken*(.5+.5*sin(a+x))+R.uniform(-.3,.3)); box((cos(a)*r*.86,sin(a)*r*.86,h+k/2-.1),(.5,2*pi*r/n*.96,k+.2),'stone',tv(CX,.06),rz=degrees_(a))
            lathe([(r*.8,h),(0,h-.02)],'iron',n=n,tint=(.12,.12,.16))
        else:
            lathe([(r*.95,h),(r*1.18,h+.35),(r*1.18,h+1.0),(r*1.02,h+1.0),(r*1.0,h+.2),(0,h+.2)],'stone',n=n,tint=CX,smooth=False); m=int(5*r**.5+3); [box((cos(a)*r*1.10,sin(a)*r*1.10,h+1.35),(.40,.62*r/1.6,.75),'stone',CX,rz=degrees_(a)) for a in 2*pi*np.arange(m)/m if R.random()<.85]
        if roof: lathe([(r*1.25,0),(r*.72,1.15*r),(.04,2.9*r)],'roof',(0,0,h+1.0),n,CF)
        for a,q in((-pi/2,.45),(-pi/2+.7,.72),(-pi/2-.6,.62),(-pi/2+.2,.86),(.4,.6),(2.5,.7)):
            if h>5:
                rr=(r+(r*.95-r)*q)*cos(pi/n)+.02
                with at(cos(a)*rr,sin(a)*rr,h*q-.8,degrees_(a)+90): gwin(.62,1.65,int((a*7.3+q*13.1+x)%1<.24),d=.20)
        kpost(r*1.2)
def kwall(p,q,h,gap=()):
    p,q=V(*p),V(*q); L=np.hypot(*(q-p)); n=int(round(L/2.0)); r=degrees_(np.arctan2(*(q-p)[::-1]))
    for i in range(n):
        c=p+(q-p)*(i+.5)/n; k=h if i not in gap else R.uniform(1.0,h*.55)
        with at(c[0],c[1],kz(*c),r):
            box((0,0,k/2-1),(L/n+.02,1.2,k+2),'stone',CX); solid(L/n,1.3); box((0,-.62,.1),(L/n+.02,.22,1.4),'stone',CD)
            if i in gap: [box((R.uniform(-.7,.7),0,k+.18),(R.uniform(.5,.9),1.0,R.uniform(.3,.7)),'stone',tv(CX),rz=R.uniform(-9,9)) for _ in range(2)]; [rock(R.uniform(-1,1),R.uniform(-3.4,-1),0,R.uniform(.35,.8),'stone',False,False) for _ in range(5)]
            else: [box((a*.5*L/n,-.30,k+.42),(.66,.46,.9),'stone',CX) for a in(-.5,.5) if R.random()<.85]; box((0,-.66,k-.12),(L/n+.02,.16,.28),'stone',CD)
def kstrip(y0,y1,w,mat,up,col,n):      # a paved strip with a ragged edge
    ys=np.linspace(y0,y1,n); e=[[(s*w*R.uniform(.90,1.08)*(.55 if k in(0,) else 1),y) for y,k in zip(ys,range(n))] for s in(-1,1)]; P=lambda q:(q[0],q[1],kz(*q)+up)
    for k in range(n-1):
        for f0,f1 in((0,.33),(.33,.67),(.67,1)):
            m=lambda j,f:(e[0][j][0]*(1-f)+e[1][j][0]*f,ys[j]); a,b,c,d=P(m(k,f0)),P(m(k,f1)),P(m(k+1,f1)),P(m(k+1,f0)); uv=lambda q:(q[0]/9.,-q[1]/9.); face([a,b,c,d],[uv(q) for q in(a,b,c,d)],mat,col)
def kdead(x,y,s=1.):
    z=kz(x,y)-.1; a0=R.uniform(0,6.28); t=(.80,.76,.80); L=R.uniform(-.4,.4,2); q=lambda k:V(x+L[0]*k*k*s,y+L[1]*k*k*s,z+3.6*s*k); pipe([q(k) for k in(0,.3,.6,.85,1)],[.30*s,.21*s,.16*s,.09*s,.02],'bark',6,t); kpost(.5*s,x,y)
    for i in range(7):
        k=.42+.08*i; a=a0+i*2.4; p=q(k); l=(1.6-.9*k)*s; d=V(cos(a),sin(a),.75); e=p+d*l; pipe([p,p+d*l*.5+V(0,0,-.10),e],[.10*s,.06*s,.015],'bark',4,t); g=nz(d+V(sin(a)*.8,-cos(a)*.8,.2)); pipe([p+d*l*.55,p+d*l*.55+g*l*.5],[.05*s,.01],'bark',3,t)
with at(*TOWN,1.35,38.3-90,KS):
  with at(0,-18,0):
    G=10.
    for s in(-1,1): ktower(s*4.1,G,2.0,9.2,0,s>0,0 if s>0 else 1.6)
    box((0,G+.5,7.0),(4.6,2.6,5.2),'stone',CX); [box((x,G-.9,9.9),(.62,.40,.7),'stone',CX) for x in(-1.6,-.5,1.7)]; box((0,G-.85,9.45),(4.6,.3,.25),'stone',CD)
    for s in(-1,1): box((s*1.95,G+.2,1.7),(.9,2.0,5.4),'stone',(.92,.94,1.05))
    for i in range(7): a=pi*(i+.5)/7; box((cos(a)*1.62,G-.86,3.0+sin(a)*1.35),(.62,.26,.72),'stone',(1,1.02,1.14))
    [beam((x,G-.55,3.55),(x,G-.55,4.5),.09,mat='iron') for x in(-1.2,-.72,-.24,.24,.72,1.2)]
    # a look inside: the red carpet, the stairs and the tall windows behind them
    quad((-1.5,G-.2,.06),(1.5,G-.2,.06),(1.5,G+5,.06),(-1.5,G+5,.06),'stone',(.40,.40,.48)); quad((-.9,G-.2,.10),(.9,G-.2,.10),(.9,G+3,.10),(-.9,G+3,.10),'cloth',(.62,.13,.18)); quad((-.9,G+3,.10),(.9,G+3,.10),(.9,G+4.6,2.0),(-.9,G+4.6,2.0),'cloth',(.62,.13,.18))
    quad((-1.6,G+4.7,0),(1.6,G+4.7,0),(1.6,G+4.7,4.6),(-1.6,G+4.7,4.6),'stone',(.34,.35,.44)); box((0,G+4.6,3.2),(.8,.1,1.5),'glow',(.95,.80,.45)); [quad((s*1.5,G+(4.7 if s<0 else -.2),0),(s*1.5,G+(-.2 if s<0 else 4.7),0),(s*1.5,G+(-.2 if s<0 else 4.7),4.6),(s*1.5,G+(4.7 if s<0 else -.2),4.6),'stone',(.40,.40,.48)) for s in(1,-1)]
    def kleaf(w=1.5,h=3.5): box((w/2,0,h/2),(w,.16,h),'plank',(.66,.50,.44),skip=''); [box((w/2,-.09,q),(w+.02,.06,.20),'iron',(1.1,1,1),skip='') for q in(.5,1.75,3.0)]
    with at(1.54,G-.42,.04,180-38): kleaf()
    with at(-1.0,G-3.4,.14,24): box((0,0,.05),(1.5,3.5,.16),'plank',(.66,.50,.44),skip=''); [box((0,q,.15),(1.52,.20,.05),'iron',skip='') for q in(-1.2,0,1.2)]
    for s,c in((-1,(.52,.12,.16)),(1,(.56,.13,.17))):
        beam((s*4.1-.8,G-2.14,7.0),(s*4.1+.8,G-2.14,7.0),.10,mat='iron'); n=6
        for i in range(n): u0,u1=s*4.1-.7+1.4*i/n,s*4.1-.7+1.4*(i+1)/n; b=[7-3.2*(1-.40*R.random()) for _ in(0,1)]; quad((u0,G-2.20,b[0]),(u1,G-2.20,b[1]),(u1,G-2.16,7),(u0,G-2.16,7),'cloth',c)
        with at(s*2.4,G-1.6,0): lathe([(.14,0),(.08,.1),(.07,1.25),(.28,1.35),(.32,1.55),(.24,1.55),(0,1.45)],'iron',n=8); lathe([(.07,0),(.26,.18),(.15,.50),(0,.90)],'glow',(0,0,1.48),6,(.45,1.15,1.35))
    kwall((6.0,G+.4),(20,G+1.4),5.4,(4,5)); kwall((-20,G+1.4),(-6.0,G+.4),5.4,(1,2,3)); ktower(21,G+1.5,2.3,8.6,None,False,2.2); ktower(-21.4,G+1.5,2.5,9.6,None,True); kwall((23,G+3),(35,G+10),4.6,(2,3)); kwall((-35,G+10),(-23.6,G+3),4.6,(3,))
    # the back, which only shows out here on the map
    ktower(35.5,G+11,2.0,6.6,None,False,1.8); ktower(-35.5,G+11,2.1,7.4,None,True); kwall((34.5,G+13),(17,G+29),4.6,(4,5,9)); kwall((-17,G+29),(-34.5,G+13),4.6,(3,8)); ktower(16,G+30,2.2,7.6,None,True); ktower(-16,G+30,2.2,8.2,None,False,2.4); kwall((14,G+30.5),(-14,G+30.5),4.6,(6,7))
    box((0,30,8),(20,14,17),'stone',CX); solid(20,14,0,30); [box((x,y,17),(1.2,.6,1.2),'stone',CX) for x in np.arange(-9,9.1,2.2) for y in(22.95,37.05) if abs(x-4)>2 or y>30]; ktower(-11,23.5,3.0,21,0,True); ktower(11,23.5,2.8,15,0,False,3.4); ktower(3.5,30,3.2,27,0,True); ktower(-10,36.5,2.4,14,0,False,2.); ktower(10.4,36.5,2.4,17,0,True); box((0,33,17.6),(14,8,3),'stone',CX)
    for x,y,r_ in[(x,23.0,0) for x in(-6,-2,2,6)]+[(x,37.0,180) for x in(-6,-2,2,6)]+[(-10.0,y,-90) for y in(28,32)]+[(10.0,y,90) for y in(28,32)]:
        for z in(7.5,12.5):
            with at(x,y,z-1.45,r_): gwin(1.25,2.9,2 if (x,y,z)==(2,23.0,12.5) else int((x,z) in((-6,7.5),(6,12.5),(10.0,7.5))),d=.24)
    # the way up: bare earth, then cobbles, stone posts on both sides, bare trees, rubble, flowers
    kstrip(-37,G-.4,4.7,'dirt',.10,(1,1,1),64); kstrip(-33,G-.4,2.6,'cobble',.20,(.94,.96,1.08),60)
    for s in(-1,1):
        for y in(-30,-22,-13,-5):
            with at(s*3.7,y,kz(s*3.7,y),R.uniform(-8,8)): box((0,0,.45),(1.0,1.0,1.7),'stone',CX); box((0,0,1.36),(1.24,1.24,.22),'stone',CD); kpost(.7); (lathe([(.34,0),(.48,.28),(.40,.7),(0,.88)],'stone',(0,0,1.47),8,CX) if y in(-5,-22) else rock(1.1,.4,0,.4,'stone',False,False))
    for x,y,s in((-7,-3,1.5),(8.4,-6,1.7),(-11,-12,1.8),(13.5,2,1.5),(-14,4,1.5),(7.6,-17,1.5),(-8,-20,1.5),(16,-14,1.7),(-17,-9,1.5),(24,3,1.6),(-27,4,1.7),(9,-28,1.5),(-10,-30,1.6),(32,6,1.4),(-38,14,1.5),(40,24,1.6),(-30,34,1.6),(28,40,1.5)): kdead(x,y,s)
    for _ in range(90):
        x,y=R.uniform(-34,34),R.uniform(-26,8)
        if abs(x)>4.6 and (abs(x)<24 or y<2): rock(x,y,kz(x,y)-.05,R.uniform(.25,.8),'stone' if R.random()<.75 else 'rock',False,False)
    for _ in range(620):
        x,y=R.uniform(-38,38),R.uniform(-32,8)
        if abs(x)<5.2 or y>G-4-.4*max(0,abs(x)-20)+3 and abs(x)<22: continue
        z=kz(x,y); h=R.uniform(.7,1.3)
        if roads(*kw(x,y))<1.7: continue
        for a in(0,1.57): a+=x; c_,s_=cos(a)*h*.8,sin(a)*h*.8; face([(x-c_,y-s_,z-.05),(x+c_,y+s_,z-.05),(x+c_,y+s_,z+h),(x-c_,y-s_,z+h)],[(0,1),(1,1),(1,0),(0,0)],'tuft',tv((.86,.92,.60),.15))
        if R.random()<.45: [lathe([(.17,0),(.0,.10)],'plaster',(x+R.uniform(-.6,.6),y+R.uniform(-.6,.6),z+h*R.uniform(.55,.95)),5,(1.5,1.5,1.35)) for _ in range(3)]
    with at(10.5,-1.5,kz(10.5,-1.5),200,1.25): box((0,0,.55),(2.4,1.2,.14),'plank',(.7,.55,.45),skip=''); [lathe([(.62,-.06),(.62,.06),(.46,.06),(.46,-.06),(.62,-.06)],'beam',(x,q,.45),12,ax='y') for x,q in((-.7,.72),(.8,-.72))]; [box((0,q,.85),(2.4,.08,.42),'plank',(.6,.46,.38),skip='') for q in(-.58,.58)]; beam((1.2,.3,.5),(3.0,.4,.05),.10)
ktp=kw(-27,-56); print('watchtower',ktp,min(float(line(V(ktp[0]),V(ktp[1]),P)[0]) for P in(ROAD,ROAD2,ROAD3)))
with at(*TOWN,1.35,38.3-90,KS):
  with at(0,-18,0): ktower(-27,-56,2.5,9.5,None,False,2.6); [rock(-27+R.uniform(-5,5),-56+R.uniform(-5,5),kz(-27,-56)-.1,R.uniform(.4,.9),'stone',False,False) for _ in range(10)]
# --- the old tower on the western cape, seen from far
with at(*TOWER,1.3): lathe([(1.9,-.3),(1.7,.35),(1.25,.4),(1.05,3.2),(1.25,3.35),(1.25,3.8),(1.0,3.8),(1.0,3.3)],'stone',n=12,smooth=False,tint=(.86,.88,.98)); box((.5,-.9,3.9),(.5,.4,.5),'stone',(.86,.88,.98)); [box((cos(a)*1.12,sin(a)*1.12,z),(.2,.2,.34),'glow',(.4,1.2,1.2),rz=np.degrees(a)) for a,z in((-1.6,1.1),(-1.0,2.2),(.6,1.6),(3.4,2.3))]; post(1.95); [rock(cos(a)*2.6,sin(a)*2.6,0,.35) for a in(-.5,1.2,2.9)]
# --- the way up the mountain: two stones and a signpost
gx,gy=16.6,31.5
for q in(-1,1): box((gx+q*1.05,gy,F0(gx+q*1.05,gy)+.55),(.34,.34,1.3),'stone',(.86,.88,.98)); rock(gx+q*1.7,gy+.3,F0(gx+q*1.7,gy)-.05,.5,'rock',False); post(.25,gx+q*1.05,gy)
with at(gx-1.7,gy-1.3,F0(gx-1.7,gy-1.3),-14): box((0,0,.45),(.09,.09,1.1),'beam'); box((0,-.06,.84),(.72,.06,.36),'plank'); post(.15)
# --- a town in the desert: flat clay houses round a pool, a low wall, palms
CL=[(1.22,1.02,.80),(1.16,.93,.72),(1.30,1.14,.94),(1.10,.86,.68)]; WOOD=(.92,.70,.52); BLUE=(.34,.78,1.02); DOORS_=[(.40,.78,1.0),(1.0,.46,.34),(.46,.86,.66),(1.05,.80,.36)]
def rect(w,d,z0,z1,c,w1=None,d1=None,mat='plaster'):      # four walls that share their corners, nothing sticks into anything. w1, d1: size at the top
    w1=w if w1 is None else w1; d1=d if d1 is None else d1; a=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]; b=[(-w1/2,-d1/2),(w1/2,-d1/2),(w1/2,d1/2),(-w1/2,d1/2)]
    for k in range(4): m=(k+1)%4; quad((*a[k],z0),(*a[m],z0),(*b[m],z1),(*b[k],z1),mat,c)
def flat_(w,d,W,D,z,c,mat='plaster',down=False):      # a flat frame between two rectangles, mitred at the corners
    a=[(-W/2,-D/2),(W/2,-D/2),(W/2,D/2),(-W/2,D/2)]; b=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
    for k in range(4): m=(k+1)%4; q=[(*a[k],z),(*a[m],z),(*b[m],z),(*b[k],z)]; quad(*(q[::-1] if down else q),mat,c)
def band(w,d,z0,z1,o,c,mat='plaster'): flat_(w,d,w+2*o,d+2*o,z0,c,mat,True); rect(w+2*o,d+2*o,z0,z1,c,mat=mat); flat_(w,d,w+2*o,d+2*o,z1,c,mat)
def mass(w,d,h,c,blue=False,foot=True):      # a clay house: a darker foot, walls that lean in a little, a rounded rim round the roof
    dk=tuple(.80*q for q in c); lt=tuple(1.08*q for q in c); W,D=w-.07,d-.07; t=.11; r=.17
    z0=.13 if foot else 0; at_=lambda z:(w-.07*(z-z0)/(h-z0),d-.07*(z-z0)/(h-z0)); b0,b1=h-.10,h-.02
    if foot: rect(w+.07,d+.07,-.15,.13,dk,w,d)
    rect(w,d,z0,b0,c,*at_(b0)); rect(*at_(b0),b0,b1,BLUE if blue else lt,*at_(b1)); rect(*at_(b1),b1,h+r,c,W,D); flat_(W-2*t,D-2*t,W,D,h+r,lt)
    a=[(-W/2+t,-D/2+t),(W/2-t,-D/2+t),(W/2-t,D/2-t),(-W/2+t,D/2-t)]
    for k in range(4): m=(k+1)%4; quad((*a[m],h+.02),(*a[k],h+.02),(*a[k],h+r),(*a[m],h+r),'plaster',dk)
    quad(*[(*q,h+.02) for q in a],'plaster',tuple(.90*q for q in c))
def win(x,y,z,c,s=1.,sh=True):      # on a wall that faces -y: a dark frame, a warm pane set into it, two shutters
    box((x,y-.006,z),(.17*s,.045,.24*s),'plank',(.40,.27,.22),skip=''); box((x,y-.020,z),(.115*s,.040,.185*s),'glow',(.95,.62,.26),skip='')
    box((x,y-.028,z+.135*s),(.25*s,.075,.036),'beam',WOOD,skip=''); box((x,y-.026,z-.130*s),(.21*s,.07,.028),'plaster',(1.3,1.15,.95),skip='')
    if sh: [box((x+k*.128*s,y-.022,z),(.070*s,.022,.235*s),'plank',c,skip='',rot=True) for k in(-1,1)]
def door_(x,y,c,s=1.):
    n=8; pts=[(x-.20*s,y-.012,-.02),(x-.20*s,y-.012,.40*s)]+[(x-.20*s*cos(pi*k/n),y-.012,.40*s+.20*s*sin(pi*k/n)) for k in range(1,n)]+[(x+.20*s,y-.012,.40*s),(x+.20*s,y-.012,-.02)]
    face([(q[0],y-.012,q[2]) for q in pts][::-1][::-1],[(q[0]*1.2,-q[2]*1.2) for q in pts],'plank',c) if False else [quad((x-.20*s,y-.014,-.02),(x,y-.014,-.02),(x,y-.014,.42*s),(x-.20*s,y-.014,.42*s),'plank',c,rot=True),quad((x,y-.014,-.02),(x+.20*s,y-.014,-.02),(x+.20*s,y-.014,.42*s),(x,y-.014,.42*s),'plank',tuple(.9*q for q in c),rot=True)]
    for k in range(n): a0,a1=pi*k/n,pi*(k+1)/n; o=(x,y-.014,.42*s); face([o,(x+.20*s*cos(a0),y-.014,.42*s+.20*s*sin(a0)),(x+.20*s*cos(a1),y-.014,.42*s+.20*s*sin(a1))],[(0,0),(.1,.05),(.1,.1)],'plank',tuple(.82*q for q in c))
    pipe(pts,.034*s,'plaster',6,(1.38,1.24,1.02)); box((x,y-.10,.0),(.52*s,.20,.09),'stone',(1.15,1.02,.86)); lathe([(.012,-.01),(.020,0),(0,.012)],'brass',(x+.035*s,y-.020,.30*s),6,ax='y')
def awning(x,y,z,w,c,l=.62):
    n=6
    for k in range(n):
        x0,x1=x-w/2+w*k/n,x-w/2+w*(k+1)/n; t=c if k%2 else (1.35,1.28,1.12); a,b,e,f=(x0,y-l,z-.20),(x1,y-l,z-.20),(x1,y,z),(x0,y,z); dn=lambda q,k=.035:(q[0],q[1]+.010,q[2]-k); quad(a,b,e,f,'cloth',t); quad(dn(f),dn(e),dn(b),dn(a),'cloth',tuple(.8*q for q in t)); quad((x0,y-l-.004,z-.29),(x1,y-l-.004,z-.29),(x1,y-l-.004,z-.20),(x0,y-l-.004,z-.20),'cloth',t)
    for k in(-1,1): pipe([(x+k*(w/2-.04),y-l+.03,-.05),(x+k*(w/2-.04),y-l+.03,z-.20)],.022,'beam',5,WOOD)
def dome_(x,y,z,r):
    pf=[(r*1.04,0),(r*1.04,.11),(r*.99,.13),(r*.99,.22),(r*1.02,.24),(r*1.0,r*.42+.16),(r*.90,r*.70+.16),(r*.70,r*.96+.16),(r*.42,r*1.15+.16),(r*.16,r*1.26+.16),(0,r*1.31+.16)]; lathe(pf[:3],'plaster',(x,y,z),24,(1.34,1.18,.96)); lathe(pf[2:5],'plaster',(x,y,z),24,(.26,.52,.84)); lathe(pf[4:],'plaster',(x,y,z),24,(.44,.90,1.08))
    for k in range(8): a=k*pi/4+.2; pipe([(x+q*1.006*cos(a),y+q*1.006*sin(a),z+h_+.004) for q,h_ in pf[4:-1]],.016,'plaster',4,(1.35,1.20,.94))
    lathe([(.035,0),(.065,.03),(.022,.07),(.05,.13),(.015,.18),(0,.34)],'brass',(x,y,z+r*1.31+.15),8,(1.2,1.0,.7))
def pot(x,y,z=0,s=1.,c=(1.05,.62,.42)): lathe([(.05*s,0),(.10*s,.06*s),(.115*s,.13*s),(.07*s,.21*s),(.085*s,.235*s)],'plaster',(x,y,z),9,c)
def clay(x,y,w,d,h,rz=0,up=0,dome=False,awn=None,steps=False):
    c=tv(CL[R.integers(4)],.04); dc=DOORS_[R.integers(4)]; F=-d/2+.018
    with at(x,y,0,rz):
        mass(w,d,h,c,dome); door_(-.02*w,-d/2+.004,dc,1.12); [win(q*w*.31,F,h*.56,dc) for q in(-1,1)]
        for a in(90,-90):
            with at(0,0,0,a): win(R.uniform(-.2,.2)*d,-w/2+.018,h*.60,dc,.9)
        with at(0,0,0,180): win(-.22*w,F,h*.6,dc,.9,False)
        [pipe([(q,-d/2+.10,h-.155),(q,-d/2-.10,h-.155)],.030,'beam',6,WOOD) for q in np.linspace(-w/2+.22,w/2-.22,max(4,int(w/.30)))]
        [pipe([(q,-d/2-.098,h-.155),(q,-d/2-.102,h-.155)],[.030,.001],'beam',6,WOOD) for q in np.linspace(-w/2+.22,w/2-.22,max(4,int(w/.30)))]
        if awn: awning(awn[0]*w,-d/2-.0,h*.80,awn[1],awn[2])
        if up:
            with at(-w*.15,d*.10,h+.02): mass(w*.54,d*.56,up,c,True,False); win(0,-d*.28+.016,up*.52,dc,.95); [pipe([(q,-d*.28+.08,up-.13),(q,-d*.28-.07,up-.13)],.022,'beam',5,WOOD) for q in(-w*.17,0,w*.17)]
            pot(w*.30,-d*.22,h+.02,.9); quad((w*.16,.02,h+.027),(w*.40,.02,h+.027),(w*.40,d*.30,h+.027),(w*.16,d*.30,h+.027),'cloth',(.95,.34,.26))
        if dome: dome_(0,0,h+.02,.36*min(w,d))
        if steps: [box((-w/2-.14,d/2-.14-k*.17,(h+.02-k*h/7)/2),(.27,.17,h+.02-k*h/7),'plaster',tuple(1.04*q for q in c)) for k in range(min(7,int(d/.17)))]
        pot(w*.40,-d/2-.17); pot(w*.40-.20,-d/2-.14,0,.72,(.62,.80,.90)); solid(w,d)
def minaret(x,y):
    c=(1.28,1.10,.88)
    with at(x,y,0,20):
        mass(.92,.92,2.5,c,True); [win(0,-.46+.025,z,BLUE,.9) for z in(1.0,1.85)]
        with at(0,0,0,90): win(0,-.46+.025,1.5,BLUE,.9)
        with at(0,0,2.52): [pipe([(a*.24,b*.24,0),(a*.24,b*.24,.55)],.045,'plaster',7,c) for a in(-1,1) for b in(-1,1)]; band(.52,.52,.55,.64,.06,(1.36,1.2,.98)); quad((-.26,-.26,.55),(-.26,.26,.55),(.26,.26,.55),(.26,-.26,.55),'plaster',c); lathe([(.10,.12),(.13,.16),(.10,.32),(.03,.40)],'brass',n=10,tint=(1.1,.9,.55)); dome_(0,0,.64,.27)
        solid(.95,.95)
def arc_wall(a,b,rx,ry,h=.62,t=.20):      # one bent wall, not a row of boxes; low teeth on top
    c=(1.18,.97,.76); lt=(1.30,1.12,.90); n=max(4,int((b-a)/.10)); P=lambda u,k,z:((rx+k)*cos(u),(ry+k)*sin(u),z)
    for i in range(n):
        u,v=a+(b-a)*i/n,a+(b-a)*(i+1)/n; hh=h+(.15 if i%2==0 else 0); o,q=t/2,-t/2
        quad(P(u,o+.03,-.3),P(v,o+.03,-.3),P(v,o,hh),P(u,o,hh),'plaster',c); quad(P(v,q-.03,-.3),P(u,q-.03,-.3),P(u,q,hh),P(v,q,hh),'plaster',c); quad(P(u,o,hh),P(v,o,hh),P(v,q,hh),P(u,q,hh),'plaster',lt)
        for w_,s_ in((u,-1),(v,1)):
            e=[P(w_,q,h),P(w_,o,h),P(w_,o,h+.15),P(w_,q,h+.15)]
            if i%2==0: quad(*(e if s_>0 else [e[1],e[0],e[3],e[2]])[::-1],'plaster',c)
    for u in np.arange(a,b+.01,.115): post(.36,rx*cos(u),ry*sin(u))
    for u in(a,b):
        with at(rx*cos(u),ry*sin(u),0,degrees_(np.arctan2(ry*sin(u),rx*cos(u)))): mass(.52,.52,.98,(1.22,1.02,.80))
        post(.42,rx*cos(u),ry*sin(u))
def palm_(x,y,z,s=1.):
    a=R.uniform(0,6.28); l=R.uniform(.12,.40)*s; q=lambda t:V(x+cos(a)*l*t*t,y+sin(a)*l*t*t,z-.1+1.5*s*t); T_=np.linspace(0,1,9); pipe([q(t) for t in T_],[(.085-.045*t+(.010 if k%2 else 0))*s for k,t in enumerate(T_)],'bark',7,(1.25,1.1,.95)); c=q(1)+V(0,0,.02*s)
    for i in range(11):      # fronds that rise, bend over and hang, folded along the middle
        b=2*pi*i/11+R.uniform(-.16,.16); o=V(cos(b),sin(b),0); w=V(-sin(b),cos(b),0); L=s*R.uniform(.80,1.0); up=.30 if i%2 else .14; sp=lambda t:c+o*L*(t-.10*t*t)+V(0,0,s*(up*2.2*t-(up*2.2+.52)*t*t)); wd=[.03,.13,.17,.15,.10,.012]; t_=tv((.62,.98,.40),.14); tt=np.linspace(0,1,6)
        for k in range(5):
            m0,m1=sp(tt[k]),sp(tt[k+1]); dz=V(0,0,-.35)
            for g_ in(-1,1):
                e0,e1=m0+(w*g_+dz)*wd[k]*s,m1+(w*g_+dz)*wd[k+1]*s; f=[m0,m1,e1,e0] if g_<0 else [m0,e0,e1,m1]; uv=[(0,tt[k]*.6),(0,tt[k+1]*.6),(.14,tt[k+1]*.6),(.14,tt[k]*.6)] if g_<0 else [(0,tt[k]*.6),(.14,tt[k]*.6),(.14,tt[k+1]*.6),(0,tt[k+1]*.6)]; n_=[tuple(nz(o*.35+V(0,0,1)))]*4
                for f_ in(1,-1): face(f[::f_],uv[::f_],'leaf',t_,('n',n_,c,1),True)
    for k in range(4): b=k*1.6+a; lathe([(.0,-.05*s),(.045*s,0),(0,.05*s)],'plaster',(c[0]+cos(b)*.075*s,c[1]+sin(b)*.075*s,c[2]-.08*s),6,(.80,.42,.20))
    post(.14*s,x,y)
with at(*OASIS,1.35):
    RD,TE,YL=(1.0,.34,.28),(.30,.74,.82),(1.12,.74,.26)
    clay(-3.1,2.5,2.0,1.7,1.15,20,.72,steps=True); clay(-.3,3.7,2.2,1.6,1.3,2,0,True); clay(2.7,2.9,1.8,1.7,1.1,-24,.66,awn=(.0,1.1,TE)); clay(3.9,.2,1.6,2.0,1.25,-80,awn=(.0,1.0,RD)); clay(-4.1,-.3,1.6,1.9,1.0,78,awn=(.0,1.1,YL)); clay(3.0,-2.5,1.7,1.5,1.05,-140,.6); clay(-2.9,-2.9,1.8,1.5,1.2,130,0,True); minaret(1.15,2.05)
    lathe([(2.35,.012),(0,.016)],'stone',(0,-.3,0),28,(1.30,1.14,.90)); lathe([(1.34,.0),(1.34,.15),(1.30,.18),(1.14,.18),(1.10,.15),(1.10,.04)],'stone',(0,-.3,0),28,(1.30,1.18,1.0)); lathe([(1.105,.150),(1.105,.105)][::-1],'plaster',(0,-.3,0),28,(.30,.66,.94)); lathe([(1.12,.10),(0,.10)],'glow',(0,-.3,0),28,(.10,.42,.56)); post(1.36,0,-.3)
    lathe([(.20,.06),(.17,.22),(.09,.28),(.07,.46),(.24,.52),(.27,.58),(.05,.56)],'stone',(0,-.3,0),14,(1.34,1.22,1.02)); lathe([(.24,.565),(0,.57)],'glow',(0,-.3,0),14,(.16,.52,.64))
    [palm_(x,y,0,s) for x,y,s in((-1.5,.6,1.),(1.6,-.9,1.15),(-1.3,-1.4,.9),(5.2,2.0,1.1),(-5.4,1.6,1.0),(-4.6,-2.6,1.2),(4.8,-3.4,.95),(1.2,5.4,1.05))]
    for a,b in((2.0,3.1),(3.5,4.3),(5.1,6.1),(.0,1.2)): arc_wall(a,b,6.6,6.2)
[palm_(x,y,F0(x,y),R.uniform(.8,1.1)) for x,y in((38,-28),(40,-41),(54,-28),(57,-31))]
def cactus_(x,y,s,o):      # ribbed, with two arms, sitting in a little heap of sand
    z=F0(x,y)-.05; c=(.46,.86,.38); u=(cos(o),sin(o))
    lathe([(.11*s,0),(.145*s,.30*s),(.14*s,.95*s),(.09*s,1.20*s),(0,1.28*s)],'pine',(x,y,z),10,c)
    for q,h in((1,.42),(-1,.62)): pipe([(x,y,z+h*s),(x+q*u[0]*.30*s,y+q*u[1]*.30*s,z+(h+.02)*s),(x+q*u[0]*.36*s,y+q*u[1]*.36*s,z+(h+.17)*s),(x+q*u[0]*.36*s,y+q*u[1]*.36*s,z+(h+.50)*s)],[.075*s,.085*s,.085*s,.05*s],'pine',7,c)
    blob((x,y,z+1.30*s),(.06*s,.06*s,.05*s),'bloom',1,.1,(1.5,.42,.62)); [rock(x+cos(a)*.3*s,y+sin(a)*.3*s,F0(x,y)-.04,.09,'rock',False) for a in(o+1,o+3.2)]
[cactus_(x,y,R.uniform(.85,1.2),R.uniform(0,3.1)) for x,y in((45,-8),(49,-14),(56,-10),(66,-14),(72,-18),(38,-18),(54,-20),(68,-30),(72,-26))]
# the funnel has its own fine mesh of the same sand; the wide ground dips away under it. A dark mouth in the middle
_r=[.42,.7,1.05,1.5,2.0,2.6,3.2,3.8,4.4,5.0,5.6,6.2]; _p=lambda r,k:(PIT[0]+r*cos(k*pi/24),PIT[1]+r*sin(k*pi/24),F0(PIT[0]+r*cos(k*pi/24),PIT[1]+r*sin(k*pi/24))+.02)
for r0,r1 in zip(_r,_r[1:]):
    for k in range(48): q=[_p(r0,k),_p(r1,k),_p(r1,k+1),_p(r0,k+1)]; face(q,[(a[0],-a[1]) for a in q],'ground',(1,1,1),'ground',True)
for k in range(24): c=(PIT[0],PIT[1],F0(*PIT)-.30); tri(c,_p(.46,2*k),_p(.46,2*k+2),'rock',(.10,.07,.05))
for a in np.arange(0,6.2,.62): rock(PIT[0]+cos(a)*6.1,PIT[1]+sin(a)*6.1,F0(PIT[0]+cos(a)*6.1,PIT[1]+sin(a)*6.1)-.08,R.uniform(.10,.26),'rock',False)
for x,y,q in((59.0,-32.8,30),(65.8,-33.6,-50)): pipe([(x,y,F0(x,y)-.1),(x+.1,y,F0(x,y)+.45),(x+.35,y+.05,F0(x,y)+.72),(x+.62,y+.1,F0(x,y)+.60)],[.07,.06,.045,.01],'plaster',5,(1.3,1.24,1.1))
# --- along the mountain path: what stands along the real one
TP=lambda t,s,o:(float(px(t))+s*(float(wd(t))+o),float(wy(t))); tp=[]
for _ in range(4000):
    t=R.uniform(3,108); s=R.choice([-1,1]); o=.12+abs(R.normal(0,1.5)); x,y=TP(t,s,o); z=F0(x,y)
    if o>4.2 or s<0 and 40<t<82 and o<1.3 or t>97 and o<.9 or t<8 and o<.7 or z>BASE(t)+3.4 or any((x-a)**2+(y-b)**2<.62**2 for a,b in tp): continue
    tp.append((x,y)); (broad if t<46 and R.random()<.62 else lambda *q:fir(*q,False))(x,y,z-.06,R.uniform(.50,.85))
    if len(tp)>120: break
for t,s,o in((12,1,-.10),(20,-1,-.10),(30.5,1,-.25),(38,-1,-.25),(50,1,-.10),(59.5,1,-.25),(66,-1,-.3),(80,-1,-.1),(91,1,-.35)):
    x,y=TP(t,s,o); z=F0(x,y); c=tv((.86,1.10,.74),.1); [blob((x+cos(a)*.13,y+sin(a)*.13,z+.13),(.17,.17,.16),'leaf',1,.24,c) for a in(0,2.1,4.2)]; blob((x,y,z+.25),(.18,.18,.16),'leaf',1,.24,c); [blob((x+cos(a)*.24,y+sin(a)*.24,z+.14+.05*(i%3)),(.03,.03,.03),'bloom',1,.05,[(1.2,.42,.46),(1.2,1.0,.55),(.85,.62,1.2)][i%3]) for i,a in enumerate(np.arange(0,6.2,1.04))]
for t in np.arange(6,100,2.6):
    for s in(-1,1):
        if R.random()<.6 and not(s<0 and 41<t<80): x,y=TP(t,s,R.uniform(.05,.35)); rock(x,y,F0(x,y)-.04,R.uniform(.09,.26),'rock',False,False)
q_=[TP(t,-1,-.02) for t in np.arange(43,79,3.2)]; [box((x,y,F0(x,y)+.14),(.05,.05,.40),'beam') for x,y in q_]
for h_ in(.29,.19): pipe([(x,y,F0(x,y)+h_) for x,y in q_],.012,'hay',3)
dx,dy=float(px(94)),float(wy(CT))-.10; dz=F0(dx,dy-.5)      # the cliff with the stone door
with at(dx,dy,dz-.03,0,.42):
    for s in(-1,1):
        box((s*1.45,.55,1.7),(.75,1.5,3.8),'stone',(.80,.84,.86),rz=s*2); box((s*2.6,1.0,1.8),(1.7,1.6,4.2),'rock',(.95,.95,.98),rz=s*-6)
        for a in((3.9,.7,0,1.5),(2.2,-.35,0,.55),(5.8,1.0,-.1,1.9),(1.7,2.0,4.6,1.7),(3.0,2.0,4.6,1.8)): rock(s*a[0],*a[1:],'rock',False,False)
    box((0,.6,3.55),(3.9,1.6,.85),'stone',(.80,.84,.86)); box((0,1.0,4.6),(6.8,1.8,1.5),'rock',(.95,.95,.98)); [rock(*q,'rock',False,False) for q in((-1.6,.6,4.5,1.2),(1.5,.7,4.4,1.3),(0,.9,5.0,1.4))]
    box((0,.22,1.6),(2.16,.36,3.24),'rock',(.80,.81,.86)); box((0,.02,1.7),(1.7,.08,2.5),'stone',(.70,.74,.76)); [blob((R.uniform(-1.05,1.05),-.05,R.uniform(1.4,3.3)),(.16,.08,.18),'leaf',1,.3,tv((.7,.95,.6),.12)) for _ in range(26)]
SUN=(-.55,-.42,.60); sy=min(y for y in np.arange(-70,-30,.25) if F0(-16,y)>.45); print('start',sy); g=lambda x,y:[x,round(F0(x,y),2),round(-float(y),2)]
def bl(X,Y): return (H(X,Y)<-.10)|(H(X,Y)>5.0)|(slope(X,Y)>1.25)|((tu(Y)>5)&(tu(Y)<CT+20)&(np.abs(X-px(tu(Y)))<9))
finish('map',dict(sun=SUN,sun_k=4.3,sun_c=(1,.92,.80),soft=1.,sky=(.50,.66,1.0),sky_k=1.0,exp=2.7,vk=1.7,block=bl,extra=dict(mask=mask(EXT,1400,ground),ext=[EXT[0],-EXT[3],EXT[2],-EXT[1]],start=g(-16.,sy+1.2),town=g(*TOWN),bridge=g(bx,by),tower=g(*TOWER),oasis=g(OASIS[0],OASIS[1]-6.8),pit=g(PIT[0],PIT[1]),up=g(16.6,31.5))),ext=(-104,-84,104,84),cell=.4,samples=28,ground=(1660,1334),floor=H)
