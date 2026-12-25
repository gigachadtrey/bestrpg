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
    f=np.maximum(np.maximum(flat(TOWN,10.5),flat(OASIS,7.5)),np.maximum(flat(CRYS,4),flat(TOWER,4.5))); z=z*(1-f)+1.35*f; pr=np.hypot(X-PIT[0],Y-PIT[1])+(n-.5)*.7; pk=ss(6.5,4.6,pr); z=z*(1-pk)+1.55*pk+.45*np.exp(-((pr-3.7)/.75)**2)-1.25*ss(3.4,.6,pr); rv=line(X,Y,RIVER)+(fbm(X,Y,.16)-.5)*2.0; w=1.5+.03*np.maximum(0,14-Y); lake=np.hypot((X+31)/9.5,(Y-17)/6.5)+(n-.5)*.5
    cut=np.maximum(ss(w+2.4,w-.4,rv),ss(1.32,.92,lake))*ss(-3,2,c); return z*(1-cut)-1.05*cut
def slope(X,Y,e=.7): return np.hypot((H(X+e,Y)-H(X-e,Y))/(2*e),(H(X,Y+e)-H(X,Y-e))/(2*e))
def ground(X,Y):
    z=H(X,Y); c=coast(X,Y); n=fbm(X,Y,.5)-.5; st=slope(X,Y); rd=np.minimum.reduce([line(X,Y,P) for P in(ROAD,ROAD2,ROAD3,ROAD4,ROAD5,ROAD6)])+n*.7; sand=np.maximum.reduce([ss(.46+n*.16,.26,z),ss(34+n*7,41+n*7,X)*ss(13+n*6,5+n*6,Y)*ss(3.6,2.4,z),ss(1.0,.55,rd)*.95])
    pit_=ss(7.6,6.0,np.hypot(X-PIT[0],Y-PIT[1])); sand=np.maximum(sand,pit_); rock=np.maximum(ss(.75,1.15,st+n*.4),ss(3.6,6.2,z+n*2))*(1-pit_); snow=ss(7.2,9.6,z+n*3.2)*ss(1.9,1.1,st+n*.3); return sand*(1-rock),rock,snow
F0=lambda x,y:float(H(x,y))
terrain(EXT,1.25,H)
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
    w=float(fbm(x,y,.045)); north=y>30+8*w; desert=x>31 and y<14; k=ss(.50,.60,w) if not north else ss(.36,.50,w); k=k*.95+.012
    if desert or R.random()>k or float(slope(x,y))>.95 or any(np.hypot(x-p[0],y-p[1])<r for p,r in((TOWN,9),(CRYS,6),(TOWER,5),((-16,-52),7.5))): continue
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
with at(*TOWN,1.35,38.3,1.12):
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
# --- the old tower on the western cape, and the crystal in the desert
with at(*TOWER,1.3): lathe([(1.9,-.3),(1.7,.35),(1.25,.4),(1.05,3.2),(1.25,3.35),(1.25,3.8),(1.0,3.8),(1.0,3.3)],'stone',n=12,smooth=False,tint=(.86,.88,.98)); box((.5,-.9,3.9),(.5,.4,.5),'stone',(.86,.88,.98)); [box((cos(a)*1.12,sin(a)*1.12,z),(.2,.2,.34),'glow',(.4,1.2,1.2),rz=np.degrees(a)) for a,z in((-1.6,1.1),(-1.0,2.2),(.6,1.6),(3.4,2.3))]; post(1.95); [rock(cos(a)*2.6,sin(a)*2.6,0,.35) for a in(-.5,1.2,2.9)]
with at(*CRYS,1.0):
    for x,y,h,r,l in((0,0,5.2,.85,(.5,.2)),(1.1,.3,2.9,.50,(1.0,.3)),(-.9,.5,2.4,.45,(-.9,.4)),(.2,-1.0,1.7,.36,(.2,-.8)),(-.6,-.8,1.1,.26,(-.5,-.4))): 
        n=6; a=[2*pi*i/n for i in range(n)]; P=lambda t,r_:V(x+l[0]*t,y+l[1]*t,h*t-.4); b=[P(0,0)+V(cos(q)*r*.7,sin(q)*r*.7,0) for q in a]; m=[P(.72,0)+V(cos(q)*r,sin(q)*r,0) for q in a]; tp=P(1,0)
        for i in range(n): k=(i+1)%n; c=[(.30,1.0,1.05),(.40,1.2,1.2),(.24,.78,.92)][i%3]; quad(b[i],b[k],m[k],m[i],'glow',c); tri(m[i],m[k],tp,'glow',tuple(np.array(c)*1.15))
    post(1.5); [rock(cos(a)*2.3,sin(a)*2.3,0,.4) for a in(0,1.4,2.6,4.2)]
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
[lathe([(.10,0),(.12,.35),(.11,.62),(0,.74)],'pine',(x,y,F0(x,y)-.03),7,(.42,.78,.34)) for x,y in((45,-8),(49,-14),(56,-10),(66,-14),(72,-18),(38,-18),(54,-20),(68,-30),(72,-26))]
_r=[.01,.55,1.05,1.6,2.2,2.8]; _p=lambda r,k:(PIT[0]+r*cos(k*pi/12),PIT[1]+r*sin(k*pi/12),F0(PIT[0]+r*cos(k*pi/12),PIT[1]+r*sin(k*pi/12))+.07-(.35 if r<.6 else 0))
[quad(_p(r0,k),_p(r1,k),_p(r1,k+1),_p(r0,k+1),'rock',c) for (r0,r1),c in zip(zip(_r,_r[1:]),((.03,.02,.02),(.16,.11,.08),(.42,.31,.21),(.68,.54,.37),(.95,.80,.58))) for k in range(24)]
for a in np.arange(0,6.2,.62): rock(PIT[0]+cos(a)*4.6,PIT[1]+sin(a)*4.6,F0(PIT[0]+cos(a)*4.6,PIT[1]+sin(a)*4.6)-.08,R.uniform(.10,.26),'rock',False)
for x,y,q in((60.2,-35.6,30),(63.6,-36.6,-50)): pipe([(x,y,F0(x,y)-.1),(x+.1,y,F0(x,y)+.45),(x+.35,y+.05,F0(x,y)+.72),(x+.62,y+.1,F0(x,y)+.60)],[.07,.06,.045,.01],'plaster',5,(1.3,1.24,1.1))
SUN=(-.55,-.42,.60); sy=min(y for y in np.arange(-70,-30,.25) if F0(-16,y)>.45); print('start',sy); g=lambda x,y:[x,round(F0(x,y),2),round(-float(y),2)]
def bl(X,Y): return (H(X,Y)<-.10)|(H(X,Y)>5.0)|(slope(X,Y)>1.25)
finish('map',dict(sun=SUN,sun_k=4.3,sun_c=(1,.92,.80),soft=1.,sky=(.50,.66,1.0),sky_k=1.0,exp=2.7,vk=1.7,block=bl,extra=dict(mask=mask(EXT,1400,ground),ext=[EXT[0],-EXT[3],EXT[2],-EXT[1]],start=g(-16.,sy+1.2),town=g(*TOWN),bridge=g(bx,by),tower=g(*TOWER),crystal=g(*CRYS),oasis=g(OASIS[0],OASIS[1]-6.8),pit=g(PIT[0],PIT[1]),up=g(16.6,31.5))),ext=(-104,-84,104,84),cell=.4,samples=28,ground=(1660,1334),floor=H)
