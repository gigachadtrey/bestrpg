"""The way out: four long courses for the chase. 0 the king's long gallery, 1 the wine cellar, 2 the ramparts under the open sky, 3 the grand corridor.
Each runs 150 m to the north (+y); the first three end in a hall where the giant catches up. What lies in the way (beams, crates, barrels, knights) is put there by battle/flight.js.
s: metres along the course, u: metres to the right of its middle."""
import ast
from math import degrees,atan2,radians,cos,sin,pi
from worldkit import *
HERE=os.path.dirname(os.path.abspath(__file__))
C=(.80,.82,.95); DK=(.50,.52,.64); DECO=[]; PT=[]; AL=[]; VI=(.7,.4,1.)
# the small things (torches, banners, windows, armour...) are the castle's own
exec(compile(ast.Module([n for n in ast.parse(open(HERE+'/castle.py').read()).body if isinstance(n,ast.FunctionDef) and n.name not in('room','door','H','inside','wall')],[]),'castle.py','exec'))
Y0,L=-88.,150.; HALL=28.
bump=lambda s,a,b,h: h*ss(a,b,s)
LANES=[dict(cx=-78,hw=4.,h=5.6,x=lambda s:bump(s,42,60,3.2)-bump(s,96,116,5.0),z=lambda s:0.*s),
 dict(cx=-26,hw=3.6,h=4.3,x=lambda s:bump(s,22,44,6.5)-bump(s,58,82,11.)+bump(s,104,128,7.),z=lambda s:-bump(s,16,38,3.2)+bump(s,74,92,1.4)+bump(s,122,144,1.8)),
 dict(cx=26,hw=3.4,h=0,x=lambda s:-bump(s,34,56,7.)+bump(s,84,110,9.),z=lambda s:16.-bump(s,60,76,1.6)+bump(s,116,132,1.6)),
 dict(cx=78,hw=4.8,h=8.2,x=lambda s:0.*s,z=lambda s:0.*s)]
GAPS=[[],[],[[29,2.5],[52,2.7],[79,2.6],[112,2.7],[133,2.8]],[]]
def P(l,s): return V(l['cx']+float(l['x'](s)),Y0+s,float(l['z'](s)))
def th(l,s): e=.25; return atan2(-(float(l['x'](s+e))-float(l['x'](s-e))),2*e)      # how far the course has turned to the left
def Q(l,s,u,k=0.): p=P(l,s); a=th(l,s); return (p[0]+cos(a)*u,p[1]+sin(a)*u,p[2]+k)
def on(l,s,u=0,k=0.,turn=0): x,y,z=Q(l,s,u,k); return at(x,y,z,degrees(th(l,s))+turn)
def left(l,s,k,f,*a,d=.02,**kw): x,y,z=Q(l,s,-l['hw']+d,k); f(x,y,z,degrees(th(l,s)),*a,**kw)
def right(l,s,k,f,*a,d=.02,**kw): x,y,z=Q(l,s,l['hw']-d,k); f(x,y,z,degrees(th(l,s))+180,*a,**kw)
def strip(l,a,b,u0,u1,k,mat,t,div=2.4): quad(Q(l,a,u0,k),Q(l,a,u1,k),Q(l,b,u1,k),Q(l,b,u0,k),mat,t,div=div)
def side(l,a,b,s_,k0,k1,mat='stone',t=C,o=0.):
    u=s_*(l['hw']+o); q=(Q(l,b,u,k0),Q(l,a,u,k0),Q(l,a,u,k1),Q(l,b,u,k1)) if s_>0 else (Q(l,a,u,k0),Q(l,b,u,k0),Q(l,b,u,k1),Q(l,a,u,k1)); quad(*q,mat,t,div=2.4)
def along(l,a,b,u,k,w,h,mat,t): beam(Q(l,a,u,k),Q(l,b,u,k),w,h,mat,t)
def shell(l,fl='stone',ft=(.62,.62,.72),t=C,step=3.,ceil='plank',ct=(.62,.50,.46),beams=3.):
    n=round(L/step); hw,h=l['hw'],l['h']
    for i in range(n):
        a,b=i*step,(i+1)*step; strip(l,a,b,-hw,0,0,fl,ft); strip(l,a,b,0,hw,0,fl,ft)
        for s in(-1,1):
            side(l,a,b,s,0,h/2,t=t); side(l,a,b,s,h/2,h,t=t); along(l,a,b,s*(hw-.03),.16,.10,.32,'stone',DK); along(l,a,b,s*(hw-.05),h-.12,.16,.24,'beam',(.62,.58,.66))
        if ceil: quad(Q(l,b,-hw,h),Q(l,b,hw,h),Q(l,a,hw,h),Q(l,a,-hw,h),ceil,ct,div=2.4)
        if beams: beam(Q(l,a+.01,-hw,h-.14),Q(l,a+.01,hw,h-.14),.24,.28,'beam',(.78,.70,.72))
        AL.append(dict(p=Q(l,(a+b)/2,0,h-.45),d=(0,0,-1),size=(hw*1.6,step),k=hw*2*step*FILL,c=(.55,.64,1.)))
def rib(l,s,sd,h,w=.46):      # a flat pillar let into the wall
    for k0,k1,ww,dd in((0,h-.2,w,.20),(0,.42,w+.16,.30),(h-.62,h-.24,w+.16,.30)):
        with on(l,s,sd*(l['hw']-dd/2)): box((0,0,(k0+k1)/2),(dd,ww,k1-k0),'stone',DK if dd>.2 else (.92,.94,1.06),skip='')
def endwall(l,s,hole,h,hw,back=False,t=C):      # across the course, with an opening in the middle. back: seen from further on
    a,b=(-hw,hw); w,zt=hole; f=(lambda p,q,k0,k1:quad(Q(l,s,q,k0),Q(l,s,p,k0),Q(l,s,p,k1),Q(l,s,q,k1),'stone',t,div=2.4)) if back else (lambda p,q,k0,k1:quad(Q(l,s,p,k0),Q(l,s,q,k0),Q(l,s,q,k1),Q(l,s,p,k1),'stone',t,div=2.4))
    m=max(1,round((hw-w)/3))
    if hw-w>.05: [(f(-hw+(hw-w)*i/m,-hw+(hw-w)*(i+1)/m,0,h),f(w+(hw-w)*i/m,w+(hw-w)*(i+1)/m,0,h)) for i in range(m)]
    if h-zt>.05: f(-w,0,zt,h); f(0,w,zt,h)
    o=(.10 if back else -.10)
    for sd in(-1,1): beam(Q(l,s+o,sd*(w+.17),0),Q(l,s+o,sd*(w+.17),zt+.1),.36,.34,'stone',(1,1,1.08))
    beam(Q(l,s+o,-w-.44,zt+.17),Q(l,s+o,w+.44,zt+.17),.36,.36,'stone',(1,1,1.08))
FILL=1.15
def hall(l,h,fl='stone',ft=(.60,.60,.70),t=C,hw=8.6,roof=True):      # where it catches up
    e=dict(l,hw=hw,h=h); s0,s1=L,L+HALL; n=8; d=HALL/n
    if roof: endwall(e,s0+.01,(l['hw'] if l['h'] else 2.6,min(l['h'] or 4.6,h-.6)),h,hw,back=True,t=t)
    for i in range(n):
        a,b=s0+d*i,s0+d*(i+1)
        for j in range(4): strip(e,a,b,-hw+hw/2*j,-hw+hw/2*(j+1),0,fl,ft)
        if roof:
            for s in(-1,1): side(e,a,b,s,0,h/2,t=t); side(e,a,b,s,h/2,h,t=t); along(e,a,b,s*(hw-.03),.16,.10,.32,'stone',DK); along(e,a,b,s*(hw-.05),h-.12,.16,.24,'beam',(.62,.58,.66))
            for j in(0,1): quad(Q(e,b,-hw+hw*j,h),Q(e,b,hw*j,h),Q(e,a,hw*j,h),Q(e,a,-hw+hw*j,h),'plank',(.62,.50,.46),div=2.4)
            beam(Q(e,a+.01,-hw,h-.2),Q(e,a+.01,hw,h-.2),.34,.40,'beam',(.78,.70,.72)); AL.append(dict(p=Q(e,(a+b)/2,0,h-.6),d=(0,0,-1),size=(hw*1.7,d),k=hw*2*d*FILL,c=(.55,.64,1.)))
    if roof:
        endwall(e,s1,(1.7,3.8),h,hw,t=t); quad(Q(e,s1+.35,-1.7,0),Q(e,s1+.35,1.7,0),Q(e,s1+.35,1.7,3.8),Q(e,s1+.35,-1.7,3.8),'far',(.004,.004,.006))
    return e
def bars(l,s,u,k,r=.3,n=2):
    x,y,z=Q(l,s,u,k); [barrel(x,y+i*.72,z,1.0+.08*(i%2)) for i in range(n)]
for i,l in enumerate(LANES): l['i']=i
# ---------------------------------------------------------------- 0 the long gallery: daylight from the left, armour, a red carpet
G.append('act0'); PIV['act0']=[0.,0.,0.]; l=LANES[0]; shell(l); endwall(l,.02,(1.7,3.8),l['h'],l['hw'],back=True); quad(Q(l,-.3,1.7,0),Q(l,-.3,-1.7,0),Q(l,-.3,-1.7,3.8),Q(l,-.3,1.7,3.8),'far',(.004,.004,.006))
for i in range(50):
    a,b=i*3.,i*3.+3; strip(l,a,b,-1.3,1.3,.012,'cloth',(.52,.10,.15),3); [strip(l,a,b,s*1.18-.05,s*1.18+.05,.016,'cloth',(.86,.62,.24),3) for s in(-1,1)]
for i in range(25):
    s=3+i*6.
    for sd in(-1,1): rib(l,s,sd,l['h'])
    m=s+3
    if m>L-2: continue
    left(l,m,1.35,window,1.5,3.3,150)
    k=i%3
    if k==0: right(l,m,5.1,banner,1.3,3.0,torn=i%2==0)
    elif k==1: right(l,m,2.2,torch,90)
    else: right(l,m,0,armor,d=.42)
    if i%4==1: left(l,s+.9,0,armor,d=.42)
for s,u in((22,3.2),(57,-3.2),(88,3.3),(118,-3.3),(141,3.2)): x,y,z=Q(l,s,u); rubble(x,y,z,.8,8,.28)
for s in(30,78,126): x,y,z=Q(l,s,0,3.9); ringlight(x,y,z,.95,l['h']+z-3.9,8,120)
e=hall(l,7.6); [ (left(e,s,2.0,stained,1.8,4.2,260),right(e,s,2.0,stained,1.8,4.2,260)) for s in(L+5,L+14,L+23)]; [(left(e,s,2.4,torch,110),right(e,s,2.4,torch,110),rib(e,s,-1,7.6),rib(e,s,1,7.6)) for s in(L+9.5,L+18.5)]; [(left(e,s,0,armor,d=.42),right(e,s,0,armor,d=.42)) for s in(L+2.2,L+11.6,L+26)]; strip(e,L,L+HALL/2,-1.3,1.3,.012,'cloth',(.52,.10,.15),3); strip(e,L+HALL/2,L+HALL,-1.3,1.3,.012,'cloth',(.52,.10,.15),3)
x,y,z=Q(e,L+14,0,6.0); ringlight(x,y,z,1.5,7.6,12,260)
# ---------------------------------------------------------------- 1 the wine cellar: low, warm, ribs of stone
G[-1]='act1'; PIV['act1']=[0.,0.,0.]; l=LANES[1]; WT=(.90,.78,.74); shell(l,ft=(.56,.50,.50),t=WT,step=2.5,ceil='stone',ct=(.62,.54,.54),beams=0)
endwall(l,.02,(1.5,3.4),l['h'],l['hw'],back=True,t=WT); quad(Q(l,-.3,1.5,0),Q(l,-.3,-1.5,0),Q(l,-.3,-1.5,3.4),Q(l,-.3,1.5,3.4),'far',(.004,.004,.006))
for i in range(30):
    s=2.5+i*5.
    for sd in(-1,1): rib(l,s,sd,3.0,.5)
    a_,b_=Q(l,s,-l['hw']+.1),Q(l,s,l['hw']-.1); arch(a_[:2],b_[:2],a_[2]+1.9,a_[2]+4.12,.34,WT)
    m=s+2.5
    if m>L-2: continue
    k=i%4; F_l,F_r=(left,right) if i%2 else(right,left)
    F_l(l,m,2.1,torch,105); sd=1 if i%2 else -1
    if k in(0,2): F_r(l,m,0,shelf,2.6,.9,2.3)
    elif k==1:
        for j in(-.8,0,.8): x,y,z=Q(l,m+j,sd*(l['hw']-.45)); barrel(x,y,z,1.05)
        x,y,z=Q(l,m-.4,sd*(l['hw']-.45),.86); barrel(x,y,z,.95); x,y,z=Q(l,m+.42,sd*(l['hw']-.45),.86); barrel(x,y,z,.95)
    else: x,y,z=Q(l,m,sd*(l['hw']-.5)); crate(x,y,z,.8); crate(x,y+.85,z,.7); crate(x,y+.1,z+.8,.55)
e=hall(l,6.4,ft=(.56,.50,.50),t=WT); [(left(e,s,0,shelf,3.0,.9,3.0),right(e,s,0,shelf,3.0,.9,3.0),left(e,s+4.6,2.5,torch,130),right(e,s+4.6,2.5,torch,130),rib(e,s+2.4,-1,6.4),rib(e,s+2.4,1,6.4)) for s in(L+4,L+13,L+21.5)]
for s in(L+9.3,L+24.6):
    for sd in(-1,1): [barrel(*Q(e,s+j*.85,sd*7.9),1.25) for j in(-1,0,1)]
x,y,z=Q(e,L+14,0,5.0); ringlight(x,y,z,1.4,e['z'](L+14)+6.4,12,260)
# ---------------------------------------------------------------- 2 the ramparts: nothing above but sky, and pieces of the wall are gone
G[-1]='act2'; PIV['act2']=[0.,0.,0.]; l=LANES[2]; hw=l['hw']; OT=(.96,.94,.98); GP=GAPS[2]
cuts=[0.]; [cuts.extend((g,g+w)) for g,w in GP]; cuts.append(L)
for a,b in zip(cuts[::2],cuts[1::2]):
    n=max(1,round((b-a)/3)); 
    for i in range(n):
        p,q=a+(b-a)*i/n,a+(b-a)*(i+1)/n; strip(l,p,q,-hw,0,0,'stone',(.80,.79,.82)); strip(l,p,q,0,hw,0,'stone',(.80,.79,.82))
        for s in(-1,1):
            side(l,p,q,s,0,.92,t=OT); [quad(*(((Q(l,p,s*(hw+.55),k0),Q(l,q,s*(hw+.55),k0),Q(l,q,s*(hw+.55),k1),Q(l,p,s*(hw+.55),k1))) if s>0 else ((Q(l,q,s*(hw+.55),k0),Q(l,p,s*(hw+.55),k0),Q(l,p,s*(hw+.55),k1),Q(l,q,s*(hw+.55),k1)))),'stone',OT,div=2.4) for k0,k1 in((-5,.92),(-11,-5),(-19,-11))]
            u0,u1=(hw,hw+.55) if s>0 else(-hw-.55,-hw); strip(l,p,q,u0,u1,.92,'stone',(.90,.89,.94))
            m=(p+q)/2
            with on(l,m,s*(hw+.275),.92): box((0,0,.45),(.55,(q-p)*.55,.90),'stone',OT); box((0,0,.94),(.69,(q-p)*.55+.14,.10),'stone',DK)
            along(l,p,q,s*(hw-.04),.10,.08,.20,'stone',DK)
    for s,f in((a,1),(b,-1)):       # the broken ends
        if s in(0.,L): continue
        u=[-hw-.55,0,hw+.55]
        for u0,u1 in zip(u,u[1:]): 
            for k0,k1 in((-6,0),(-19,-6)): quad(*((Q(l,s,u0,k0),Q(l,s,u1,k0),Q(l,s,u1,k1),Q(l,s,u0,k1)) if f>0 else (Q(l,s,u1,k0),Q(l,s,u0,k0),Q(l,s,u0,k1),Q(l,s,u1,k1))),'stone',(.70,.68,.74),div=2.4)
        for u_ in np.arange(-hw,hw+.1,.62): x,y,z=Q(l,s+f*R.uniform(-.02,.10),u_+R.uniform(-.1,.1),-.26); rock(x,y,z,R.uniform(.40,.62),'stone',False,False)
        for sd in(-1,1): x,y,z=Q(l,s+f*.35,sd*(hw-.1),-.05); rock(x,y,z,.75,'stone',False,False)
def tower(s,len_=7.,h=5.2):       # the course goes straight through it
    e=dict(l,hw=hw,h=h); w=2.7
    for a in np.arange(s,s+len_-.01,len_/2):
        b=a+len_/2
        for sd in(-1,1): side(e,a,b,sd,0,h,t=OT,o=-(hw-w)); quad(*((Q(l,a,sd*5.2,-19),Q(l,b,sd*5.2,-19),Q(l,b,sd*5.2,h+2.2),Q(l,a,sd*5.2,h+2.2)) if sd>0 else (Q(l,b,sd*5.2,-19),Q(l,a,sd*5.2,-19),Q(l,a,sd*5.2,h+2.2),Q(l,b,sd*5.2,h+2.2))),'stone',OT,div=2.4)
        quad(Q(l,b,-w,4.4),Q(l,b,w,4.4),Q(l,a,w,4.4),Q(l,a,-w,4.4),'plank',(.62,.50,.46),div=2.4)
    endwall(l,s,(w,4.4),h+2.2,5.2,t=OT); endwall(l,s+len_,(w,4.4),h+2.2,5.2,back=True,t=OT)
    for sg in(s,s+len_):
        for u_ in np.arange(-4.6,4.7,1.84):
            with on(l,sg+(.3 if sg==s else -.3),u_,h+2.2): box((0,0,.45),(1.0,.6,.9),'stone',OT)
    for sd in(-1,1): x,y,z=Q(l,s+len_/2,sd*(w-.02),2.1); torch(x,y,z,degrees(th(l,s))+(0 if sd<0 else 180),130)
    x,y,z=Q(l,s-.12,0,h+2.0); banner(x,y,z,degrees(th(l,s))-90,1.5,2.4,torn=False)
for s in(16,66,120): tower(s)
def pole(s,sd,c=(.62,.12,.16)):
    x,y,z=Q(l,s,sd*(hw+.28),.9); beam((x,y,z),(x,y,z+4.6),.09,mat='beam'); [quad((x+.9*i/1,y+.08*i,z+4.5),(x+.9*(i+1),y+.08*(i+1)+.12*(i%2),z+4.45),(x+.9*(i+1),y+.08*(i+1)+.12*(i%2),z+3.3+.18*i),(x+.9*i,y+.08*i,z+3.2+.1*i),'cloth',c) for i in range(2)]
for i,s in enumerate((7,24,41,59,88,99,107,128,143)): pole(s,1 if i%2 else -1)
for s,u in((11,2.8),(45,-2.8),(93,2.9),(104,-2.8),(147,2.8)): x,y,z=Q(l,s,u); rubble(x,y,z,.7,8,.26)
# the platform at the end of it
e=dict(l,hw=8.6); hall(l,0,ft=(.80,.79,.82),t=OT,roof=False); zt=float(l['z'](L))
def rim(pts):
    for p,q in zip(pts,pts[1:]):
        p,q=V(*p),V(*q); d=q-p; n=max(1,round(np.hypot(*d)/2.6)); a_=degrees(atan2(d[1],d[0]))
        for i in range(n):
            m=p+d*(i+.5)/n; ln=np.hypot(*d)/n
            with at(m[0],m[1],zt,a_): box((0,.0,.46),(ln,.55,.92),'stone',OT); box((0,0,1.37),(ln*.55,.55,.90),'stone',OT); box((0,0,1.86),(ln*.55+.14,.69,.10),'stone',DK); quad((ln/2,.27,-19),(-ln/2,.27,-19),(-ln/2,.27,0),(ln/2,.27,0),'stone',OT,div=2.4)
c=l['cx']+float(l['x'](L)); W_=8.85; ya,yb=Y0+L,Y0+L+HALL; rim([(c-hw-.3,ya),(c-W_,ya),(c-W_,yb),(c+W_,yb),(c+W_,ya),(c+hw+.3,ya)][::-1])
for x_,y_ in((-7.9,ya+1),(7.9,ya+1),(-7.9,yb-1),(7.9,yb-1)): lathe([(1.5,0),(1.5,3.4),(1.7,3.6),(1.7,4.1),(0,4.1)],'stone',(c+x_,y_,zt),12,OT); lathe([(1.95,4.1),(0,7.4)],'cloth',(c+x_,y_,zt),12,(.34,.20,.30))
# the castle behind it, and the country round about
for dx,dy,r,h_ in((-24,20,5.,16),(-30,52,6.5,24),(-22,86,4.6,14),(-34,118,7.,20),(-20,146,4.2,17),(-26,176,6.,26)):
    x,y=l['cx']+dx,Y0+dy; lathe([(r,0),(r,h_+4),(r*1.18,h_+5),(r*1.18,h_+7),(r*.9,h_+7)],'stone',(x,y,0),14,OT); lathe([(r*1.3,h_+7),(0,h_+7+r*2.0)],'cloth',(x,y,0),14,(.32,.18,.26))
    for a in np.arange(5)*1.25: lathe([(.5,0),(.5,1.6),(0,1.9)],'far',(x+cos(a)*r*.93,y+sin(a)*r*.93,h_-2),6,(.10,.11,.16))
for y0_ in range(0,190,24): quad((l['cx']-27,Y0+y0_,0),(l['cx']-27,Y0+y0_+24,0),(l['cx']-27,Y0+y0_+24,12),(l['cx']-27,Y0+y0_,12),'stone',OT,div=2.4); 
lathe([(0,0),(420,0)],'far',(l['cx'],0,-1.5),36,(.30,.42,.20))
for i in range(90):
    a=R.uniform(0,2*pi); d=R.uniform(170,390); h_=R.uniform(10,38)*(d/300); lathe([(h_*R.uniform(2.4,3.6),0),(h_*1.7,h_*.45),(h_*.7,h_*.85),(0,h_)],'far',(l['cx']+cos(a)*d,sin(a)*d,-2),9,tuple(np.array((.26,.38,.24))*(1-d/600)+np.array((.42,.52,.66))*(d/600)))
for i in range(150):
    a=R.uniform(-1.2,1.2); d=R.uniform(26,120); x,y=l['cx']+cos(a)*d,sin(a)*d*1.0; h_=R.uniform(4,8); lathe([(h_*.30,h_*.18),(h_*.22,h_*.5),(0,h_)],'far',(x,y,-1.5),6,(.13*R.uniform(.8,1.2),.26*R.uniform(.8,1.2),.12))
# ---------------------------------------------------------------- 3 the grand corridor, and the front door at the end of it
G[-1]='act3'; PIV['act3']=[0.,0.,0.]; l=LANES[3]; shell(l,beams=6. and 3.); hw=l['hw']
endwall(l,.02,(2.0,4.4),l['h'],hw,back=True); quad(Q(l,-.3,2.0,0),Q(l,-.3,-2.0,0),Q(l,-.3,-2.0,4.4),Q(l,-.3,2.0,4.4),'far',(.004,.004,.006))
for i in range(50): a,b=i*3.,i*3.+3; strip(l,a,b,-1.5,1.5,.012,'cloth',(.56,.09,.13),3); [strip(l,a,b,s*1.36-.06,s*1.36+.06,.016,'cloth',(.90,.66,.26),3) for s in(-1,1)]
for i in range(19):
    s=4+i*8.
    for sd in(-1,1): x,y,z=Q(l,s,sd*(hw-.42)); pillar(x,y,z,l['h'],.36)
    x0,x1=Q(l,s,-hw+.4),Q(l,s,hw-.4); arch(x0[:2],x1[:2],5.4,7.9,.36)
    m=s+4
    if m>L-3: continue
    k=i%2; [f(l,m,3.0,stained,1.7,3.9,230) if (k^j) else f(l,m,7.3,banner,1.6,4.4,torn=False) for j,f in enumerate((left,right))]; [f(l,m-2.3,2.3,torch,95) for f in(left,right)]; [f(l,m+1.6,0,armor,d=.45) for f in((left,right)[k],)]
for s in(24,56,88,120): x,y,z=Q(l,s,0,5.0); ringlight(x,y,z,1.3,z+3.2,10,190)
endwall(l,L,(1.7,4.0),l['h'],hw); quad(Q(l,L+.3,-1.7,0),Q(l,L+.3,1.7,0),Q(l,L+.3,1.7,4.0),Q(l,L+.3,-1.7,4.0),'far',(1.9,1.9,1.8)); AL.append(dict(p=Q(l,L-.1,0,2.2),d=(0,-1,-.12),size=(3.2,3.6),k=1500,c=(1,.97,.90)))
G.pop()
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); z=np.zeros(np.broadcast(X,Y).shape); s=Y-Y0
    for l in LANES: z=np.where(abs(X-l['cx']-l['x'](s))<l['hw']+6,l['z'](np.clip(s,0,L)),z)
    return z
def inside(X,Y):
    s=Y-Y0; k=np.zeros(np.shape(X),bool)
    for l in LANES: d=abs(X-l['cx']-l['x'](np.clip(s,0,L))); k|=(s>.2)&(s<L)&(d<l['hw']-.1); k|=(s>=L)&(s<L+HALL-.2)&(d<8.4) if l['i']<3 else False
    return k
info=[dict(hw=l['hw'],h=l['h'],gaps=GAPS[l['i']],p=[[round(c,3) for c in(q[0],q[2],-q[1])] for q in(P(l,s) for s in range(0,int(L+HALL)+1))]) for l in LANES]
if os.environ.get('LOOKAT')=='count': print(len(F_),len(PT),len(AL)); sys.exit()
finish('flight',dict(sun=(.62,-.36,.62),sun_k=3.6,sun_c=(1,.88,.70),soft=2.,sky=(.46,.60,.95),sky_k=.75,exp=1.9,smooth=1.1,vk=1.4,block=lambda X,Y:~inside(X,Y),free=inside,area=[dict(a,k=a['k']*1.4) for a in AL],point=[dict(a,k=a['k']*1.9) for a in PT],extra=dict(lanes=info,len=L,hall=HALL)),ext=(-92,-90,92,92),cell=.5,samples=24,size=2560,floor=H)
