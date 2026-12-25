"""The village in its green valley. South = the hero's house and the lower lane, middle = plaza with the great fork fountain and bell tower, then the river, the mill and the gate to the mountain road."""
from worldkit import *
EXT=(-58,-48,58,72)
yr=lambda x:21.5+2.0*np.sin(np.asarray(x)*.085)          # river centre line
trail=lambda y:3.2*np.sin((np.asarray(y)-34)*.11)*ss(34,46,np.asarray(y))
def H(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); r=np.maximum(np.maximum((np.abs(X)-31)/15,(-31-Y)/13),(Y-39)/16); n=fbm(X,Y,.11)
    hill=ss(0,1.25,r)*(5.5+6.5*n)+np.clip(r-1,0,3)*2.2; up=1.5*ss(27,40,Y)+3.6*ss(38,72,Y); path=np.exp(-((X-trail(Y))/4.2)**2)*ss(30,40,Y); h=hill*(1-path*.93)+up+(n-.5)*.35*ss(.0,.25,r)
    d=np.abs(Y-yr(X)); bank=ss(3.6,2.3,d); return h*(1-bank)+(-1.75)*bank
LANE=lambda X,Y:np.minimum.reduce([np.where(np.abs(X)<27,np.abs(Y+16.5),np.hypot(np.abs(X)-27,Y+16.5))/2.3,np.where((Y>-17)&(Y<40),np.abs(X),99)/2.6,np.hypot(X,Y-4)/11.2])
STEPS=[]     # solid stairs for the game: middle x,z, direction of the width, half width, half depth, top
DOORS=[]     # (x,y) of steps, for the little paths
def road(X,Y):
    n=(fbm(X,Y,.9)-.5); q=LANE(X,Y)+n*.34; cob=ss(1.06,.92,q); t=np.abs(X-trail(Y))/2.0+n*.5; tr=ss(1.15,.8,t)*(Y>34)
    d=np.maximum(ss(1.45,1.05,q)*.9,tr); 
    for x,y,x2,y2 in DOORS: vx,vy=x2-x,y2-y; k=np.clip(((X-x)*vx+(Y-y)*vy)/(vx*vx+vy*vy),0,1); d=np.maximum(d,ss(1.2,.75,np.hypot(X-x-k*vx,Y-y-k*vy)/.85+n*.6))
    d=np.maximum(d,ss(4.2,3.2,np.abs(Y-yr(X))+n)); f=ss(1.05,.95,np.maximum(np.abs(X-13)/7.2,np.abs(Y+27)/4.6)+n*.12); d=np.maximum(d,f)
    return cob*(np.abs(Y-yr(X))>2.4),d*(1-cob),0*X
# ------------------------------------------------------------------ houses
def window(x,z,w=.9,h=1.15,lit=False,shut=(.52,.70,.66),box_=False,y=0):
    quad((x-w/2,y-.05,z),(x+w/2,y-.05,z),(x+w/2,y-.05,z+h),(x-w/2,y-.05,z+h),None,art='winlit' if lit else 'win')
    for s in(-1,1): box((x+s*(w/2+.05),y-.06,z+h/2),(.11,.13,h+.2),'beam')
    box((x,y-.06,z+h+.05),(w+.3,.15,.12),'beam',rot=True); box((x,y-.12,z-.05),(w+.36,.26,.08),'beam',rot=True)
    if shut:
        for s in(-1,1): box((x+s*(w/2+.34),y-.07,z+h/2),(.44,.06,h+.06),'plank',shut); [box((x+s*(w/2+.34),y-.11,z+h*q),(.46,.03,.08),'plank',tuple(np.array(shut)*.7),rot=True) for q in(.18,.82)]
    if box_: box((x,y-.30,z-.12),(w+.1,.26,.22),'plank',(.8,.66,.58)); [blob((x+q*w*.32,y-.31,z+.05),(.20,.15,.13),'bloom',1,.25) for q in(-1,0,1)]
def doorway(x,z=0,art='door',name=None,steps=2,lampp=True):
    f=lambda:quad((x-.48,-.07,z),(x+.48,-.07,z),(x+.48,-.07,z+2.05),(x-.48,-.07,z+2.05),None,art=art)
    if name:
        quad((x-.5,-.04,z),(x+.5,-.04,z),(x+.5,-.04,z+2.1),(x-.5,-.04,z+2.1),'iron',(.25,.2,.2))
        with dyn(name,(x-.48,-.07,z)): f()
    else: f()
    for s in(-1,1): box((x+s*.56,-.09,z+1.06),(.17,.20,2.16),'beam')
    box((x,-.09,z+2.18),(1.42,.22,.18),'beam',rot=True)
    for k in range(steps):      # k=0 is the landing at the door; every step stands on the ground, lower ones further out
        y1=.55+.32*k; t=z*(1-k/steps); box((x,-y1/2,t/2-.15),(1.5,y1,t+.3),'stone'); c=M[0]@V(x,-y1/2,t)+M[1]; a=M[0]@V(1,0,0); STEPS.append([round(float(q),3) for q in(c[0],-c[1],a[0],-a[1],.75,y1/2,c[2])])
    # little pent roof on brackets
    a,b=z+2.36,z+2.86; quad((x-.95,-1.0,a),(x+.95,-1.0,a),(x+.95,-.02,b),(x-.95,-.02,b),'roof',(.80,.56,.48)); quad((x+.95,-1.0,a-.06),(x-.95,-1.0,a-.06),(x-.95,-.02,b-.06),(x+.95,-.02,b-.06),'plank'); box((x,-1.0,a-.03),(1.95,.07,.12),'beam',rot=True)
    for s in(-1,1): beam((x+s*.78,-.04,z+1.75),(x+s*.78,-.85,a-.02),.09); beam((x+s*.78,-.02,b-.12),(x+s*.78,-.98,a-.02),.08)
    if lampp: beam((x+.86,-.02,z+1.72),(x+.86,-.24,z+1.72),.035,mat='iron'); lathe([(.04,0),(.075,.04),(.09,.22),(.03,.27)],'glow',(x+.86,-.26,z+1.42),6,(1.1,.86,.5)); lathe([(.12,0),(.02,.10)],'iron',(x+.86,-.26,z+1.68),6)
def side(L,z0,z1,bays,wall,timber,shut,lit,mat='plaster',art='door',name=None,base=False):
    """one storey of one wall, seen from outside, x from 0 to L; a letter per bay: w window, W wide window, d door, x cross brace, / and \\ braces, . plain"""
    n=len(bays); bw=L/n; h=z1-z0; quad((0,0,z0),(L,0,z0),(L,0,z1),(0,0,z1),mat,wall,div=1.6,off=(R.random(),R.random()))
    for i in range(n+1): 
        if timber: box((min(max(i*bw,.09),L-.09),-.035,(z0+z1)/2),(.18,.11,h),'beam')
    if timber: box((L/2,-.045,z0+.09),(L+.1,.14,.18),'beam',rot=True); box((L/2,-.045,z1-.09),(L+.1,.14,.18),'beam',rot=True)
    for i,b in enumerate(bays):
        x=(i+.5)*bw; q=bw/2-.09
        if b in'wW': window(x,z0+(.85 if h<2.9 else 1.0),min(bw-.9,1.5) if b=='W' else min(.9,bw-.62),1.15,R.random()<lit,shut if bw>1.75 and b=='w' else None,b=='w' and R.random()<.65)
        if b=='d': doorway(x,z0,art,name)
        if timber:
            if b in'x/': beam((x-q,-.03,z0+.15),(x+q,-.03,z1-.15),.13,.09,up=(0,1,0),caps=False)
            if b in'x\\': beam((x-q,-.034,z1-.15),(x+q,-.034,z0+.15),.13,.09,up=(0,1,0),caps=False)
            if b in'wW' and h>2.3: beam((x-q,-.03,z0+.45),(x+q,-.03,z0+.45),.10,.08,up=(0,1,0),caps=False)
def house(x,y,r,w,d,floors,sides,z=0,base=.45,jet=.28,pitch=50,wall=(1,1,1),wall2=None,roof=(.86,.50,.40),shut=(.52,.70,.66),lit=.25,ground='plaster',art='door',name=None,chim=None,dorm=(),gable='w'):
    """w runs along the ridge; sides = (front, right, back, left), each a list of bay strings per storey"""
    with at(x,y,z,r):
        box((0,0,base/2-.4),(w+.16,d+.16,base+.8),'stone'); z0=base; W_,D_=w,d
        for f,h in enumerate(floors):
            if f: W_+=2*jet; D_+=2*jet; [box((sx*(W_/2-.12) if q==0 else -W_/2+.12+(W_-.24)*k/7,sy*(D_/2-.2) if q else 0,z0-.10),(.16,.5,.18) if q else (.5,.16,.18),'beam') for q in(1,) for sy in(-1,1) for sx in(1,) for k in range(8)]; box((0,0,z0-.05),(W_-.02,D_-.02,.12),'plank',skip='')
            tb=not(ground=='stone' and f==0); mt=ground if f==0 else 'plaster'; wl=wall if f==0 or not wall2 else wall2
            for k,(L,rr,ox,oy) in enumerate(((W_,0,-W_/2,-D_/2),(D_,90,W_/2,-D_/2),(W_,180,W_/2,D_/2),(D_,-90,-W_/2,D_/2))):
                with at(ox,oy,0,rr): side(L,z0,z0+h,sides[k][f],wl if mt=='plaster' else (1,1,1),tb,shut,lit,mt,art,name)
            z0+=h
        # roof
        oe,og=.55,.45; T_=np.tan(radians(pitch)); rz=z0+D_/2*T_; ez=z0-oe*T_; n=max(3,round(W_/1.6)); xs=np.linspace(-W_/2-og,W_/2+og,n+1); sag=lambda q:-.13*sin(pi*(q+W_/2+og)/(W_+2*og)); th=.16
        for i in range(n):
            a,b=xs[i],xs[i+1]
            for s in(-1,1):
                P=[(a,s*(D_/2+oe),ez+th),(b,s*(D_/2+oe),ez+th),(b,0,rz+th+sag(b)),(a,0,rz+th+sag(a))]; Q=[(p[0],p[1],p[2]-th) for p in P]; u0,u1=(a/2.0,b/2.0); L=hypot(D_/2+oe,rz-ez)/2.0
                if s>0: P=[P[1],P[0],P[3],P[2]]; Q=[Q[1],Q[0],Q[3],Q[2]]; u0,u1=-u1,-u0
                face(P,[(u0,0),(u1,0),(u1,-L),(u0,-L)],'roof',roof); quad(Q[1],Q[0],Q[3],Q[2],'plank',(.7,.62,.58)); quad(Q[0],Q[1],P[1],P[0],'beam')
            pipe([(a,0,rz+th+sag(a)+.0),(b,0,rz+th+sag(b)+.0)],.13,'roof',6,tuple(np.array(roof)*.9),False)
        for e in(xs[0],xs[-1]):
            for s in(-1,1): beam((e,s*(D_/2+oe),ez+th/2),(e,0,rz+th/2+sag(e)),.09,.30); 
            box((e,0,rz-.15),(.10,.14,.75),'beam')
        k=int(W_/.7)
        for i in range(k+1):
            for s in(-1,1): beam((-W_/2+W_*i/k,s*(D_/2-.02),z0-.10),(-W_/2+W_*i/k,s*(D_/2+oe-.03),ez-.02+.0),.09,.12)
        for s in(-1,1):      # gable walls
            with at(s*W_/2,0,0,90*s):
                gz=rz-z0; tri((-D_/2,0,z0),(D_/2,0,z0),(0,0,rz),'plaster',wall2 or wall); quad((-D_/2,-.045,z0),(D_/2,-.045,z0),(D_/2,-.045,z0+.18),(-D_/2,-.045,z0+.18),'beam',rot=True)
                for q in(-.5,0,.5): box((q*D_*.5,-.03,z0+gz*(1-abs(q))*.5),(.15,.10,gz*(1-abs(q))-.05),'beam') if q or gable!='w' else None
                box((0,-.035,z0+gz*.52),(D_*.48,.10,.14),'beam',rot=True)
                if gable=='w' and gz>1.9: window(0,z0+.35,.8,.95 if gz<3 else 1.1,R.random()<lit,shut if D_>5.5 else None,True)
        for dx in dorm:       # dormers on the front slope
            zc=z0+.55; yc=-(D_/2)*(1-.55/(D_/2*T_))
            with at(dx,yc-.10,0):
                dd=1.35/T_+.2; quad((-.65,0,zc),(.65,0,zc),(.65,0,zc+1.25),(-.65,0,zc+1.25),'plaster',wall2 or wall); tri((-.65,0,zc+1.25),(.65,0,zc+1.25),(0,0,zc+1.95),'plaster',wall2 or wall); window(0,zc+.18,.72,.92,R.random()<lit,None,True)
                [box((s*.65,-.02,zc+.62),(.13,.13,1.3),'beam') for s in(-1,1)]; back=(rz-zc-1.95)/T_ if 0 else 2.1
                for s in(-1,1):
                    q=[(s*.65,0,zc),(s*.65,1.4,zc),(s*.65,1.4,zc+1.25),(s*.65,0,zc+1.25)]; quad(*(q if s>0 else [q[1],q[0],q[3],q[2]]),'plaster',wall2 or wall); p=[(s*.95,-.35,zc+.98),(s*.95,back,zc+.98),(0,back,zc+2.08),(0,-.35,zc+2.08)]; quad(*(p if s>0 else [p[1],p[0],p[3],p[2]]),'roof',roof); beam((s*.95,-.35,zc+.93),(0,-.35,zc+2.03),.07,.20)
        if chim:
            cx,cy=chim; zt=rz+.95; zb=z0-.2; box((cx,cy,(zb+zt)/2),(.85,.72,zt-zb),'stone'); box((cx,cy,zt+.06),(1.02,.88,.16),'stone',(.86,.84,.84)); [lathe([(.13,0),(.11,.34),(.15,.36),(.12,.40)],'plaster',(cx+s*.2,cy,zt+.12),8,(.86,.50,.36)) for s in(-1,1)]; c=M[0]@V(cx,cy,zt+.6)+M[1]; SMOKE.append([round(float(c[0]),2),round(float(c[2]),2),round(float(-c[1]),2)])
        solid(w+.3,d+.3)
SMOKE=[]
def hanging(x,y,z,r,art,h=0):
    with at(x,y,z,r): beam((0,0,0),(0,-1.15,0),.07,mat='iron'); beam((0,0,.5),(0,-.95,.03),.035,mat='iron'); [beam((0,-y_,0),(0,-y_,-.12),.02,mat='iron') for y_ in(.35,.95)]; [quad((0,-.25,-.92),(0,-1.05,-.92),(0,-1.05,-.12),(0,-.25,-.12),None,art=art),quad((.05,-1.05,-.92),(.05,-.25,-.92),(.05,-.25,-.12),(.05,-1.05,-.12),None,art=art)]; box((.025,-.65,-.52),(.045,.82,.82),'plank')
CREAM,OCH,ROSE,BLUE,SAGE=(1,1,1),(1.02,.88,.66),(1.0,.82,.74),(.84,.92,.98),(.88,.94,.80); TER,SLA,MOS,PLU=(.95,.54,.42),(.52,.64,.80),(.62,.74,.58),(.72,.54,.66)
# hero's home: small, blue roof, blue door
house(-13,-9.6,0,8,6.4,[2.6,2.0],[['wdw','/w\\'],['.w','w.'],['w.w','www'],['w.','.w']],wall=CREAM,roof=SLA,shut=(.46,.62,.74),art='doorblue',name='homedoor',chim=(-2.6,1.3),lit=.0,dorm=()); DOORS.append((-13,-13.2,-13,-15.6))
house(-26,-9.4,0,7.4,6.6,[2.7,2.2],[['dww','x.x'],['w.','ww'],['...','w.w'],['.w','ww']],wall=OCH,wall2=CREAM,roof=TER,shut=(.62,.44,.36),chim=(2.2,1.2),art='doorgreen'); DOORS.append((-28.4,-13.2,-28.4,-15.6))
# the inn
house(12.6,-8.6,0,11,7.6,[2.9,2.5],[['wwdww','w/w\\w'],['w.w','www'],['w...w','wwwww'],['w.w','www']],wall=ROSE,wall2=CREAM,roof=TER,ground='stone',chim=(3.6,1.5),dorm=(-2.7,2.7),lit=.5,art='doorgreen',name='inndoor',jet=.35); DOORS.append((12.6,-12.9,12.6,-15.6)); hanging(9.2,-12.8,4.0,0,'inn')
house(26.4,-9.2,0,7,6.2,[2.6],[['w.dw'],['w.'],['w..w'],['.w']],wall=SAGE,roof=MOS,shut=(.70,.62,.42),chim=(-2,1.1),pitch=54); DOORS.append((27.3,-12.6,27.3,-15.6))
# round the plaza
house(-16.4,5.2,90,8.6,7,[2.8,2.3],[['WdW','/w.w\\'],['w.w','ww.'],['....','wwww'],['.w.','w.w']],wall=CREAM,wall2=OCH,roof=PLU,shut=(.42,.56,.52),chim=(2.4,1.6),lit=.3,dorm=(0,)); hanging(-12.4,8.4,3.9,90,'shop')
house(17.2,2.4,-90,8.8,7.2,[2.9,2.2],[['Wd.','x.w.x'],['...','w.w'],['w.w.','wwww'],['w.','ww.']],wall=(.95,.92,.88),wall2=ROSE,roof=SLA,ground='stone',chim=(-2.6,.8),lit=.35); hanging(13.1,5.6,4.0,-90,'smith')
house(-12.2,15.2,58,6.6,6,[2.6,2.0],[['wdw','x.x'],['w.','ww'],['w.w','w.w'],['.w','ww']],wall=BLUE,wall2=CREAM,roof=TER,shut=(.74,.40,.34),chim=(-1.8,1.2),art='doorblue')
# north bank: mill and cottage
house(11.2,28.4,180,7.6,6.2,[2.7,2.2],[['w.d','x.w'],['.w','ww'],['...','w.w'],['w.','ww']],wall=CREAM,roof=MOS,ground='stone',chim=(2.4,-1.0),z=.12); DOORS.append((8.7,32.2,2.4,32.4))
house(-11.4,30.2,72,6.6,5.6,[2.6],[['wdw'],['w.'],['w.w'],['.w']],wall=OCH,roof=PLU,shut=(.42,.58,.50),chim=(-1.8,1),pitch=55,z=.35); DOORS.append((-7.6,29,-2.2,30))
# ------------------------------------------------------------------ bell tower
with at(9.6,15.0,0,0):
    box((0,0,.3),(5.0,5.0,1.4),'stone'); 
    for k in range(4):
        with at(0,0,0,90*k): b,t=2.15,1.85; quad((-b,-b,1),(b,-b,1),(t,-t,9.4),(-t,-t,9.4),'stone',(1.04,1,.95),div=1.4); [beam((s*b,-b,1),(s*t,-t,9.4),.34,.34,'stone',(.80,.78,.80)) for s in(-1,)]; box((0,-2.05,5.0),(4.0,.16,.22),'stone',(.8,.78,.8)); 
        with at(0,0,0,90*k): window(0,3.0,.7,1.3,False,None,y=-2.09); quad((-.85,-1.99,6.6),(.85,-1.99,6.6),(.85,-1.96,8.3),(-.85,-1.96,8.3),None,art='clock')
    with at(0,-2.17): doorway(0,1.0,'door',steps=3)
    box((0,0,9.55),(4.5,4.5,.34),'beam'); box((0,0,9.78),(4.2,4.2,.12),'plank')
    for a in(-1,1):
        for b in(-1,1): box((a*1.75,b*1.75,11.2),(.28,.28,2.8),'beam')
    for k in range(4):
        with at(0,0,0,90*k): beam((-1.75,-1.75,10.5),(1.75,-1.75,10.5),.10,.12); [box((q*.5,-1.75,10.15),(.07,.07,.7),'beam') for q in range(-3,4)]; beam((-1.7,-1.75,11.7),(-.9,-1.75,12.5),.12); beam((1.7,-1.75,11.7),(.9,-1.75,12.5),.12); beam((-1.9,-1.75,12.6),(1.9,-1.75,12.6),.22,.24)
    with dyn('bell',(0,0,12.35)): lathe([(.80,0),(.74,.08),(.60,.42),(.50,.85),(.40,1.05),(.12,1.16)],'copper',(0,0,10.95),16,(1.35,1.18,.80)); lathe([(.12,1.16),(.40,1.05),(.72,.08)][::1],'copper',(0,0,10.93),16,(.6,.45,.3)); beam((-1.0,0,12.22),(1.0,0,12.22),.2); pipe([(0,0,12.0),(0,0,11.0)],[.03,.03],'iron'); lathe([(0,0),(.12,.08),(.10,.18),(0,.22)],'iron',(0,0,10.86),8)
    for k in range(4):
        with at(0,0,0,90*k): quad((-2.45,-2.45,12.62),(2.45,-2.45,12.62),(1.05,-1.05,14.5),(-1.05,-1.05,14.5),'roof',SLA); tri((-1.05,-1.05,14.5),(1.05,-1.05,14.5),(0,0,18.2),'roof',SLA); quad((2.45,-2.45,12.58),(-2.45,-2.45,12.58),(-1.8,-1.8,12.7),(1.8,-1.8,12.7),'plank'); beam((-2.45,-2.45,12.62),(-1.05,-1.05,14.5),.14); beam((-1.05,-1.05,14.5),(0,0,18.2),.12)
    pipe([(0,0,18.0),(0,0,19.0)],.05,'copper'); [pipe([(0,0,18.9),(s*.22,0,19.05),(s*.24,0,19.9)],.035,'copper',6) for s in(-1,1)]; lathe([(0,0),(.13,.18),(0,.5)],'glow',(0,0,19.2),6,(.5,1.5,1.4))
    pipe([(2.25,-1.4,0),(2.25,-1.4,6.2),(2.1,-1.2,6.8),(1.9,-1.1,6.9)],.11,'copper',8); pipe([(2.28,-1.0,0),(2.28,-1.0,3.8),(2.28,-1.4,4.4)],.07,'copper',6); solid(5.0,5.0)
# ------------------------------------------------------------------ fountain: a giant tuning fork holding a singing crystal
with at(0,4):
    lathe([(3.0,0),(3.0,.16),(2.62,.18),(2.62,.55),(2.78,.60),(2.78,.72),(2.36,.72),(2.34,.30),(0,.28)],'stone',n=16,smooth=False); quad_=[(2.36*cos(t),2.36*sin(t),.58) for t in np.linspace(0,2*pi,17)]; [face([(0,0,.58),quad_[i],quad_[i+1]],[(0,0),(quad_[i][0]/3,quad_[i][1]/3),(quad_[i+1][0]/3,quad_[i+1][1]/3)],'water') for i in range(16)]
    lathe([(.95,.3),(.95,.9),(.70,1.0),(.62,1.55),(.80,1.68),(.80,1.80),(0,1.82)],'stone',n=10,smooth=False)
    lathe([(.30,1.8),(.34,1.95),(.16,2.10),(.14,2.55),(.24,2.68)],'copper',n=10,tint=(1.3,1.14,.84)); 
    for s in(-1,1): pipe([(0,0,2.62),(s*.34,0,2.74),(s*.50,0,3.05),(s*.50,0,3.6),(s*.47,0,5.1)],[.17,.17,.15,.13,.10],'copper',8,(1.3,1.14,.84)); lathe([(.10,0),(.05,.10),(0,.12)],'copper',(s*.47,0,5.1),8,(1.3,1.14,.84))
    with dyn('crystal',(0,0,4.0)): lathe([(0,0),(.24,.34),(.20,.80),(0,1.25)],'glow',(0,0,3.42),6,(.55,1.55,1.45),smooth=False)
    for k in range(4): a=k*pi/2+pi/4; pipe([(.72*cos(a),.72*sin(a),1.35),(1.0*cos(a),1.0*sin(a),1.42),(1.12*cos(a),1.12*sin(a),1.30)],.055,'copper',6)
    post(3.05)
for k in range(4):
    a=k*pi/2+pi/4
    with at(6.6*cos(a),4+6.6*sin(a),0,np.degrees(a)): 
        box((0,0,.16),(1.5,2.9,.32),'stone'); [blob((.05,q,.42),(.52,.55,.26),'bloom',1,.3) for q in(-.85,0,.85)]; solid(1.5,2.9)
for a in(0,pi/2,pi,1.5*pi):
    for s in(-1,1): q=a+s*.36; bench(5.2*cos(q),4+5.2*sin(q),0,np.degrees(q)-90)
# market
def stall(x,y,r,foods,c=(1,1,1)):
    with at(x,y,0,r):
        [box((a*1.3,b*.75,1.15 if b<0 else 1.3),(.09,.09,2.3 if b<0 else 2.6),'beam') for a in(-1,1) for b in(-1,1)]; quad((-1.6,-1.25,2.12),(1.6,-1.25,2.12),(1.6,.95,2.72),(-1.6,.95,2.72),'stripe',c); quad((1.6,-1.25,2.09),(-1.6,-1.25,2.09),(-1.6,.95,2.69),(1.6,.95,2.69),'stripe',tuple(np.array(c)*.8))
        for i in range(8): a,b=-1.6+.4*i,-1.2+.4*i; face([(a,-1.25,2.12),(b,-1.25,2.12),((a+b)/2,-1.26,1.84)][::1],[(a/1.6,0),(b/1.6,0),((a+b)/3.2,.2)],'stripe',c)
        box((0,-.35,.42),(2.6,.9,.84),'plank',(.86,.8,.74)); 
        for i,f in enumerate(foods):
            with at(-.86+i*.86,-.42,.98,0): 
                a=.40; box((0,0,0),(.8,.72,.20),'plank'); quad((-a+.04,-.30,.11),(a-.04,-.30,.11),(a-.04,.30,.16),(-a+.04,.30,.16),None,art=f)
        solid(2.8,1.5)
stall(-6.9,12.4,28,('apple','green','gold')); stall(-9.6,-1.9,118,('bread','gold','bread'),(.72,.92,1.3)); stall(9.8,-1.4,-112,('green','apple','green'),(.85,1.25,.8)); crate(-5.0,13.2,0,.6,None,'apple'); crate(-9.2,.6,0,.6,None,'bread'); barrel(-8.6,12.9); sack(-10.9,-3.4); sack(-11.3,-2.8)
# smithy lean-to
# the alley behind the inn: lamp, crates, barrels and a line of washing between the walls
lathe([(.04,0),(.085,.04),(.10,.24),(.03,.30)],'glow',(15.2,-4.42,2.35),6,(1.1,.86,.5)); lathe([(.13,0),(.02,.11)],'iron',(15.2,-4.42,2.64),6); beam((15.2,-4.8,2.78),(15.2,-4.40,2.78),.04,mat='iron')
crate(18.9,-4.35,0,.75); crate(19.6,-4.3,0,.6); crate(18.95,-4.35,.75,.5,None,None,False); barrel(19.5,-2.75,0,1.); barrel(18.8,-2.45,0,.85); sack(18.3,-4.45,0,.9); barrel(13.9,-4.45,0,.9)
fence([(20.3,-4.7),(20.3,-2.0)],1.5)
pipe([(17.4,-4.75,3.15),(17.35,-3.4,2.92),(17.3,-2.05,3.15)],.014,'cloth',4)
for i,(c,w_,h_) in enumerate((((.92,.95,1.0),.62,.80),((.86,.56,.44),.50,.62),((1,.95,.82),.60,.85))):
    a=-4.45+i*.76; quad((17.36,a,2.95-h_),(17.40,a+w_,2.95-h_),(17.36,a+w_,2.98),(17.38,a,3.0),'cloth',c); quad((17.38,a+w_,2.95-h_),(17.34,a,2.95-h_),(17.36,a,3.0),(17.34,a+w_,2.98),'cloth',c)
with at(17.0,8.6):
    [box((a*3.2,2.0,1.2),(.18,.18,2.4),'beam') for a in(-1,0,1)]; quad((3.7,2.5,2.42),(-3.7,2.5,2.42),(-3.7,-1.8,3.24),(3.7,-1.8,3.24),'roof',SLA); quad((-3.7,2.5,2.27),(3.7,2.5,2.27),(3.7,-1.8,3.09),(-3.7,-1.8,3.09),'plank'); beam((-3.6,2.0,2.24),(3.6,2.0,2.24),.20,.22)
    beam((-3.74,2.52,2.345),(3.74,2.52,2.345),.07,.20); [beam((a*3.70,2.55,2.335),(a*3.70,-1.8,3.165),.09,.22) for a in(-1,1)]; [beam((-3.2+i*.8,2.42,2.225),(-3.2+i*.8,-1.8,3.03),.09,.12) for i in range(9)]; [beam((a*3.2,1.98,1.55),(a*2.55,1.98,2.18),.09) for a in(-1,1)]
    box((1.6,-.6,.5),(1.5,1.2,1.0),'stone'); quad((.95,-1.1,1.01),(2.25,-1.1,1.01),(2.25,-.1,1.01),(.95,-.1,1.01),'flame',(1.9,.7,.25)); box((1.6,-1.1,2.1),(1.3,.5,2.2),'stone'); solid(1.6,1.4,1.6,-.6)
    lathe([(.28,0),(.24,.42),(0,.42)],'bark',(-.9,.3,0),8); box((-.9,.3,.54),(.26,.42,.22),'iron',(1.3,1.3,1.4)); box((-.9,.3,.70),(.24,.74,.12),'iron',(1.6,1.6,1.7)); post(.4,-.9,.3); barrel(-2.6,.2); barrel(-2.5,1.0,0,.9); crate(2.9,1.1,0,.6); [beam((3.35,-1.0+i*.18,.02),(3.45,-1.0+i*.18,1.5),.035,mat='iron') for i in range(5)]
# weapon stall beside the forge, open toward the plaza
def blade(p,q,w=.07,c=(1.5,1.55,1.7)):
    p,q=V(*p),V(*q); d=nz(q-p); beam(p+(q-p)*.24,p+(q-p)*.90,w,.022,'iron',c); beam(p+(q-p)*.90,q,w*.55,.02,'iron',c); beam(p,p+(q-p)*.21,.035,mat='bark'); n=nz(np.cross(d,V(0,1,0))); beam(p+(q-p)*.225-n*.10,p+(q-p)*.225+n*.10,.035,.04,'brass')
st_=R.bit_generator.state
with at(12.6,11.6,0,-62):
    [box((a*1.45,b*.75,1.2 if b<0 else 1.35),(.10,.10,2.4 if b<0 else 2.7),'beam') for a in(-1,1) for b in(-1,1)]; sc_=(.62,.70,1.05); quad((-1.75,-1.25,2.22),(1.75,-1.25,2.22),(1.75,.95,2.82),(-1.75,.95,2.82),'stripe',sc_); quad((1.75,-1.25,2.19),(-1.75,-1.25,2.19),(-1.75,.95,2.79),(1.75,.95,2.79),'stripe',(.5,.56,.84)); quad((-1.75,-1.25,1.98),(1.75,-1.25,1.98),(1.75,-1.25,2.22),(-1.75,-1.25,2.22),'stripe',sc_)
    box((0,.78,1.15),(2.8,.05,1.9),'plank',(.72,.66,.62),skip=''); beam((-1.4,.70,1.75),(1.4,.70,1.75),.05,.07); beam((-1.4,.70,.95),(1.4,.70,.95),.05,.07)
    for i in range(6): blade((-1.1+i*.44,.66,2.02-.05*(i%2)),(-1.1+i*.44,.66,.72+.06*(i%3)),.075+.03*(i%2))
    box((0,-.42,.45),(2.8,.75,.90),'plank',(.86,.80,.74)); box((0,-.42,.93),(2.95,.88,.06),'beam',rot=True); quad((-.9,-.80,.965),(.9,-.80,.965),(.9,-.06,.965),(-.9,-.06,.965),'cloth',(.55,.20,.22))
    blade((-.75,-.62,1.0),(.62,-.52,1.0),.10); blade((.72,-.28,1.0),(-.55,-.22,1.0),.08,(1.6,1.4,1.0)); [lathe([(.075,-.03),(.095,-.03),(.095,.03),(.075,.03),(.075,-.03)],'iron',(1.12+.05*k,-.55+.22*k,1.0),10,(1.5,1.5,1.6)) for k in(0,1)]; box((-1.15,-.42,1.02),(.34,.42,.13),'bark',(1.3,1.0,.8))
    quad((-.40,-1.29,1.52),(.40,-1.29,1.52),(.40,-1.29,2.20),(-.40,-1.29,2.20),None,art='smith'); [beam((s*.36,-1.27,2.18),(s*.36,-1.27,2.34),.02,mat='iron') for s in(-1,1)]; box((0,-1.26,1.86),(.86,.03,.74),'plank',skip='f'); solid(3.0,1.7)
R.bit_generator.state=st_
# ------------------------------------------------------------------ river: banks, bridge, water
xs=np.arange(-58,58.1,2.)
for a,b in zip(xs,xs[1:]):
    ya,yb=float(yr(a)),float(yr(b)); quad((a,ya-3.4,-.52),(b,yb-3.4,-.52),(b,yb+3.4,-.52),(a,ya+3.4,-.52),'water')
    if abs((a+b)/2)<30:
        for s in(-1,1):
            p,q=(a,ya+s*2.75),(b,yb+s*2.75); l=[(p[0],p[1],-1.9),(q[0],q[1],-1.9),(q[0],q[1],.10),(p[0],p[1],.10)]; quad(*(l if s>0 else [l[1],l[0],l[3],l[2]]),'stone',(.92,.90,.90)); p2,q2=(a,ya+s*3.35),(b,yb+s*3.35); t=[(p[0],p[1],.10),(q[0],q[1],.10),(q2[0],q2[1],.10),(p2[0],p2[1],.10)]; quad(*(t if s>0 else [t[1],t[0],t[3],t[2]]),'stone'); t=[(p2[0],p2[1],-.3),(q2[0],q2[1],-.3),(q2[0],q2[1],.10),(p2[0],p2[1],.10)]; quad(*([t[1],t[0],t[3],t[2]] if s>0 else t),'stone')
yb0=float(yr(0)); arc=lambda q:.02+.78*(1-(q/4.6)**2)
ys=np.linspace(-4.6,4.6,9)
for a,b in zip(ys,ys[1:]):
    za,zb=arc(a),arc(b); quad((-2,yb0+a,za),(2,yb0+a,za),(2,yb0+b,zb),(-2,yb0+b,zb),'cobble'); walk((-2.05,yb0+a,za),(2.05,yb0+a,za),(2.05,yb0+b,zb),(-2.05,yb0+b,zb))
    for s in(-1,1):
        x=2.0*s; ua,ub=[-.1-1.6*max(0,1-(q/2.9)**2)**.5*0-(0 if abs(q)<2.9 else 1.6)-.0+(.95*max(0,1-(q/2.9)**2)**.5-.95 if abs(q)<2.9 else 0) for q in(a,b)]
        o=x+s*.32; l=[(o,yb0+a,ua),(o,yb0+b,ub),(o,yb0+b,zb+.78),(o,yb0+a,za+.78)]; quad(*(l if s>0 else [l[1],l[0],l[3],l[2]]),'stone'); l=[(x,yb0+a,za),(x,yb0+b,zb),(x,yb0+b,zb+.78),(x,yb0+a,za+.78)]; quad(*([l[1],l[0],l[3],l[2]] if s>0 else l),'stone'); beam((x+s*.16,yb0+a,za+.84),(x+s*.16,yb0+b,zb+.84),.46,.14,'stone',(.86,.84,.86),caps=False)
    quad((2.3,yb0+a,.12*0+za-.35),(-2.3,yb0+a,za-.35),(-2.3,yb0+b,zb-.35),(2.3,yb0+b,zb-.35),'stone',(.8,.8,.8))
for s in(-1,1):
    with at(s*2.16,yb0): solid(.42,9.4)
    for e in(-1,1): box((s*2.18,yb0+e*4.75,.55),(.6,.6,1.3),'stone',(.9,.88,.9)); lathe([(.12,0),(.17,.10),(.13,.34),(.03,.42)],'glow',(s*2.18,yb0+e*4.75,1.2),6,(1.1,.86,.5)); 
    with at(s*2.18,yb0+4.75): solid(.7,.7)
    with at(s*2.18,yb0-4.75): solid(.7,.7)
def river_block(X,Y): return (np.abs(Y-yr(X))<3.45)|((np.maximum(np.maximum((np.abs(X)-31)/15,(-31-Y)/13),(Y-39)/16)>.16)&~((Y>38)&(np.abs(X-trail(Y))<2.1)))|(Y>50)
with at(11.2,float(yr(11.2))+1.3,.0):       # mill wheel
    with dyn('wheel',(0,0,.75)):
        for y in(-.45,.45): [beam((1.95*cos(a),y,.75+1.95*sin(a)),(1.95*cos(a+pi/6),y,.75+1.95*sin(a+pi/6)),.10,.16) for a in np.arange(12)*pi/6]; [beam((0,y,.75),(1.95*cos(a),y,.75+1.95*sin(a)),.10) for a in np.arange(6)*pi/3]
        for a in np.arange(12)*pi/6: quad((1.7*cos(a),-.5,.75+1.7*sin(a)),(1.7*cos(a),.5,.75+1.7*sin(a)),(2.25*cos(a),.5,.75+2.25*sin(a)),(2.25*cos(a),-.5,.75+2.25*sin(a)),'plank'); quad((1.7*cos(a),.5,.75+1.7*sin(a)-.03),(1.7*cos(a),-.5,.75+1.7*sin(a)-.03),(2.25*cos(a),-.5,.75+2.25*sin(a)-.03),(2.25*cos(a),.5,.75+2.25*sin(a)-.03),'plank',(.7,.7,.7))
        beam((0,-.6,.75),(0,2.6,.75),.24)
# copper resonator by the mill: tank, dome, gauges and pipes
with at(4.6,28.6,.12):
    lathe([(1.15,0),(1.15,.30),(1.0,.34),(1.0,1.9),(1.08,1.94),(1.08,2.08),(.92,2.3),(.55,2.62),(.2,2.75)],'copper',n=14); lathe([(1.22,0),(1.22,.16),(1.1,.2)],'stone',n=14); [pipe([(s*.2,0,2.7),(s*.2,0,3.4),(s*.26,0,4.5)],[.06,.06,.045],'copper',6,(1.3,1.14,.84)) for s in(-1,1)]; lathe([(0,0),(.14,.2),(0,.62)],'glow',(0,0,3.5),6,(.55,1.55,1.45)); lathe([(.24,0),(.24,.06),(0,.06)],'copper',(0,-1.02,1.35),12,ax='y'); quad((-.16,-1.10,1.19),(.16,-1.10,1.19),(.16,-1.10,1.51),(-.16,-1.10,1.51),None,art='clock')
    pipe([(1.0,.2,.7),(1.7,.2,.7),(2.0,.2,.9),(2.0,.2,1.8),(2.9,.2,1.9)],.13,'copper',8); pipe([(.3,-1.0,.5),(.3,-1.6,.4),(.3,-2.6,.2),(.3,-3.6,-.9)],.12,'copper',8); post(1.3)
# ------------------------------------------------------------------ gate to the mountain road
gx,gy=0.,38.; gz=float(H(gx,gy))
with at(gx,gy,gz):
    for s in(-1,1): box((s*2.7,0,.5),(1.0,1.0,1.2),'stone'); box((s*2.7,0,2.4),(.34,.34,3.2),'beam'); beam((s*2.7,0,2.9),(s*1.7,0,3.9),.16); lathe([(.05,0),(.10,.06),(.13,.38),(.03,.46)],'glow',(s*1.6,0,3.05),6,(1.1,.86,.5)); lathe([(.17,0),(.02,.14)],'iron',(s*1.6,0,3.48),6)
    beam((-3.5,0,4.0),(3.5,0,4.0),.30,.34); beam((-3.1,0,3.55),(3.1,0,3.55),.18,.22); quad((-3.7,-.75,4.1),(3.7,-.75,4.1),(3.7,0,4.75),(-3.7,0,4.75),'roof',TER); quad((3.7,.75,4.1),(-3.7,.75,4.1),(-3.7,0,4.75),(3.7,0,4.75),'roof',TER); box((0,-.14,3.05),(1.0,.08,1.0),'plank'); quad((-.5,-.19,2.55),(.5,-.19,2.55),(.5,-.19,3.55),(-.5,-.19,3.55),None,art='mount')
    for s in(-1,1): 
        with at(s*2.7,0): solid(1.1,1.1)
for s in(-1,1): fence([(s*3.4,38),(s*6.4,38.3),(s*9.4,39.4),(s*12.6,41.5)],1.0,lambda x,y:float(H(x,y)))
# ------------------------------------------------------------------ gardens, clutter, green
F0=lambda x,y:float(H(x,y))
fence([(-17.6,-12.6),(-17.6,-14.0),(-14.6,-14.0)]); fence([(-11.4,-14.0),(-8.4,-14.0),(-8.4,-12.6)]); [bush(x,-13.35,0,.62,'bloom' if i%2 else 'leaf') for i,x in enumerate((-16.9,-16.1,-15.2,-10.8,-10.0,-9.2))]; barrel(-8.5,-7.4,0,.95); crate(-8.35,-8.6,0,.55)
box((-17.9,-8.2,.55),(1.1,2.2,1.1),'hay' if 0 else 'bark'); [lathe([(.13,0),(.13,.9),(0,.9)],'bark',(-18.0+.9*0+.0,-9.2+.3*i,.15+.27*j),7,(1.15,1,.9),ax='x') for j in range(4) for i in range(7)]
with at(-17.9,-8.2): solid(1.2,2.4)
fence([(5.4,-22.0),(20.6,-22.0)]); fence([(5.4,-22.0),(5.4,-32)]); fence([(20.6,-22.0),(20.6,-32)])
for i in range(12):
    for j in range(4): a,b=6.6+i*1.16,-23.4-j*2.1; blob((a+R.uniform(-.1,.1),b+R.uniform(-.1,.1),.20),(.30,.30,.26),'leaf',1,.35,tv((1.05,1.1,.8) if j%2 else (.8,1.,.95),.1)); 
with at(13,-27): solid(15,10)
def scarecrow():     # stuffed shirt and trousers on a cross of poles; faces -y
    B=(.86,.74,.52); st=lambda c,n,l,d,sp=.10:[beam(V(*c)+V(R.uniform(-1,1),R.uniform(-1,1),0)*.03,V(*c)+V(*d)*l*R.uniform(.7,1.15)+V(*R.uniform(-1,1,3))*sp,.016,mat='hay',tint=tv((1.15,1.05,.75),.12)) for _ in range(n)]
    beam((0,.05,-.2),(.02,.05,1.98),.085); beam((-.70,.03,1.46),(.70,.03,1.49),.055)
    # trousers, one knee patched, straw where the feet would be
    for a,t in((-1,(.40,.46,.62)),(1,(.38,.44,.60))):
        with at(*(a*.10,0,.92)),tilt(0,a*-5): lathe([(.075,-.60),(.098,-.57),(.092,-.40),(.105,-.28),(.098,-.16),(.128,.02),(.10,.08)],'cloth',(0,0,0),9,t)
        st((a*.15,0,.34),9,.17,(a*.15,0,-1),.05); lathe([(.099,0),(.108,.03),(.099,.06)],'cloth',(a*.148,0,.345),9,(.30,.34,.46))
    box((-.122,-.099,.63),(.11,.02,.12),'cloth',(.86,.52,.36))
    # shirt: round belly, sagging hem, rope belt
    lathe([(.205,.84),(.225,.87),(.185,.955),(.215,1.06),(.225,1.20),(.205,1.36),(.165,1.47),(.075,1.545),(.06,1.56)],'cloth',(0,0,0),12,(.80,.34,.28)); lathe([(.188,.93),(.212,.945),(.212,.968),(.188,.985)],'hay',(0,0,0),12,(.95,.80,.55)); [beam((.03,-.205,.955),(.03+q*.05,-.225,.80-abs(q)*.03),.022,mat='hay',tint=(.95,.8,.55)) for q in(-1,1)]
    for k in range(3): lathe([(.0,0),(.020,.004),(.018,.014),(0,.016)],'plaster',(0,-.226+.006*k,1.08+.12*k),7,(1,.92,.7),ax='y')
    box((.115,-.196,1.21),(.12,.03,.12),'cloth',(.94,.80,.42)); [beam((.115+q*.055,-.214,1.21-.05),(.115+q*.055,-.214,1.21+.05),.007,mat='cloth',tint=(.3,.2,.2)) for q in(-1,1)]
    st((.0,-.17,.86),8,.13,(0,-.35,-1),.09)
    # sleeves sag from the cross pole, cuffs tied, fingers of straw
    for a in(-1,1):
        P=[V(a*.13,.0,1.44),V(a*.32,-.01,1.485),V(a*.52,-.01,1.455),V(a*.68,-.01,1.475)]
        pipe([V(a*.06,.0,1.40),V(a*.20,.0,1.445),V(a*.36,-.01,1.462),V(a*.52,-.01,1.452),V(a*.68,-.01,1.475)],.094,'cloth',9,(.80,.34,.28)); lathe([(.0,-.10),(.10,-.07),(.125,0),(.10,.07),(0,.10)],'cloth',(a*.155,0,1.415),9,(.80,.34,.28)); box((a*.42,-.094,1.45),(.10,.02,.09),'cloth',(.46,.56,.74) if a>0 else (.90,.72,.38))
        pipe([V(a*.655,-.01,1.474),V(a*.69,-.01,1.476)],.088,'hay',8,(.95,.80,.55)); st((a*.69,0,1.48),15,.21,(a,-.05,-.25),.10)
    # sack head: button eyes, stitched grin, carrot nose
    with at(*(0,0,1.56)),tilt(0,-8):
        lathe([(.055,0),(.095,.02),(.150,.09),(.168,.18),(.158,.27),(.105,.345),(0,.37)],'cloth',(0,0,0),12,B); lathe([(.062,-.012),(.088,0),(.088,.022),(.062,.034)],'hay',(0,0,0),10,(.95,.80,.55)); st((0,0,.0),10,.12,(0,-.4,-1),.12)
        for a,q in((-.062,.030),(.062,.036)): lathe([(0,0),(q,.004),(q*.9,.016),(0,.018)],'iron',(a,-.166,.215),9,(.5,.45,.5),ax='y'); [beam((a-.015,-.186,.215-b*.015),(a+.015,-.186,.215+b*.015),.007,mat='cloth',tint=(.9,.8,.6)) for b in(-1,1)]
        beam((0,-.160,.170),(.01,-.30,.150),.045,mat='cloth',tint=(1.1,.52,.20)); M_=[V(-.085,-.143,.125),V(-.045,-.150,.092),V(0,-.152,.080),V(.045,-.150,.092),V(.085,-.143,.125)]; [beam(p,q,.010,mat='cloth',tint=(.25,.16,.14)) for p,q in zip(M_,M_[1:])]; [beam(p+V(0,-.006,-.018),p+V(0,-.006,.018),.007,mat='cloth',tint=(.25,.16,.14)) for p in M_]
        box((.10,-.128,.28),(.07,.02,.06),'cloth',(.52,.66,.70),rz=30)
        # straw hat, brim warped, crown bent over
        n=14; ring=lambda r_,z_,w:[V(cos(2*pi*i/n)*r_,sin(2*pi*i/n)*r_,z_+w*sin(4*pi*i/n+.6)) for i in range(n)]; A_,B_=ring(.150,.292,.0),ring(.325,.268,.030)
        for i in range(n): j=(i+1)%n; quad(A_[i],B_[i],B_[j],A_[j],'hay',(1.02,.88,.62)); quad(A_[j]-V(0,0,.014),B_[j]-V(0,0,.014),B_[i]-V(0,0,.014),A_[i]-V(0,0,.014),'hay',(.72,.60,.42))
        lathe([(.158,.268),(.150,.36),(.120,.43)],'hay',(0,0,0),12,(1.04,.90,.64)); lathe([(.162,.275),(.158,.318)],'cloth',(0,0,0),12,(.34,.46,.62))
        with at(*(0,0,.43)),tilt(0,24): lathe([(.112,-.07),(.122,-.01),(.095,.06),(.045,.125),(0,.14)],'hay',(0,0,0),12,(1.0,.86,.60))
        st((.13,0,.27),7,.10,(1,0,-.8),.06); st((-.13,0,.27),7,.10,(-1,0,-.8),.06)
    # scarf with a loose end
    lathe([(.085,1.535),(.128,1.55),(.128,1.585),(.09,1.60)],'cloth',(0,0,0),11,(.96,.78,.34)); quad((.03,-.135,1.30),(.12,-.225,1.30),(.115,-.13,1.56),(.04,-.13,1.56),'cloth',(.92,.72,.30)); quad((.12,-.226,1.30),(.03,-.136,1.30),(.04,-.131,1.56),(.115,-.131,1.56),'cloth',(.8,.62,.28))
    # a crow that is not impressed
    with at(-.50,.0,1.555,60): D=(.16,.15,.20); blob((0,0,.085),(.055,.105,.06),'cloth',2,.05,D); blob((0,-.10,.155),(.042,.048,.042),'cloth',2,.04,D); beam((0,-.14,.15),(0,-.205,.138),.022,mat='iron',tint=(.9,.8,.5)); beam((0,.08,.075),(0,.215,.045),.06,.014,'cloth',D); [beam((q*.02,0,.04),(q*.025,-.01,-.01),.009,mat='iron') for q in(-1,1)]; [blob((q*.034,-.118,.168),(.007,.008,.008),'plaster',1,0,(1.4,1.2,.7)) for q in(-1,1)]
rs_=R.bit_generator.state
with at(13.5,-24.3,0,180-14): scarecrow()
R.bit_generator.state=rs_
# windmill on the south rise
with at(-20,-29,float(H(-20,-29)),153):     # sails and door look at the village; world.js turns the sails about the same heading
    lathe([(2.6,-.6),(2.5,.6),(1.75,6.6),(1.8,6.8)],'plaster',n=12,smooth=False); lathe([(2.72,-.6),(2.64,.5),(2.5,.56)],'stone',n=12,smooth=False); lathe([(2.15,6.7),(1.6,7.9),(.7,8.7),(0,8.95)],'roof',n=12,tint=TER,smooth=False)
    for a in(-90,30,150):
        with at(0,0,0,a+90): window(0,3.4,.6,.9,False,None,y=-2.12)
    with at(0,-2.45): doorway(0,.3,'door',steps=1)
    with dyn('sails',(0,-2.5,7.1)):
        beam((0,-2.9,7.1),(0,-1.2,7.2),.28)
        for k in range(4):
            a=k*pi/2+.5; u,v=V(cos(a),0,sin(a)),V(-sin(a),0,cos(a)); c=V(0,-2.6,7.1); beam(c,c+u*4.7,.12); quad(c+u*1.0,c+u*4.6,c+u*4.6+v*1.05,c+u*1.0+v*1.05,'cloth'); quad(c+u*4.6+(0,.03,0),c+u*1.0+(0,.03,0),c+u*1.0+v*1.05+(0,.03,0),c+u*4.6+v*1.05+(0,.03,0),'cloth',(.8,.8,.8)); [beam(c+u*q+(0,-.02,0),c+u*q+v*1.05+(0,-.02,0),.05) for q in(1.0,2.2,3.4,4.6)]; beam(c+u*1.0+v*1.05,c+u*4.6+v*1.05,.05)
    post(2.8)
# lamps, barrels, a cart, washing line, bunting
for x,y,r in((-3.1,-13.6,0),(3.1,-19.6,180),(-19.6,-13.7,-90),(20.2,-13.8,-90),(-8.4,-3.6,45),(8.4,-3.0,135),(-9.3,9.6,-45),(3.4,16.0,180),(-3.4,16.0,0),(-3.4,27.6,0),(3.0,33.6,180),(-22,-19.4,90)): lamp(x,y,F0(x,y),r)
barrel(6.6,-13.2); barrel(7.3,-13.5,0,.85); barrel(6.95,-13.3,.0,.9) if 0 else None; crate(17.6,-13.2,0,.7); crate(18.3,-13.4,0,.55); crate(17.7,-13.2,.7,.5,None,None,False); sack(16.8,-13.6); pot(-14.2,-13.3,0,1.,'b'); pot(-11.8,-13.3,0,1.,'b'); pot(11.2,-13.0,0,1.1,'b'); pot(14.0,-13.0,0,1.1,'b'); pot(-12.4,3.0,0,1.1); pot(-12.4,7.6,0,1.1,'b'); pot(13.0,-.2,0,1.); barrel(12.9,6.6)
with at(-24.5,-19.6,0,14):    # hay cart
    cart(); st_=R.bit_generator.state; blob((.0,0,1.12),(1.0,.52,.5),'hay' ,2,.18); R.bit_generator.state=st_; R.random(47)
    solid(2.6,1.7)
with at(-21.2,-3.6):
    [box((a,0,1.0),(.1,.1,2.0),'beam') for a in(-2.2,2.2)]; pipe([(-2.2,0,1.92),(0,0,1.74),(2.2,0,1.92)],.015,'cloth',4); [post(.2,a,0) for a in(-2.2,2.2)]
    for i,(c,w,h) in enumerate((((1,1,1),.9,1.0),((.62,.78,.92),.55,.75),((1.0,.72,.62),.6,.8),((1,.95,.8),.8,.95))): a=-1.7+i*.98; z=1.86-.10*(1-((a+w/2)/2.2)**2); quad((a,-.02,z-h),(a+w,.05,z-h),(a+w,0,z),(a,0,z),'cloth',c); quad((a+w,.07,z-h),(a,0,z-h),(a,.02,z),(a+w,.02,z),'cloth',c)
def bunting(p,q,drop=1.0,n=15):
    p,q=V(*p),V(*q); P=[p+(q-p)*t-V(0,0,drop*4*t*(1-t)) for t in np.linspace(0,1,n+1)]; pipe(P,.014,'cloth',3); cs=[(1.0,.42,.34),(1.0,.86,.52),(.52,.80,.86),(1,1,.96),(.68,.84,.56)]
    for i in range(n): a,b=P[i]+(P[i+1]-P[i])*.12,P[i]+(P[i+1]-P[i])*.88; c=(a+b)/2-V(0,0,.42); face([a,b,c],[(0,0),(.5,0),(.25,.5)],'cloth',cs[i%5])
bunting((-12.3,3.0,5.0),(-.5,4,5.2),.9); bunting((.5,4,5.2),(13.0,1.4,5.2),.9); bunting((-9.6,13.4,4.6),(7.4,13.0,7.4),1.6,20); bunting((-9.0,-12.9,4.2),(7.0,-12.4,5.0),1.1,18)
# trees and undergrowth, kept off the roads
TREES=[(-7.2,-10.2,1.),(5.2,-8.0,.9),(-20.4,-5.6,1.05),(20.2,-5.2,.95),(-6.2,-22.4,1.1),(-27.5,2.0,1.1),(-24,12.5,1.15),(26.5,3.0,1.05),(25.5,12.8,1.1),(17.5,16.6,.95),(-18.6,24.8 if 0 else 14.2,.9),(-20.5,29.6,1.1),(20.4,30.2,1.1),(-4.8,34.6,.8),(5.4,35.6,.85),(25,-21.5,1.),(28.5,-27,1.1),(-31,-15,1.1),(31.5,-13.5,1.05),(-11.5,-24.5,1.),(0.5,-24.5,.95)]
for x,y,s in TREES: tree(x,y,F0(x,y),s)
pts=[]
for _ in range(9000):
    x,y=R.uniform(-56,56),R.uniform(-46,70); r=max((abs(x)-31)/15,(-31-y)/13,(y-39)/16)
    if r<.05 or abs(x-float(trail(y)))<5.2 and y>30 or abs(y-float(yr(x)))<4.6 or any((x-a)**2+(y-b)**2<(3.1 if r<.8 else 2.5)**2 for a,b in pts): continue
    if len(pts)>165: break
    pts.append((x,y))
for x,y in pts: tree(x,y,F0(x,y),R.uniform(.95,1.45),True,(R.uniform(.72,1.05),R.uniform(.86,1.05),R.uniform(.7,.95)))
for _ in range(60):
    x,y=R.uniform(-33,33),R.uniform(-30,40)
    if LANE(x,y)<1.5 or abs(y-float(yr(x)))<4.2: continue
    c=[abs((x-q[1])*q[3]+(y-q[2])*q[4])-q[5]<.7 and abs(-(x-q[1])*q[4]+(y-q[2])*q[3])-q[6]<.7 if q[0]=='b' else hypot(x-q[1],y-q[2])<q[3]+.7 for q in COL]
    if any(c) or any(hypot(x-(a+c_)/2,y-(b+d)/2)<2 for a,b,c_,d in DOORS): continue
    bush(x,y,F0(x,y),R.uniform(.7,1.2),'leaf',(R.uniform(.8,1.1),1,.9))
for _ in range(9000):
    x,y=R.uniform(-36,36),R.uniform(-34,46); q=float(LANE(x,y)); k=min(1,.10+.9*ss(1.9,1.25,q))
    if q<1.16 or R.random()>k*.32 or abs(y-float(yr(x)))<3.5 or (abs(x-13)<7.6 and abs(y+27)<5) or any(abs((x-c[1])*c[3]+(y-c[2])*c[4])<c[5]+.05 and abs(-(x-c[1])*c[4]+(y-c[2])*c[3])<c[6]+.05 for c in COL if c[0]=='b') or (y>34 and abs(x-float(trail(y)))<1.6): continue
    tuft(x,y,F0(x,y),R.uniform(.22,.46))
for s in(-1,1):
    for x in np.arange(-29,29.1,3.3):
        if abs(x)>3.2 and not(s>0 and 7<x<15): rock(x+R.uniform(-.9,.9),float(yr(x))+s*R.uniform(1.7,2.3),-.75,R.uniform(.25,.5),col=False)
terrain(EXT,1.0,H)
# ------------------------------------------------------------------ hills and the white mountain behind
def far():
    na,nr=208,44; A=np.linspace(-pi,pi,na+1); Q=np.linspace(0,1,nr+1); rr=60+(Q**1.3)*332; A_,R_=np.meshgrid(A,rr); X,Y=R_*np.sin(A_),12+R_*np.cos(A_); D_=np.abs(A_)
    bmp=lambda cx,cy,sx,sy,h:h*np.exp(-np.abs((X-cx)/sx)**1.6-np.abs((Y-cy)/sy)**1.6); rid=lambda s,o:1-np.abs(2*fbm(X+o,Y-o,s)-1)*1.7
    hill=6+20*ss(62,170,R_)*(.30+1.0*fbm(X,Y,.018))-14*ss(230,392,R_); pk=np.maximum.reduce([bmp(26,250,74,84,176),bmp(-84,262,58,66,112),bmp(-40,232,40,50,84),bmp(122,256,66,70,108),bmp(196,232,56,60,70),bmp(-170,236,60,60,62)])
    r1,r2,r3=rid(.013,40),rid(.031,90),rid(.075,13); Z=hill+pk*(.50+.34*r1+.20*r2+.09*r3)+4*r3*ss(90,200,R_); Z=np.where(R_<72,7+3*fbm(X,Y,.05),Z); Z[:,-1]=Z[:,0]; P=np.stack([X,Y,Z],-1)
    W=np.concatenate([P[:,-2:-1],P,P[:,1:2]],1); N=np.cross(np.gradient(P,axis=0),np.gradient(W,axis=1)[:,1:-1]); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9; N*=np.sign(N[...,2:3]+1e-9); s_=nz(V(*SUN)); n=fbm(X,Y,.05); z=Z
    snow=ss(46,74,z+34*(n-.5))*ss(.40,.58,N[...,2]+.10*(r3-.5)+.0016*(z-90)); gr=ss(52,26,z+22*(n-.5)); rock=V(.40,.38,.44)*(.80+.45*r3[...,None]); wood=V(.17,.30,.15)*(.7+.8*n[...,None]); mead=V(.40,.56,.24); g_=wood+(mead-wood)*ss(.50,.62,fbm(X+9,Y,.03))[...,None]; al=rock*(1-gr[...,None])+g_*gr[...,None]; al=al*(1-snow[...,None])+V(.96,.97,1.02)*snow[...,None]
    dist=np.hypot(X,Y-12); hz_=np.clip((dist-50)/900+.30*ss(70,10,z)*ss(120,320,dist),0,.6)[...,None]; li=np.clip(N@s_,0,1)
    for j in range(nr):
        for i in range(na):
            q=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]; p=[P[a] for a in q]; fn=nz(np.cross(p[1]-p[0],p[3]-p[0])); fn=fn*np.sign(fn[2]+1e-9); lf=max(0,float(fn@s_)); c=[al[a]*(V(.40,.50,.74)*.72+(.35*li[a]+.65*lf)*V(1.10,.95,.74)*1.06)*(1-hz_[a])+V(.66,.79,.95)*hz_[a] for a in q]
            if np.cross(p[1]-p[0],p[3]-p[0])[2]<0: p=p[::-1]; c=c[::-1]
            face(p,[(0,0)]*4,'far',[tuple(a) for a in c],None,True)
SUN=(-.62,-.52,.60); far()
finish('town',dict(sun=SUN,sun_k=4.4,sun_c=(1,.87,.68),soft=1.2,sky=(.50,.66,.95),sky_k=.95,exp=2.55,vk=1.75,block=river_block,extra=dict(smoke=SMOKE,mask=mask(EXT,1024,road),ext=[EXT[0],-EXT[3],EXT[2],-EXT[1]])),ext=(-36,-34,36,62),cell=.25,samples=26,ground=(1100,1140),floor=H)
import json; import sys; _p=sys.argv[1]+'/town.json'; _j=json.load(open(_p)); _j['steps']=STEPS; json.dump(_j,open(_p,'w')); print('steps',len(STEPS),STEPS[:4])
