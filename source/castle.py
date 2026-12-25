"""Inside the ruined castle: entrance hall with the great stair, two wings upstairs, the long way round to the king's room, and a small set for fights in the corridors.
Walls face inward only, so the camera can stand outside a room and look in. Upstairs is 4 m up; nothing upstairs lies over the hall. Blender axes: +X east, +Y north."""
from worldkit import *
C=(.80,.82,.95); DK=(.50,.52,.64); RM={}; DR=[]; PT=[]; AL=[]; FILL=float(os.environ.get('FILL','1.15'))
def room(n,x0,x1,y0,y1,z=4,h=4,floor='stone',ft=(.62,.62,.72),t=C): RM[n]=(x0,x1,y0,y1,z,h,floor,ft,t)
def door(ax,c,a,w=2.2,z=4,h=2.9): DR.append((ax,c,a,w,z,h))          # ax x: you walk through it along x, at x=c, middle y=a
room('hall',-9,9,0,24,0,9.6); room('e1',9.6,27,19.5,23.5); room('e2',23,27,0,18.9); room('lib',10,22.4,8,18.9,floor='floor',ft=(.66,.56,.56)); room('arm',10,22.4,-2,7.4); room('din',14,32,24.1,36,h=5,floor='floor',ft=(.70,.58,.56)); room('chap',19,32,36.6,49,h=6); room('gal',-16,18.4,40,46,h=5); room('king',-6,8,46.6,57,h=4.4,floor='floor',ft=(.80,.62,.56),t=(.95,.88,.90))
room('w1',-27,-9.6,19.5,23.5); room('w2',-27,-23,0,18.9); room('bed',-22.4,-10,8,18.9,floor='floor',ft=(.66,.56,.56)); room('sto',-22.4,-10,-2,7.4); room('set',-10,10,-36,-26,0,5.5); room('set2',-10,10,-52,-42,0,5.5,floor='floor',ft=(.66,.56,.56)); room('set3',-10,10,-68,-58,0,5.5); room('sec',32.6,40,28.3,31.7,t=(.66,.64,.84)); room('tow',40.6,57,19,41,h=7.6,ft=(.44,.42,.60),t=(.66,.62,.86)); door('x',32.3,30,1.9,4,3.0); door('x',40.3,30,2.4)
door('x',9.3,21.5); door('x',-9.3,21.5); door('y',19.2,14,2); door('x',22.7,13,2); door('x',22.7,3,2); door('y',7.7,16,2); door('y',19.2,25,2.4); door('y',23.8,24,2.4); door('y',36.3,26,2.2); door('x',18.7,43,2.6,4,3.3); door('y',46.3,1,1.7,4,2.7)
door('y',19.2,-14,2); door('x',-22.7,13,2); door('x',-22.7,3,2); door('y',7.7,-16,2); door('y',19.2,-25,2.4); door('y',-.3,0,2.6,0,3.3)
WL=[]; DECO=[]
def wall(p,q,z,h,holes,t):      # p to q, inside on the left hand
    p,q=V(*p),V(*q); L=np.hypot(*(q-p)); e=(q-p)/L; n=V(-e[1],e[0]); a=0.; WL.append((p,e,n,L,z,h,holes,t)); at_=lambda s,k,o=0:(*(p+e*s+n*o),k)
    def seg(a,b,k0,k1):
        if b-a>.01 and k1-k0>.01: quad(at_(b,k0),at_(a,k0),at_(a,k1),at_(b,k1),'stone',t,div=2.4,off=(a/2.0%1,0))
    def trim(a,b):
        while b-a>8: trim(a,a+7); a+=7
        if b-a>.1: beam(at_(a,z+.16,.03),at_(b,z+.16,.03),.10,.32,'stone',DK); beam(at_(a,z+h-.12,.05),at_(b,z+h-.12,.05),.16,.24,'beam',(.62,.58,.66))
    for s,w,zb,zt in sorted(holes):
        seg(a,s-w/2,z,z+h); trim(a,s-w/2); seg(s-w/2,s+w/2,z,zb); seg(s-w/2,s+w/2,zt,z+h); a=s+w/2
        for k in(-1,1): beam(at_(s+k*(w/2+.17),zb,.07),at_(s+k*(w/2+.17),zt+.1,.07),.34,.30,'stone',(1,1.0,1.08)); beam(at_(s+k*(w/2+.17),zb,.10),at_(s+k*(w/2+.17),zb+.34,.10),.44,.40,'stone',DK)
        beam(at_(s-w/2-.44,zt+.17,.08),at_(s+w/2+.44,zt+.17,.08),.34,.34,'stone',(1,1.0,1.08)); beam(at_(s,zt-.06,.12),at_(s,zt+.42,.12),.34,.38,'stone',DK)
    seg(a,L,z,z+h); trim(a,L)
for n,(x0,x1,y0,y1,z,h,fm,ft,t) in RM.items():
    if n!='hall': quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),fm,ft,div=2.4)
    hx=lambda X:[(a,w,zb,zb+hh) for ax,c,a,w,zb,hh in DR if ax=='x' and abs(c-X)<.45 and y0<a<y1]; hy=lambda Y:[(a,w,zb,zb+hh) for ax,c,a,w,zb,hh in DR if ax=='y' and abs(c-Y)<.45 and x0<a<x1]
    if n in('set','set2','set3'): wall((x1,y1),(x0,y1),z,h,[],t); wall((x0,y1),(x0,y0),z,h,[(5,2.2,0,2.9)],t); wall((x1,y0),(x1,y1),z,h,[(5,2.2,0,2.9)],t); continue
    wall((x0,y0),(x1,y0),z,h,[(a-x0,w,b,c) for a,w,b,c in hy(y0)],t); wall((x1,y0),(x1,y1),z,h,[(a-y0,w,b,c) for a,w,b,c in hx(x1)],t); wall((x0,y1),(x0,y0),z,h,[(y1-a,w,b,c) for a,w,b,c in hx(x0)],t)
    if n=='hall': wall((x1,y1),(x0,y1),4,h-4,[],t)
    else: wall((x1,y1),(x0,y1),z,h,[(x1-a,w,b,c) for a,w,b,c in hy(y1)],t)
for ax,c,a,w,z,h in DR:      # the thickness of the wall in every doorway
    with at(*((c,a) if ax=='x' else (a,c)),z,0 if ax=='x' else 90): g=.30; quad((-g-.12,-w/2,.008),(g+.12,-w/2,.008),(g+.12,w/2,.008),(-g-.12,w/2,.008),'stone',DK); quad((g,-w/2,0),(-g,-w/2,0),(-g,-w/2,h),(g,-w/2,h),'stone',DK); quad((-g,w/2,0),(g,w/2,0),(g,w/2,h),(-g,w/2,h),'stone',DK); quad((-g,w/2,h),(g,w/2,h),(g,-w/2,h),(-g,-w/2,h),'stone',DK)
# ---- small things
def torch(x,y,z,a,k=62):
    DECO.append((x,y,.25))
    with at(x,y,z,a): beam((0,0,-.18),(.20,0,.10),.05,mat='iron'); lathe([(.02,-.10),(.07,.06),(.09,.14),(.06,.15)],'iron',(.22,0,.12),7); lathe([(.02,0),(.085,.10),(.05,.25),(0,.42)],'flame',(.22,0,.24),6,(2,1.15,.42))
    d=V(cos(radians(a)),sin(radians(a))); PT.append(dict(p=(x+d[0]*.55,y+d[1]*.55,z+.55),k=k,c=(1,.56,.26),r=.18))
def pillar(x,y,z,h,r=.42,t=C):
    with at(x,y,z): box((0,0,.16),(r*2.9,r*2.9,.32),'stone',DK); lathe([(r*1.3,.32),(r*1.15,.44),(r,.56),(r*.94,h-.7),(r*1.2,h-.5),(r*1.45,h-.3)],'stone',n=12,tint=t); box((0,0,h-.15),(r*3.1,r*3.1,.30),'stone',DK); post(r*1.35)
def banner(x,y,z,a,w=1.1,h=2.6,c=(.62,.12,.16),torn=True):
    DECO.append((x,y,w/2+.15))
    with at(x,y,z,a):       # hangs on a wall that faces local +x
        beam((.08,-w/2-.1,0),(.08,w/2+.1,0),.05,mat='iron'); n=6
        for i in range(n): u0,u1=-w/2+w*i/n,-w/2+w*(i+1)/n; b0,b1=[-h*(1-(.42*R.random() if torn else .1*abs(2*k/n-1))) for k in(i,i+1)]; quad((.09,u0,b0),(.09,u1,b1),(.07,u1,0),(.07,u0,0),'cloth',c)
        quad((.10,-.18,-h*.42),(.10,.18,-h*.42),(.10,.18,-h*.24),(.10,-.18,-h*.24),'brass',(1.2,1,.6))
def rubble(x,y,z,r,n,s=.34): [rock(x+cos(a)*q,y+sin(a)*q,z-.05,R.uniform(.35,1)*s*(1.35-q/r*.7),'stone') for a,q in zip(R.uniform(0,6.28,n),r*R.random(n)**.6)]
def shelf(x,y,z,a,w=2.0,full=.8,h=2.7):
    DECO.append((x,y,w/2+.15))
    with at(x,y,z,a):      # back to local -x
        for s in(-1,1): box((.2,s*(w/2-.04),h/2),(.42,.08,h),'beam')
        box((.03,0,h/2),(.05,w,h),'plank',(.45,.35,.33)); box((.2,0,h),(.48,w+.1,.08),'beam')
        for k in range(5):
            q=.12+k*(h-.25)/5; box((.2,0,q),(.40,w-.1,.05),'plank',(.72,.55,.48)); u=-w/2+.12
            while u<w/2-.18:
                b=R.uniform(.05,.10); H_=R.uniform(.28,.40)
                if R.random()<full: box((.2,u+b/2,q+.03+H_/2),(.26,b*.92,H_),'cloth',[(.50,.14,.14),(.16,.26,.36),(.22,.34,.22),(.50,.38,.18),(.30,.18,.34)][R.integers(5)])
                u+=b+(.25 if R.random()<.08 else .004)
        solid(.50,w,.2,0)
def table(x,y,z,a,w,d,cloth=None):
    with at(x,y,z,a):
        box((0,0,.80),(w,d,.09),'plank',(.72,.52,.44),rot=True,skip=''); [box((i*(w/2-.18),j*(d/2-.14),.38),(.14,.14,.76),'beam') for i in(-1,1) for j in(-1,1)]; solid(w,d)
        if cloth: box((0,0,.855),(w*.98,d*.42,.012),'cloth',cloth)
def chair(x,y,z,a,down=False):
    with at(x,y,z,a):
        with tilt(-88 if down else 0,0,(0,0,.24)):
            box((0,0,.46),(.46,.46,.06),'plank',(.70,.50,.42),skip=''); [box((i*.19,j*.19,.22),(.06,.06,.46),'beam') for i in(-1,1) for j in(-1,1)]; [box((i*.19,.20,.80),(.06,.05,.70),'beam') for i in(-1,1)]; box((0,.20,1.02),(.40,.035,.26),'plank',(.62,.42,.36),skip='')
        if not down: solid(.46,.46)
        else: post(.42)
def web(x,y,z): [pipe([(x,y,z),(x+a,y+b,z-c)],.004,'cloth',3) for a,b,c in((.5,0,.1),(0,.5,.12),(.1,.1,.6),(.35,.35,.3))]
def candle(x,y,z,s=1): lathe([(.05*s,0),(.045*s,.16*s),(0,.16*s)],'plaster',(x,y,z),7,(1.2,1.1,.9)); lathe([(.006,0),(.016,.025),(0,.075)],'flame',(x,y,z+.17*s),5,(2,1.2,.45))
def window(x,y,z,a,w=.9,h=2.4,k=70):
    DECO.append((x,y,w/2+.15))
    with at(x,y,z,a):        # wall faces local +x
        pt=[(-w/2,0),(w/2,0),(w/2,h*.72),(0,h),(-w/2,h*.72)]; face([(.02,u,v) for u,v in pt[:4]],[(0,0)]*4,'far',(.46,.62,.92)); face([(.02,*pt[0]),(.02,*pt[3]),(.02,*pt[4])],[(0,0)]*3,'far',(.46,.62,.92))
        for (a0,b0),(a1,b1) in zip(pt,pt[1:]+pt[:1]): beam((.06,a0,b0),(.06,a1,b1),.16,.16,'stone',(1,1,1.1))
        beam((.05,0,0),(.05,0,h),.04,mat='iron'); [beam((.05,-w/2,q),(.05,w/2,q),.03,mat='iron') for q in(h*.25,h*.5,h*.72)]
    d=V(cos(radians(a)),sin(radians(a))); AL.append(dict(p=(x+d[0]*.3,y+d[1]*.3,z+h*.5),d=(d[0],d[1],-.75),size=(w,h*.8),k=k,c=(.50,.66,1)))
def armor(x,y,z,a,down=False):
    with at(x,y,z,a):
        box((0,0,.10),(.62,.62,.20),'stone',DK)
        if not down:
            for s in(-1,1): lathe([(.10,.2),(.075,.35),(.085,.62),(.11,.72),(.10,1.02)],'iron',(0,s*.12,0),8,(1.7,1.7,1.9)); lathe([(.05,0),(.065,.3),(.08,.55),(.12,.62),(.05,.70)],'iron',(.02,s*.29,.82),8,(1.6,1.6,1.8))
            lathe([(.18,.96),(.16,1.08),(.23,1.36),(.20,1.50),(.08,1.55)],'iron',n=10,tint=(1.8,1.8,2.0)); lathe([(.10,1.55),(.13,1.68),(.12,1.80),(0,1.90)],'iron',n=9,tint=(1.8,1.8,2.0)); beam((.12,-.09,1.71),(.12,.09,1.71),.02,.035,'iron',(.1,.1,.1)); beam((.26,0,.2),(.26,0,1.25),.05,.02,'copper'); beam((.26,-.12,1.02),(.26,.12,1.02),.03,mat='brass')
        else: lathe([(.18,0),(.23,.3),(.10,.5)],'iron',(.5,.3,.12),9,(1.6,1.6,1.8),ax='x'); lathe([(.12,0),(.13,.15),(0,.26)],'iron',(.7,-.3,.02),9,(1.6,1.6,1.8))
        post(.42)
# ---- the hall: flagstones, a torn red carpet, the great stair and the landing
quad((-9,0,0),(9,0,0),(9,19,0),(-9,19,0),'stone',(.62,.63,.74),div=2.4); quad((-9,19,4),(9,19,4),(9,24,4),(-9,24,4),'stone',(.62,.63,.74),div=2.4); quad((-9,19,0),(9,19,0),(9,19,4),(-9,19,4),'stone',C,div=2.4)
SY0,SY1,SW=12.6,19.,5.; N=20
for i in range(N):
    y0,y1=SY0+(SY1-SY0)*i/N,SY0+(SY1-SY0)*(i+1)/N; z0,z1=4*i/N,4*(i+1)/N; quad((-SW/2,y0,z0),(SW/2,y0,z0),(SW/2,y0,z1),(-SW/2,y0,z1),'stone',(.85,.86,.98)); quad((-SW/2,y0,z1),(SW/2,y0,z1),(SW/2,y1,z1),(-SW/2,y1,z1),'stone',(.95,.96,1.08))
    quad((-1.1,y0-.012,z0+.01),(1.1,y0-.012,z0+.01),(1.1,y0-.012,z1+.012),(-1.1,y0-.012,z1+.012),'cloth',(.52,.09,.13)); quad((-1.1,y0-.012,z1+.012),(1.1,y0-.012,z1+.012),(1.1,y1-.012,z1+.012),(-1.1,y1-.012,z1+.012),'cloth',(.60,.11,.15))
    for s in(-1,1): quad(*[(s*SW/2,a,b) for a,b in(((y1,0),(y0,0),(y0,z1),(y1,z1))if s<0 else((y0,0),(y1,0),(y1,z1),(y0,z1)))],'stone',C)
for s in(-1,1):
    beam((s*(SW/2+.02),SY0-.1,.95),(s*(SW/2+.02),SY1+.1,4.95),.22,.16,'stone',(1,1,1.1)); [box((s*(SW/2+.02),SY0+.25+i*.64,.42+(.25+i*.64)*.625),(.13,.13,.95),'stone',(.92,.93,1.05)) for i in range(10)]; pillar(s*(SW/2+.05),SY0-.25,0,1.5,.20); lathe([(.10,0),(.24,.20),(.20,.42),(0,.50)],'brass',(s*(SW/2+.05),SY0-.25,1.5),10,(1.1,.95,.6))
    with at(s*(SW/2+.02),(SY0+SY1)/2): solid(.34,SY1-SY0+.4)
    for x0,x1 in((SW/2+.05,8.95),): beam((s*x0,19.06,4.95),(s*x1,19.06,4.95),.22,.16,'stone',(1,1,1.1)); [box((s*(x0+.3+i*.62),19.06,4.44),(.13,.13,.88),'stone',(.92,.93,1.05)) for i in range(10) if not(s>0 and i in(5,6))]
    with at(s*5.75,19.05): solid(6.4,.34)
    for y in(3.4,8.2): pillar(s*6.6,y,0,9.0,.50)
    for y in(3.4,8.2): torch(s*6.6-s*.52,y,2.7,180 if s>0 else 0,85)
    banner(s*8.98,5.8,7.2,180 if s>0 else 0,1.5,3.8); banner(s*8.98,11,7.2,180 if s>0 else 0,1.5,3.8); window(s*8.98,8.4,4.2,180 if s>0 else 0,1.1,3.2,150); window(s*8.98,14.2,4.2,180 if s>0 else 0,1.1,3.2,120)
    torch(s*3.6,23.98,6.3,-90,70); armor(s*7.8,1.0,0,90 if s>0 else 90,s>0); torch(s*2.2,.02,2.6,90,60)
quad((-1.1,.3,.012),(1.1,.3,.012),(1.1,SY0,.012),(-1.1,SY0,.012),'cloth',(.55,.10,.14)); quad((-8.6,20.6,4.012),(8.6,20.6,4.012),(8.6,22.4,4.012),(-8.6,22.4,4.012),'cloth',(.55,.10,.14),div=3)
for x,k in((-5.6,300),(0,520),(5.6,300)): window(x,23.98,5.7,-90,1.3 if x else 1.8,2.9 if x else 3.4,k)
[banner(x,23.98,8.4,-90,1.0,2.4) for x in(-2.0,2.0)]
rubble(-6.4,14.6,0,1.9,16,.55); rubble(6.9,16.6,0,1.3,9,.45); rubble(5.6,6.0,0,.8,6,.25); rubble(-3.6,2.2,0,.8,5,.2); beam((-7.9,12.4,.1),(-5.2,16.4,2.6),.30,.36)
with at(3.4,10.4,0,24):      # the chandelier came down
    with tilt(14): lathe([(1.02,.28),(1.10,.32),(1.10,.40),(1.02,.44),(1.02,.28)],'iron',n=18,tint=(1.2,1.1,1)); [beam((0,0,.36),(cos(a)*1.05,sin(a)*1.05,.36),.05,mat='iron') for a in np.arange(6)*pi/3]; [lathe([(.05,0),(.05,.15),(0,.15)],'plaster',(cos(a)*1.06,sin(a)*1.06,.44),6) for a in np.arange(5)*pi/3]; pipe([(0,0,.36),(.1,.1,.9),(.5,.3,.4),(.9,.8,.15)],.025,'iron',4)
    post(1.15)
quad((1.3,-.62,0),(-1.3,-.62,0),(-1.3,-.62,3.3),(1.3,-.62,3.3),'far',(.52,.56,.68))      # daylight in the gate
with at(-1.28,-.05,0,74): box((.62,0,1.6),(1.24,.10,3.2),'plank',(.60,.46,.42),skip=''); [box((.62,-.06,q),(1.24,.03,.12),'iron') for q in(.5,1.6,2.7)]
AL.append(dict(p=(0,.2,2.6),d=(0,1,-.55),size=(2.4,2.6),k=320,c=(.74,.82,1)))
# ---- corridors
def runner(x0,y0,x1,y1,z=4.012): quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),'cloth',(.40,.10,.15),div=3); lng=x1-x0>y1-y0; [quad(*[(a,b,z+.003) for a,b in((u0,v0),(u1,v0),(u1,v1),(u0,v1))],'cloth',(.78,.56,.20),div=3) for u0,v0,u1,v1 in(((x0,y0+.08,x1,y0+.15),(x0,y1-.15,x1,y1-.08)) if lng else((x0+.08,y0,x0+.15,y1),(x1-.15,y0,x1-.08,y1)))]
def stained(x,y,z,a,w,h,k,rose=False):      # coloured glass in lead, a pointed top, stone tracery
    PAL=((.95,.16,.20),(.16,.34,1.),(1.,.70,.16),(.14,.72,.42),(.60,.22,.95),(.30,.75,1.)); DECO.append((x,y,w/2+.15)); top=h*.70; nx=max(2,round(w/.28)); ny=round(h/.34)
    hw=lambda v:w/2 if v<=top else w/2*max(0,1-((v-top)/(h-top))**1.7)
    with at(x,y,z,a):
        for j in range(ny):
            v0,v1=h*j/ny,h*(j+1)/ny
            for i in range(nx):
                u=lambda q,v:hw(v)*(2*q/nx-1); m=abs(i-(nx-1)/2)/nx; q=h*.52; rr=np.hypot((i+.5)/nx-.5,((v0+v1)/2-q)/w); c=PAL[2] if rr<.16 else PAL[0] if rr<.30 else PAL[4] if rr<.40 else PAL[(1,5)[(i+j)%2]] if i in(0,nx-1) or j in(0,ny-1) else PAL[(1,3,1,5)[(i*3+j)%4]]
                c=tuple(np.array(c)*R.uniform(.75,1.1)); quad((.02,u(i,v0),v0),(.02,u(i+1,v0),v0),(.02,u(i+1,v1),v1),(.02,u(i,v1),v1),'far',c)
            if j: beam((.035,-hw(v0),v0),(.035,hw(v0),v0),.022,mat='iron',tint=(.25,.25,.3))
        for i in range(1,nx): beam((.035,(2*i/nx-1)*w/2,0),(.035,(2*i/nx-1)*w/2,top),.022,mat='iron',tint=(.25,.25,.3))
        P=[(-w/2,0)]+[(-hw(top+(h-top)*t),top+(h-top)*t) for t in np.linspace(0,1,6)]+[(hw(top+(h-top)*t),top+(h-top)*t) for t in np.linspace(1,0,6)[1:]]+[(w/2,0)]
        for (a0,b0),(a1,b1) in zip(P,P[1:]+P[:1]): beam((.07,a0,b0),(.07,a1,b1),.20,.18,'stone',(1,1,1.1))
        box((.14,0,-.10),(.34,w+.4,.16),'stone',(1,1,1.1))
    d=V(cos(radians(a)),sin(radians(a))); AL.append(dict(p=(x+d[0]*.3,y+d[1]*.3,z+h*.5),d=(d[0],d[1],-.6),size=(w,h*.8),k=k,c=(.72,.55,1)))
def stand(x,y,z,n=5,h=1.45):       # a tall brass candle stand
    with at(x,y,z): lathe([(.20,0),(.17,.04),(.05,.10),(.025,.3),(.045,h*.5),(.022,h*.56),(.022,h-.12),(.06,h-.04),(.03,h)],'brass',n=9,tint=(1.1,.9,.55)); beam((-.34,0,h-.05),(.34,0,h-.05),.03,mat='brass',tint=(1.1,.9,.55)); [lathe([(.012,-.10),(.05,-.02),(.055,0),(0,0)],'brass',((i/(n-1)-.5)*.68,0,h),7,(1.1,.9,.55)) for i in range(n)]; post(.16)
    [candle(x+(i/(n-1)-.5)*.68,y,z+h,.75) for i in range(n)]; PT.append(dict(p=(x,y,z+h+.45),k=34,c=(1,.66,.36),r=.25))
def ringlight(x,y,z,r,top,n=8,k=130):      # an iron ring of candles on chains
    with at(x,y,z):
        lathe([(r-.05,0),(r+.03,0),(r+.03,.09),(r-.05,.09),(r-.05,0)],'iron',n=20,tint=(1.3,1.15,1.)); [beam((0,0,.04),(cos(q)*r,sin(q)*r,.04),.04,mat='iron',tint=(1.2,1.1,1)) for q in np.arange(4)*pi/2]; [beam((cos(q)*r,sin(q)*r,.08),(0,0,1.1),.018,mat='iron') for q in np.arange(4)*pi/2+.4]; beam((0,0,1.08),(0,0,top-z),.03,mat='iron'); [lathe([(.02,.05),(.06,.12),(0,.12)],'iron',(cos(q)*r,sin(q)*r,0),6) for q in np.arange(n)*2*pi/n]
    [candle(x+cos(q)*r,y+sin(q)*r,z+.12,1) for q in np.arange(n)*2*pi/n]; PT.append(dict(p=(x,y,z+.15),k=k,c=(1,.66,.36),r=.5))
def arch(p,q,z0,z1,w=.34,t=C):      # a pointed rib from one pillar to another
    p,q=V(*p),V(*q); pt=[]
    for i in range(13): u=i/12; f=abs(2*u-1); pt.append((*(p+(q-p)*u),z0+(z1-z0)*(1-f**2.1)**.75))
    [beam(a,b,w,w*1.1,'stone',t) for a,b in zip(pt,pt[1:])]
for s in(-1,1):
    runner(*((10,20.8,26,22.2) if s>0 else(-26,20.8,-10,22.2))); f=lambda x:s*x; F_a=180 if s>0 else 0
    torch(f(11.6),23.48,6.1,-90); torch(f(17.2),23.48,6.1,-90); torch(f(26.98),21.5,6.1,F_a); torch(f(26.98),13,6.1,F_a); torch(f(26.98),3.2,6.1,F_a); armor(f(12.6 if s>0 else 19),23.0,4,-90); banner(f(14.4),23.48,7.4,-90); window(f(26.98),8.2,5.3,F_a,.9,2,60); window(f(26.98),17,5.3,F_a,.9,2,60); armor(f(26.4),.7,4,F_a,s<0); window(f(25),.02,5.3,90,.9,2,60)
rubble(19.8,21.5,4,1.9,26,.75); [rock(19.6+a,20.2+b*.9,4,.85,'stone') for a in(0,.7) for b in range(4)]; [rock(19.9,20.4+b*.9,4.9,.62,'stone',False,False) for b in range(3)]; beam((18.4,20.0,4.1),(20.8,22.8,6.6),.28,.34)
with at(19.9,21.5,4): solid(1.7,4)
# library
for x in(11.6,17.2,19.6): shelf(x,18.88,4,-90,2.0,.75)
for x in(12.2,14.6,19.4,21.4): shelf(x,8.02,4,90,2.0,.7)
for y in(10.2,12.6,15.0,17.2): shelf(10.02,y,4,0,2.0,.8)
for x,y in((14.2,14.6),(14.2,11.4),(18.6,14.8)): shelf(x,y,4,0,2.6,.75,2.3); shelf(x,y,4,180,2.6,.75,2.3)
table(18.4,11.2,4,8,2.2,1.1); chair(18.2,12.1,4,10); chair(19.4,10.1,4,150,True); candle(18.0,11.2,4.85); candle(18.9,11.3,4.85,.8); [box((18.4+i*.16,11.05+.05*i,4.88+.07*i),(.34,.26,.06),'cloth',c,rz=20*i) for i,c in enumerate(((.5,.14,.14),(.2,.3,.4),(.5,.4,.2)))]; torch(22.38,16.4,6.1,180); torch(13.4,18.88,6.6,-90,40); torch(18.0,8.02,6.1,90); PT.append(dict(p=(18.4,11.2,5.6),k=40,c=(1,.6,.3)))
rubble(12.0,16.2,4,.6,6,.16); [box((R.uniform(11,21),R.uniform(9,18),4.03),(.30,.22,.06),'cloth',(.4,.2,.2),rz=R.uniform(0,90)) for _ in range(14)]
# armory
def rack(x,y,z,a,gap=False):      # gap: the fifth place stays empty, the game hangs a sword there that can fall apart
    DECO.append((x,y,1.3))
    with at(x,y,z,a):
        box((.12,0,.45),(.16,2.4,.10),'beam'); box((.12,0,1.35),(.16,2.4,.10),'beam')
        for i in range(6): 
            u=-1+i*.4
            if gap and i==4: continue
            if i%3==2: beam((.26,u,.05),(.24,u,2.2),.035,mat='plank'); lathe([(.05,0),(.03,.12),(0,.32)],'iron',(.24,u,2.18),4,(2,2,2.2))
            else: beam((.26,u,.12),(.26,u,1.15),.06,.018,'iron',(2,2,2.3)); beam((.26,u-.11,1.17),(.26,u+.11,1.17),.035,mat='brass'); beam((.26,u,1.17),(.26,u,1.38),.03,mat='beam')
        solid(.5,2.5,.18,0)
rack(10.02,4.8,4,0,True); rack(10.02,.6,4,0,True); rack(13.4,7.38,4,-90,True); rack(20,-1.98,4,90,True); rack(14,-1.98,4,90,True); armor(19.4,6.8,4,-90); armor(21.4,6.8,4,-90,True); table(16.4,1.6,4,90,2.6,.80); crate(11.2,-1.0,4,.8); crate(12.1,-1.2,4,.6); barrel(21.6,-1.2,4); barrel(20.9,-1.4,4,.9); torch(10.02,2.7,6.1,0); torch(22.38,5.4,6.1,180); torch(17,-1.98,6.1,90); rubble(20.2,4.4,4,.8,8,.24); PT.append(dict(p=(16.4,1.6,6.4),k=36,c=(1,.6,.3)))
with at(16.4,1.6,4.85): [beam((-.3+i*.22,-.5,.02),(-.2+i*.22,.6,.02),.06,.016,'iron',(2,2,2.3)) for i in range(2)]; lathe([(.13,0),(.14,.14),(0,.26)],'iron',(.25,-.8,0),9,(1.8,1.8,2))
# dining hall
for y in(28.0,32.2):
    table(22,y,4,0,8.4,1.3,(.70,.62,.58)); [chair(18.6+i*1.35,y+s*1.05,4,(0 if s>0 else 180)+R.uniform(-9,9),R.random()<.25) for i in range(6) for s in(-1,1) if R.random()<.80]; [candle(19.2+i*1.8,y,4.86) for i in range(4)]; PT.append(dict(p=(22,y,5.7),k=80,c=(1,.6,.3)))
    [lathe([(.05,0),(.15,.02),(.16,.035),(0,.03)],'copper',(18.8+i*.92,y+R.uniform(-.4,.4),4.855),9) for i in range(8)]
with at(14.4,30.1,4,-90): box((0,0,.9),(2.9,.8,1.8),'stone'); quad((-1.0,-.41,.05),(1.0,-.41,.05),(1.0,-.41,1.4),(-1.0,-.41,1.4),'iron',(.3,.26,.26)); box((0,-.06,1.95),(3.3,1.0,.18),'beam'); box((0,.1,3.4),(2.2,.6,2.8),'stone'); solid(3,.9)
for x in(17,23,29): window(x,35.98,5.6,-90,1.1,3,110) if x!=23 else banner(x,35.98,8.2,-90,1.4,3)
for y in(27,33): torch(31.98,y,6.2,180); torch(14.02,y,6.2,0)
armor(31.2,35.2,4,-130); armor(15,35.2,4,-50); rubble(29.6,25.4,4,1.0,9,.3); barrel(15.0,24.9,4); barrel(15.9,24.8,4,.9); crate(17.0,24.8,4,.7); torch(20.5,24.12,6.2,90)
[ringlight(x,30.1,7.1,.95,9,8,90) for x in(19.2,26.2)]; ringlight(0,6.0,6.0,1.5,9.6,12,190); ringlight(16.2,13.4,6.6,.8,8,8,70); ringlight(1,51.6,6.7,.8,8.4,8,70)
# chapel: a nave between two rows of pillars, ribs overhead, coloured glass behind the altar
for i in range(5):
    for j in range(7):
        a,b=23.0+i*1.2,36.75+j*1.2+.0; q=(i+j)%2; quad((a,b,4.006),(a+1.2,b,4.006),(a+1.2,b+1.2,4.006),(a,b+1.2,4.006),'stone',(.95,.92,.98) if q else (.34,.34,.46))
runner(25.1,36.8,26.9,45.6,4.014)
def pew(x,y,a):
    with at(x,y,4,a):
        for k in(-1,1):      # carved ends
            box((k*1.44,-.02,.42),(.09,.58,.84),'beam',(.95,.80,.74),skip=''); box((k*1.44,.20,.98),(.10,.14,.34),'beam',(.95,.80,.74),skip=''); lathe([(.0,-.055),(.10,-.055),(.10,.055),(0,.055)],'beam',(k*1.44,.20,1.17),9,(.95,.80,.74),ax='x')
        box((0,-.06,.45),(2.8,.42,.05),'plank',(.62,.42,.34),rot=True,skip=''); box((0,-.06,.40),(2.8,.36,.05),'beam',(.7,.55,.5))
        with tilt(6,0,(0,.17,.45)): box((0,.19,.72),(2.8,.045,.46),'plank',(.54,.36,.30),rot=True,skip=''); box((0,.19,.97),(2.8,.085,.07),'beam',(.95,.80,.74),skip=''); [box((q,.165,.72),(.05,.03,.44),'beam',(.8,.66,.6),skip='') for q in(-.94,0,.94)]
        box((0,.44,.14),(2.6,.20,.05),'cloth',(.42,.10,.14)); [box((k*1.2,.44,.06),(.06,.18,.12),'beam') for k in(-1,1)]
        for q in(-1.0,-.35,.4,1.05):
            if R.random()<.5: box((q,-.08,.495),(.17,.24,.045),'cloth',((.45,.12,.12),(.14,.22,.36),(.18,.30,.20))[R.integers(3)],rz=R.uniform(-25,25))
        solid(3.0,.62,0,.04)
for i in range(4):
    for s in(-1,1): pew(26+s*2.75,38.5+i*1.72,180)
# the altar on its two steps
with at(26,47.75,4):
    box((0,-.10,.08),(7.0,2.7,.16),'stone',(.80,.80,.92)); box((0,.10,.24),(5.6,2.2,.16),'stone',(.92,.92,1.04)); quad((-.9,-1.44,.09),(.9,-1.44,.09),(.9,-1.44,.165),(-.9,-1.44,.165),'cloth',(.40,.10,.15)); quad((-.9,-1.45,.168),(.9,-1.45,.168),(.9,-1.0,.168),(-.9,-1.0,.168),'cloth',(.40,.10,.15)); quad((-.9,-1.01,.165),(.9,-1.01,.165),(.9,-1.01,.325),(-.9,-1.01,.325),'cloth',(.40,.10,.15)); quad((-.9,-1.0,.326),(.9,-1.0,.326),(.9,.1,.326),(-.9,.1,.326),'cloth',(.40,.10,.15))
    box((0,.30,.40),(2.9,1.05,.14),'stone',DK); box((0,.30,.82),(2.5,.80,.78),'stone',(1,1,1.1)); box((0,.30,1.27),(2.9,1.05,.13),'stone',(1.05,1.05,1.15))
    for k in(-1,1): lathe([(.10,.47),(.07,.54),(.07,1.08),(.11,1.18)],'stone',(k*1.28,-.10,0),9,(1.05,1.05,1.15))
    for k in(-1,1): quad((k*.85-.26,-.105,.54),(k*.85+.26,-.105,.54),(k*.85+.26,-.105,1.08),(k*.85-.26,-.105,1.08),'brass',(1.0,.82,.46))
    box((0,.30,1.345),(1.3,1.10,.02),'cloth',(.50,.10,.16)); quad((-.65,-.255,.72),(.65,-.255,.72),(.65,-.255,1.35),(-.65,-.255,1.35),'cloth',(.50,.10,.16)); quad((-.65,-.262,.72),(.65,-.262,.72),(.65,-.262,.80),(-.65,-.262,.80),'cloth',(.90,.64,.22))
    quad((-.24,-.264,.98),(.24,-.264,.98),(.24,-.264,1.07),(-.24,-.264,1.07),'brass',(1.3,1.05,.5)); [quad((u-.055,-.264,1.07),(u+.055,-.264,1.07),(u+.012,-.264,1.21),(u-.012,-.264,1.21),'brass',(1.3,1.05,.5)) for u in(-.185,0,.185)]
    lathe([(.09,0),(.08,.02),(.02,.06),(.02,.15),(.085,.20),(.10,.31),(.08,.31),(.03,.22)],'brass',(.0,.45,1.355),10,(1.3,1.05,.5)); box((-.0,.08,1.385),(.42,.30,.05),'cloth',(.32,.12,.10)); [box((k*.10,.08,1.415),(.19,.27,.02),'paper',(1.1,1.05,.92)) for k in(-1,1)]
    solid(7.0,2.9,0,-.05)
[candle(26+x,48.05+.12*(abs(x)>.9),5.36,1.5+.35*(abs(x)>.9)) for x in(-1.2,-.95,.95,1.2)]; PT.append(dict(p=(26,47.3,6.3),k=120,c=(1,.66,.36)))
for s in(-1,1):
    stand(26+s*2.25,47.2,4.32); stand(26+s*4.7,45.9,4,3,1.25); banner(26+s*2.3,48.98,8.9,-90,.8,2.8,(.18,.14,.42) if s<0 else (.18,.14,.42),False)
    with at(26+s*3.95,48.2,4,-90):      # two stone knights keep watch
        box((0,0,.42),(.95,.95,.84),'stone',DK,skip=''); box((0,0,.88),(1.05,1.05,.10),'stone',(1,1,1.1),skip=''); ST_=(1.0,1.0,1.10)
        for k in(-1,1): lathe([(.13,.92),(.095,1.10),(.105,1.42),(.13,1.52),(.13,1.86)],'stone',(0,k*.13,0),8,ST_); lathe([(.09,0),(.075,.28),(.10,.56),(.15,.68),(.06,.78)],'stone',(.05,k*.32,1.72),8,ST_)
        lathe([(.24,1.72),(.20,1.90),(.28,2.22),(.24,2.42),(.09,2.48)],'stone',n=10,tint=ST_); lathe([(.12,2.46),(.155,2.60),(.14,2.76),(.05,2.88),(0,2.98)],'stone',n=9,tint=ST_); quad((-.24,-.40,.95),(-.24,.40,.95),(-.20,.30,2.40),(-.20,-.30,2.40),'stone',ST_); quad((-.24,.40,.95),(-.24,-.40,.95),(-.20,-.30,2.40),(-.20,.30,2.40),'stone',ST_)
        beam((.34,0,.94),(.34,0,1.95),.09,.035,'stone',ST_); beam((.34,-.20,1.93),(.34,.20,1.93),.06,mat='stone',tint=ST_); beam((.34,0,1.93),(.34,0,2.16),.05,mat='stone',tint=ST_); solid(1.0,1.0)
stained(26,48.98,5.9,-90,2.4,3.6,420); stained(29.95,48.98,7.1,-90,1.05,2.3,120); stained(22.05,48.98,7.1,-90,1.05,2.3,120); [stained(31.98,y,5.6,180,1.15,3.0,150) for y in(38.4,42.5,46.4)]; stained(19.02,47.0,5.6,0,1.15,3.0,130); stained(19.02,38.7,5.6,0,1.15,3.0,130)
PX=(20.75,31.25); PY=(40.45,45.35)
for x in PX:
    for y in PY: pillar(x,y,4,4.7,.30)
for y in PY: arch((PX[0],y),(PX[1],y),8.6,9.72)
for x in PX: arch((x,PY[0]),(x,PY[1]),8.6,9.66); arch((x,36.7),(x,PY[0]),8.6,9.66); arch((x,PY[1]),(x,48.9),8.6,9.66)
ringlight(26,42.9,7.5,1.0,10,10,150); torch(19.02,40.6,6.2,0); torch(31.98,40.45,6.2,180); torch(31.98,44.45,6.2,180); torch(22.6,36.62,6.2,90); torch(29.5,36.62,6.2,90)
with at(23.3,45.95,4,-155):      # lectern
    lathe([(.26,0),(.22,.06),(.06,.14),(.05,.90),(.10,1.0)],'beam',n=9); 
    with tilt(28,0,(0,0,1.05)): box((0,0,1.06),(.62,.46,.05),'plank',(.62,.42,.34),skip=''); box((0,0,1.10),(.46,.32,.035),'paper',(1.1,1.05,.92),skip='')
    post(.30)
with at(20.0,46.0,4,0):      # little lights for the dead
    box((0,0,.42),(.9,1.5,.84),'stone',(.9,.9,1.02)); box((0,0,.88),(1.0,1.6,.08),'stone',(1.05,1.05,1.15)); solid(1.0,1.6)
[candle(19.72+.27*i,45.4+.24*j,4.93,R.uniform(.5,1.1)) for i in range(3) for j in range(6) if R.random()<.8]; PT.append(dict(p=(20.2,46.0,5.5),k=40,c=(1,.6,.3)))
rubble(31.2,37.2,4,.6,6,.24)
with dyn('gate',(18.72,41.7,4)): 
    for y in np.arange(41.85,44.2,.31): beam((18.72,y,4.02),(18.72,y,7.25),.06,mat='iron',tint=(1.5,1.4,1.4))
    [beam((18.72,41.7,q),(18.72,44.3,q),.05,.09,'iron',(1.5,1.4,1.4)) for q in(4.3,5.6,6.9)]; box((18.60,43,5.45),(.10,.30,.40),'brass',(1.1,.9,.55),skip='')
# gallery: long, wide and empty
runner(-15,42.2,18.2,43.8); [window(x,45.98,5.8,-90,1.2,3.0,150) for x in(-13,-8,-4,6,10.5,15)]; [torch(x,45.98,6.2,-90,60) for x in(-10.6,-1.2,3.2,8.2,12.8)]; [banner(x,45.98,8.2,-90,1.0,2.6) for x in(-6,12.8+.01,-15)]; [armor(x,45.2,4,-90,x==8.2) for x in(-10.6,8.2,17.2)]; torch(-15.98,43,6.4,0,80); rubble(-14.6,41.2,4,1.0,10,.35); [pillar(x,40.5,4,1.1,.24) for x in(-12,-6,0,6,12)]
box((-15.96,43,5.5),(.06,2.4,3.0),'iron',(.10,.10,.14)); [beam((-15.9,41.8+i*.4,4),(-15.9,41.8+i*.4,7),.06,mat='iron') for i in range(7)]
# the king's room
quad((-1.6,49,4.014),(4.4,49,4.014),(4.4,54,4.014),(-1.6,54,4.014),None,art='rug')
with at(-4.6,51.6,4,0):      # bed, head against the west wall
    box((.1,0,.35),(2.3,2.0,.40),'beam'); box((.1,0,.62),(2.2,1.9,.22),'cloth',(.95,.92,.9)); box((.45,0,.70),(1.5,1.98,.14),'cloth',(.55,.10,.15)); box((-.75,.45,.80),(.45,.7,.16),'cloth',(1,.97,.92)); box((-.75,-.45,.80),(.45,.7,.16),'cloth',(1,.97,.92)); [box((a*1.1+.1,b*.98,1.3),(.12,.12,2.6),'beam') for a in(-1,1) for b in(-1,1)]; [box((.1,b*.98,2.6),(2.3,.10,.14),'beam') for b in(-1,1)]; [box((a*1.1+.1,0,2.6),(.10,2.0,.14),'beam') for a in(-1,1)]; quad((-.98,-.95,1.0),(-.98,.95,1.0),(-.98,.95,2.55),(-.98,-.95,2.55),'cloth',(.50,.10,.15)); solid(2.4,2.1,.1,0)
shelf(7.98,54.6,4,180,2.2,.9); shelf(7.98,49.2,4,180,1.8,.8); table(6.6,51.9,4,90,1.8,.9); chair(5.6,51.9,4,90); candle(6.6,52.4,4.86); torch(-2.6,46.62,6.0,90); torch(4.6,46.62,6.0,90); torch(7.98,51.9,6.1,180,50); quad((-.95,46.62,5.4),(-.94,46.62,5.4),(-.94,46.62,5.5),(-.95,46.62,5.5),'stone'); crate(-5.2,47.4,4,.7); barrel(6.9,47.4,4); PT.append(dict(p=(1,51.8,7.4),k=170,c=(1,.70,.44),r=.4)); banner(-4.4,46.62,7.6,90,1.0,2.4); banner(6.6,46.62,7.6,90,1.0,2.4)
with dyn('kdoor',(.18,46.32,4)): box((1,46.32,5.34),(1.64,.09,2.66),'plank',(.62,.44,.38),skip=''); [box((1,46.32,q),(1.66,.12,.10),'iron') for q in(4.5,5.35,6.2)]; box((1.62,46.32,5.05),(.08,.22,.08),'brass',skip='')
# west wing: bedrooms and stores
for x,y in((-20.6,16.6),(-16.2,17.0),(-20.6,10.4)):
    with at(x,y,4): box((0,0,.28),(1.1,2.1,.30),'beam'); box((0,0,.50),(1.0,2.0,.18),'cloth',(.72,.68,.62)); box((0,-.3,.58),(1.06,1.4,.10),'cloth',[(.30,.36,.46),(.46,.26,.24),(.30,.40,.32)][int(-x)%3]); box((0,.75,.64),(.7,.4,.12),'cloth',(.95,.92,.88)); solid(1.2,2.2)
crate(-19.3,17.9,4,.7); crate(-11.0,17.9,4,.8); crate(-11.1,9.0,4,.8); shelf(-13.0,8.02,4,90,2.0,.3); table(-12.6,13.4,4,20,1.6,.9); chair(-12.4,14.4,4,30); chair(-14.0,12.6,4,120,True); candle(-12.6,13.4,4.86); torch(-22.38,16.2,6.1,0); torch(-10.02,13,6.1,180); PT.append(dict(p=(-16.6,13,7),k=40,c=(1,.6,.3)))
for x,y,s in((-21.5,-1.2,.9),(-20.5,-1.3,.8),(-21.4,-.2,.7),(-12,-1.2,.9),(-11,-1.0,.9),(-11.1,0,.7),(-17,2.6,.8),(-16.2,2.9,.6)): crate(x,y,4,s)
for x,y in((-14.6,-1.3),(-13.7,-1.2),(-21.6,6.7),(-20.8,6.8),(-11.0,6.6),(-11.8,6.7),(-18,-1.4)): barrel(x,y,4,R.uniform(.9,1.05))
[sack(x,y,4,1) for x,y in((-15.6,2.2),(-17.8,3.4),(-12.4,.2))]; torch(-10.02,3,6.1,180); torch(-18.6,7.38,6.1,-90); torch(-16,-1.98,6.1,90)
# the set for corridor fights
[pillar(x,-26.6,0,5.5,.45) for x in(-7.5,-2.5,2.5,7.5)]; [torch(x,-26.02,2.7,-90,110) for x in(-5,5)]; window(0,-26.02,1.6,-90,1.4,3,260); banner(-5,-26.02,5.0,-90,.9,1.9); banner(5,-26.02,5.0,-90,.9,1.9); armor(-8.9,-27.2,0,-60); armor(8.9,-27.2,0,-120,True); rubble(-8.6,-34.6,0,.9,8,.3); rubble(8.4,-34.8,0,.8,6,.3); quad((-9.8,-32,.012),(9.8,-32,.012),(9.8,-30,.012),(-9.8,-30,.012),'cloth',(.42,.10,.15),div=3); AL.append(dict(p=(0,-37,6),d=(0,1,-.75),size=(14,3),k=520,c=(.72,.78,1)))
# the set for fights among the books
for x in(-8.4,-6.2,-4.0,4.0,6.2,8.4): shelf(x,-42.02,0,-90,2.0,.85,3.0)
window(0,-42.02,1.9,-90,2.0,2.9,300); banner(-1.95,-42.02,4.7,-90,.8,2.2); banner(1.95,-42.02,4.7,-90,.8,2.2)
for x in(-9.98,9.98): shelf(x,-44.6,0,0 if x<0 else 180,2.0,.8,2.7)
for x in(-6.6,6.6): torch(x,-42.02,3.6,-90,110)
table(1.6,-43.0,0,4,2.4,1.0); chair(.7,-43.75,0,170); chair(3.3,-43.5,0,60,True); candle(.9,-42.9,.86,1.3); candle(2.4,-42.95,.86); PT.append(dict(p=(1.6,-43.3,1.9),k=60,c=(1,.62,.32)))
BK=((.50,.14,.14),(.16,.26,.36),(.22,.34,.22),(.50,.38,.18),(.30,.18,.34))
def pile(x,y,z,n,a=0): [box((x+R.uniform(-.03,.03),y+R.uniform(-.03,.03),z+.035+.07*i),(.34,.25,.064),'cloth',BK[(i*2+int(abs(x)*3))%5],rz=a+R.uniform(-22,22)) for i in range(n)]
pile(45.6,20.3,4,7,20); pile(52.0,20.4,4,5,50); pile(56.2,28.6,4,6); pile(41.4,24.6,4,5,70); pile(54.6,33.0,4,3); pile(1.5,-43.05,.85,3); pile(2.0,-42.8,.85,2,40); pile(-2.4,-42.7,0,6,20); pile(-2.9,-43.1,0,3,60); pile(-8.6,-46.6,0,7,10); pile(8.7,-47.0,0,5,30); pile(8.3,-46.5,0,2,70); pile(-8.2,-51.2,0,4); pile(8.6,-51.0,0,6,15); pile(3.0,-43.0,0,4,10)
[box((R.uniform(-8,8),R.choice([-42.9,-43.3,-51.2,-50.8])+R.uniform(-.2,.2),.03),(.30,.22,.06),'cloth',BK[k%5],rz=R.uniform(0,90)) for k in range(12)]; [quad(*[(x+a*cos(q)-b*sin(q),y+a*sin(q)+b*cos(q),.012+.002*k) for a,b in((-.10,-.14),(.10,-.14),(.10,.14),(-.10,.14))],'paper',(1.1,1.05,.92)) for k,(x,y,q) in enumerate(zip(R.uniform(-7,7,16),R.uniform(-51,-43.4,16),R.uniform(0,6,16)))]
quad((-5.2,-49.4,.010),(5.2,-49.4,.010),(5.2,-44.2,.010),(-5.2,-44.2,.010),'cloth',(.20,.20,.38),div=3); quad((-4.9,-49.1,.014),(4.9,-49.1,.014),(4.9,-44.5,.014),(-4.9,-44.5,.014),'cloth',(.40,.10,.15),div=3)
rubble(-8.8,-50.2,0,.7,6,.25); AL.append(dict(p=(0,-53,6),d=(0,1,-.75),size=(14,3),k=430,c=(.86,.78,.78)))
# the set for fights in the armoury
for x in(-7.6,-4.6,4.6,7.6): rack(x,-58.02,0,-90)
for x in(-6.1,6.1,-9.0,9.0): armor(x,-58.7,0,-90)
armor(-9.2,-62.0,0,0); armor(9.2,-62.4,0,180,True)
window(0,-58.02,2.0,-90,1.5,2.6,260); banner(-1.9,-58.02,4.7,-90,1.0,2.6); banner(1.9,-58.02,4.7,-90,1.0,2.6)
for x in(-3.1,3.1): torch(x,-58.02,3.2,-90,120)
for x in(-9.98,9.98): torch(x,-64.5,3.0,0 if x<0 else 180,90)
table(-1.2,-59.2,0,-3,2.6,.80); candle(-2.1,-59.1,.86,1.2); candle(-.4,-59.3,.86); PT.append(dict(p=(-1.2,-59.6,1.9),k=60,c=(1,.62,.32)))
crate(3.0,-59.0,0,.8); crate(3.9,-59.1,0,.6); crate(3.1,-59.0,.8,.5); barrel(1.9,-58.8,0); barrel(-8.9,-66.6,0); crate(8.9,-66.4,0,.8); crate(-9.1,-60.0,0,.7); barrel(9.1,-60.2,0)
quad((-4.6,-65.2,.010),(4.6,-65.2,.010),(4.6,-60.6,.010),(-4.6,-60.6,.010),'cloth',(.34,.10,.12),div=3); quad((-4.3,-64.9,.014),(4.3,-64.9,.014),(4.3,-60.9,.014),(-4.3,-60.9,.014),'cloth',(.20,.20,.26),div=3)
AL.append(dict(p=(0,-69,6),d=(0,1,-.75),size=(14,3),k=430,c=(.86,.78,.78)))
# ---- behind the locked door: a short dark passage and the sorcerer's tower room
with dyn('wdoor',(32.16,29.05,4)):
    for i in range(6): box((32.16,29.05+.158+i*.3167,5.5),(.10,.300,2.98),'plank',(.58+.10*(i%2),.38+.05*(i%2),.30),skip='')
    for sx,fx in((-1,32.095),(1,32.225)):
        for q in(4.42,5.62,6.62): box((fx,29.93,q),(.035,1.72,.13),'iron',(1.0,.95,1.0),skip=''); [lathe([(.036,0),(.030,.018),(0,.028)],'iron',(fx+sx*.014,29.18+.30*k,q),7,(1.7,1.6,1.7),ax='x') if sx>0 else box((fx-.024,29.18+.30*k,q),(.03,.06,.06),'iron',(1.7,1.6,1.7),rz=0,skip='') for k in range(6)]
        for q in(4.06,6.94): box((fx,30.0,q),(.05,1.86,.12),'beam',(.62,.46,.42),skip='')
        for q in(29.11,30.89): box((fx,q,5.5),(.05,.12,2.98),'beam',(.62,.46,.42),skip='')
    box((32.08,30.66,5.12),(.05,.24,.38),'brass',(1.1,.85,.45),skip=''); box((32.052,30.66,5.16),(.012,.055,.055),'iron',(.05,.05,.05),skip=''); box((32.052,30.66,5.09),(.012,.028,.10),'iron',(.05,.05,.05),skip='')
    pipe([(32.05+.0,30.36+.12*sin(q),5.12+.12*cos(q)) for q in np.linspace(0,2*pi,13)],.016,'brass',5); box((32.07,30.36,5.25),(.06,.09,.09),'brass',(1.1,.85,.45),skip='')
    [box((32.075,29.85+.24*cos(q),6.12+.24*sin(q)),(.03,.10,.09),'brass',(1.35,1.05,.5),skip='') for q in np.linspace(.9,2*pi-.9,11)]      # a moon, like the one on the key
for y in(28.98,31.02): beam((32.0,y,4),(32.0,y,7.12),.16,.14,'beam',(.70,.52,.46))
beam((32.0,28.9,7.08),(32.0,31.1,7.08),.16,.16,'beam',(.70,.52,.46))
VI=(.62,.34,1.); GL=(.80,.35,1.9)
def crystal(x,y,z,s,n=5):
    for i in range(n): q=i*2.4; l=s*R.uniform(.5,1.1)*(1.5 if i==0 else .8); a_,b_=(0,0) if i==0 else(cos(q)*s*.28,sin(q)*s*.28); lathe([(.10*s,0),(.13*s,l*.55),(0,l)],'far',(x+a_,y+b_,z),5,tuple(np.array((.62,.30,1.15))*R.uniform(.7,1.2)),smooth=False)
    PT.append(dict(p=(x,y,z+s*1.3),k=30*s,c=VI,r=.3))
def vtorch(x,y,z,a,k=70):      # cold violet fire
    DECO.append((x,y,.25))
    with at(x,y,z,a): beam((0,0,-.18),(.20,0,.10),.05,mat='iron'); lathe([(.02,-.10),(.07,.06),(.09,.14),(.06,.15)],'iron',(.22,0,.12),7); lathe([(.02,0),(.085,.10),(.05,.25),(0,.42)],'flame',(.22,0,.24),6,(.85,.42,2.2))
    d=V(cos(radians(a)),sin(radians(a))); PT.append(dict(p=(x+d[0]*.55,y+d[1]*.55,z+.55),k=k,c=VI,r=.18))
runner(32.8,29.3,39.9,30.7); vtorch(36.2,31.68,6.2,-90,60); vtorch(36.2,28.32,6.2,90,60); crystal(39.2,28.9,4,.6); crystal(33.6,31.2,4,.45); [web(x,y,z) for x,y,z in((32.7,28.4,7.7),(39.5,28.4,7.7))]; armor(37.9,31.1,4,-90); rubble(34.4,28.7,4,.5,6,.2)
quad((-16,36.9,3.99),(18.6,36.9,3.99),(18.6,40.05,3.99),(-16,40.05,3.99),'stone',(.62,.60,.76),div=1.2)      # the giant is fought with the camera outside the gallery's south wall: more floor there
stained(48.8,19.02,5.6,90,2.6,4.6,420); stained(44.2,19.02,6.0,90,1.2,3.4,150); stained(53.4,19.02,6.0,90,1.2,3.4,150)
for x in(42.2,46.2,51.4,55.4): shelf(x,19.02,4,90,2.0,.85,3.2)
for y in(23.0,25.4,34.6,37.0): shelf(56.98,y,4,180,2.0,.8,3.2)
for y in(22.4,37.6): shelf(40.62,y,4,0,2.0,.7,3.2)
for x,y in((42.0,20.6),(55.6,20.6),(42.0,39.4),(55.6,39.4)): pillar(x,y,4,7.6,.42,(.70,.66,.90))
for x in(44.2,53.4): vtorch(x,19.02,5.2,90,90)
vtorch(56.98,30.0+2.6,6.4,180,90); vtorch(56.98,30.0-2.6,6.4,180,90); vtorch(40.62,26.0,6.4,0,80); vtorch(40.62,34.0,6.4,0,80)
crystal(43.6,21.4,4,1.1,7); crystal(54.2,21.2,4,1.3,7); crystal(55.8,27.0,4,.8); crystal(41.6,28.0,4,.6); crystal(55.0,38.0,4,1.0,6)
with at(48.8,20.7,4):      # the desk under the window
    box((0,0,.82),(3.0,1.1,.10),'plank',(.60,.40,.34),rot=True,skip=''); box((0,.35,.42),(2.7,.08,.70),'plank',(.50,.34,.30),skip=''); [box((k*1.30,0,.40),(.22,.95,.78),'beam',(.8,.62,.58),skip='') for k in(-1,1)]; box((-.1,-.05,.89),(.62,.42,.05),'cloth',(.22,.12,.34)); [box((-.1+k*.15,-.05,.925),(.28,.38,.025),'paper',(1.1,1.05,.92)) for k in(-1,1)]; lathe([(.10,0),(.04,.05),(.03,.14),(.14,.20),(.17,.34),(.12,.47),(0,.52)],'brass',(1.0,.1,.87),12,(1.0,.8,.5)); solid(3.0,1.1)
crystal(47.6,20.6,4.87,.34,4); candle(49.3,20.9,4.87,1.2); candle(49.42,20.6,4.87,.8)
with at(53.6,34.8,4):      # brass rings that once showed the moons
    lathe([(.55,0),(.50,.08),(.12,.16),(.07,.9),(.12,1.0)],'brass',n=12,tint=(1.0,.8,.5)); lathe([(0,-.20),(.14,-.14),(.20,0),(.14,.14),(0,.20)],'far',(0,0,1.75),10,(.55,.35,1.1))
    for a_,rr in((20,.55),(70,.75),(-35,.95)):
        with tilt(a_,a_*.6,(0,0,1.75)): pipe([(cos(q)*rr,sin(q)*rr,1.75) for q in np.linspace(0,2*pi,25)],.022,'brass',5)
    post(.9)
stand(45.0,37.6,4,5,1.4); stand(52.4,37.9,4,5,1.4); stand(43.0,31.8+.6,4,3,1.2); ringlight(48.8,33.5,9.0,1.2,11.6,10,150)
PT.append(dict(p=(48.8,30,8.0),k=230,c=(.70,.55,1.),r=.6)); PT.append(dict(p=(48.8,30,4.5),k=60,c=VI,r=1.2)); AL.append(dict(p=(48.8,42,9),d=(0,-1,-.7),size=(14,3),k=380,c=(.70,.64,1)))
# ---- pillars let into the long bare walls, wherever nothing hangs or stands
for p,e,n,L,z,h,holes,t in WL:
    if L<3 or h<3: continue
    mid=p+e*L/2
    if (abs(mid[0])>8.9 and abs(mid[0])<9.1 and abs(mid[1]-12)<1) or (n[1]>.9 and abs(mid[1]-40)<.1) or (n[1]<-.9 and abs(mid[1]-41)<.1) or (n[1]<-.9 and abs(mid[1]-57)<.1): continue      # fights are filmed through these walls
    k=max(1,round(L/3.6))
    for i in range(k+1):
        best=None
        for o in(0,.3,-.3,.6,-.6,.9,-.9):
            a=min(max(L*i/k+o,.26),L-.26)
            if any(abs(a-q)<w/2+.75 for q,w,*_ in holes): continue
            if any(abs(np.dot(V(x,y)-p,n))<.7 and abs(np.dot(V(x,y)-p,e)-a)<w+.30 for x,y,w in DECO): continue
            best=a; break
        if best is None: continue
        c=p+e*best; P=lambda k_,o:(*(c+n*o),k_)
        beam(P(z,.10),P(z+h-.2,.10),.46,.20,'stone',(.92,.94,1.06),up=(*n,0)); beam(P(z,.13),P(z+.42,.13),.62,.28,'stone',DK,up=(*n,0)); beam(P(z+h-.62,.13),P(z+h-.24,.13),.62,.28,'stone',DK,up=(*n,0))
# ---- ceilings: boards on heavy beams, and the soft light that used to come from the open sky
for n_,(x0,x1,y0,y1,z,h,*_) in RM.items():
    y1_=y1; tp=z+h; quad((x0,y1,tp),(x1,y1,tp),(x1,y0,tp),(x0,y0,tp),'plank',(.62,.50,.46),div=2.4)
    w,d=x1-x0,y1-y0; big=n_=='hall'; b=.40 if big else .26; m=max(1,round((d if w<d else w)/(3.4 if big else 2.7)))
    for i in range(m+1):
        q=(i+.0)/m
        if w<d: y=y0+.16+(d-.32)*q; beam((x0,y,tp-b/2),(x1,y,tp-b/2),b*.85,b,'beam',(.78,.70,.72))
        else: x=x0+.16+(w-.32)*q; beam((x,y0,tp-b/2),(x,y1,tp-b/2),b*.85,b,'beam',(.78,.70,.72))
    if big:
        for x in(-6.6,0,6.6): [beam((x,y0+8*k_,tp-.52),(x,y0+8*k_+8,tp-.52),.42,.42,'beam',(.70,.62,.64)) for k_ in range(3)]
        for x in(-6.6,6.6):
            for y in(3.4,8.2): [beam((x,y+k_*1.5,tp-.7),(x,y+k_*.3,tp-2.0),.22,.22,'beam',(.74,.66,.68)) for k_ in(-1,1)]
    AL.append(dict(p=((x0+x1)/2,(y0+y1)/2,tp-(1.0 if big else .45)),d=(0,0,-1),size=(w*.86,d*.86),k=w*d*FILL,c=(.55,.64,1.)))
if 'GAPS' in os.environ:      # stand in every room and look everywhere: does any line of sight leave the building?
    vv=[];ff=[];nn=[]
    for f in F_:
        if f[2] in('leafc','tuft') : continue
        b0=len(vv); vv+=[tuple(q) for q in f[0]]; ff.append(tuple(range(b0,b0+len(f[0])))); nn.append(f[2])
    T_=BVHTree.FromPolygons(vv,ff); rr=np.random.default_rng(1); tot=0
    for n_,(x0,x1,y0,y1,z,h,*_) in RM.items():
        if n_[:3]=='set': continue
        esc=[]
        for _ in range(26000):
            o=V(rr.uniform(x0+.5,x1-.5),rr.uniform(y0+.5,y1-.5),z+rr.uniform(.3,h-.8)); o[2]=rr.uniform(4.3,8.6) if n_=='hall' and o[1]>12 else o[2]; d=nz(rr.normal(size=3)); q=Vector(o); hit=None
            for _k in range(12):
                hit=T_.ray_cast(q,Vector(d))
                if hit[0] is None: break
                g_=F_G[hit[2]] if False else None; nl=hit[1]
                if nl.dot(Vector(d))<0 or nn[hit[2]] in('cloth',): break
                q=hit[0]+Vector(d)*.002      # the back of a wall is not drawn, so you look through it
            if hit[0] is None: esc.append((o,d,np.array(q)))
        tot+=len(esc); print('GAP',n_,len(esc),[(np.round(o,1).tolist(),np.round(d,2).tolist(),'last',np.round(l,2).tolist()) for o,d,l in esc[:5]])
    print('GAPS total',tot); sys.stdout.flush(); os._exit(0)
def inside(X,Y,m=0):
    k=np.zeros(np.shape(X),bool)
    for x0,x1,y0,y1,*_ in RM.values(): k|=(X>x0+m)&(X<x1-m)&(Y>y0+m)&(Y<y1-m)
    for ax,c,a,w,z,h in DR: u,v=(X-c,Y-a) if ax=='x' else(Y-c,X-a); k|=(abs(u)<.45)&(abs(v)<w/2)
    return k
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); z=np.zeros(np.broadcast(X,Y).shape)+0.; up_=np.zeros_like(z,bool)
    for x0,x1,y0,y1,q,*_ in RM.values():
        if q: up_|=(X>x0-.4)&(X<x1+.4)&(Y>y0-.4)&(Y<y1+.4)
    up_|=(abs(X)<9.4)&(Y>19)&(Y<24.4); z=np.where(up_,4.,0.); st=(abs(X)<SW/2)&(Y>=SY0)&(Y<=SY1); return np.where(st,4*np.clip((np.floor((Y-SY0)/(SY1-SY0)*N)+1)/N,0,1),z)
finish('castle',dict(sky=(.42,.50,.80),sky_k=.45,exp=1.55,smooth=1.3,vk=1.4,block=lambda X,Y:~inside(X,Y),free=lambda X,Y:(abs(X)<SW/2-.35)&(Y>SY0-.6)&(Y<SY1+.6),area=[dict(a,k=a['k']*1.4) for a in AL],point=[dict(a,k=a['k']*1.9) for a in PT]),ext=(-29,-70,58,59),cell=.25,samples=32,size=2560,floor=H)
