"""Ghost knight, giant, king, and Sable's fighting moves. Same pose language as animate.py."""
import numpy as np
from math import sin,cos,pi
from animate import up,spline,gait,idle,hurt,ko,guard as hguard,ST,SI,V,D
import sculpt as K
arr=lambda d:{k:np.array(v,float) for k,v in d.items()}
# ---------------------------------------------------------------- ghost knight: heavy, slow to start, all weight behind the blade
KS=dict(hp=(0,.05,-.135),hr=(7,0,-34),sp=(3,0,6),ch=(6,0,12),hd=(-4,0,18),fL=(.19,-.30,.10,-2,0),fR=(-.21,.30,.10,-56,0),two=(1,),g=(-.225,-.215,1.115),b=(-.16,.46,.87),pR=(-.8,.35,-.75),pL=(.35,-.25,-1),op=(0,))
# the guard is the old one from the fencing books: hilt in front of the right shoulder, blade upright, elbows down
def kidle():
    b=up(KS,hp=(.012,.055,-.158),hr=(8,0,-33),ch=(9,0,11),hd=(-6,0,17),g=(-.228,-.222,1.078),b=(-.18,.50,.85)); return spline([(0,KS),(44,b),(90,KS)],90,True)
OVER=dict(two=(1,),g=(-.03,-.17,1.66),b=(-.10,.74,.67),pR=(-.95,-.45,-.35),pL=(.95,-.45,-.35),op=(0,))
def raise_():
    """gathers himself, then lifts the hilt over his brow with the blade hanging back over his head: the next cut comes from there"""
    lo=up(KS,hp=(0,.05,-.12),hr=(8,0,-34),ch=(9,0,4),hd=(9,0,22),g=(-.20,-.27,1.10),b=(-.14,-.05,.99))
    top=up(KS,**OVER,hp=(0,.02,-.02),hr=(-2,0,-22),sp=(-3,0,4),ch=(-7,0,8),hd=(4,0,12)); return spline([(0,KS),(11,lo),(24,top),(34,up(top,hp=(0,.02,-.035),ch=(-5,0,8))),(46,up(top,ch=(-8,0,8)))],46,False)
def carry(o,A,sway=.012,hold=1):
    """walks with the sword held in a guard; the hands ride with the chest and lag a little behind the step"""
    n=len(o)-1
    for i,q in enumerate(o):
        c=sin(4*pi*i/n-.6); s_=sin(2*pi*i/n); q.update(arr(dict(two=(1,),op=(0,),pR=A['pR'],pL=A['pL']))); q['g']=np.array(A['g'],float)+V(.010*s_,-.006*s_,sway*c); q['b']=np.array(A['b'],float)+V(.02*s_,.03*c,0)
    return o
def raisewalk():
    o=carry(gait(36,.24,.06,False,False),OVER,.008)
    for q in o: q['ch']=np.array(q['ch'],float)+V(-5,0,0); q['hd']=np.array(q['hd'],float)+V(4,0,0)
    return o
def kwalk():
    o=carry(gait(34,.28,.06,False,False),dict(g=(-.215,-.215,1.15),b=(-.15,.46,.87),pR=KS['pR'],pL=KS['pL']))
    for q in o: q['hr']=np.array(q['hr'],float)+V(3,0,0); q['hd']=np.array(q['hd'],float)+V(2,0,0)
    return o
def krun():
    o=carry(gait(20,.44,.24,True,False),dict(g=(-.235,-.200,1.17),b=(-.17,.58,.80),pR=KS['pR'],pL=KS['pL']),.018)
    for q in o: q['hr']=np.array(q['hr'],float)+V(3,0,0); q['hd']=np.array(q['hd'],float)+V(-3,0,0)
    return o
def kslash():
    """a heavy cut: sinks under the sword, heaves it up with hips and back, lets it hang a moment, then it falls (frame 30) and drags him down after it; he needs a while to get it off the floor again"""
    lo=up(KS,hp=(-.01,.09,-.19),hr=(12,0,-42),sp=(6,0,0),ch=(10,0,2),hd=(-10,0,34),g=(-.25,-.17,1.02),b=(-.14,.55,.82))
    w=up(KS,hp=(-.03,.13,-.07),hr=(-4,0,-48),sp=(-4,0,-6),ch=(-9,3,-8),hd=(6,0,56),g=(-.24,-.02,1.44),b=(-.05,.80,.60),pR=(-1,.1,-.5),pL=(.6,-.56,-.6),fL=(.17,-.26,.10,0,-4),fR=(-.21,.33,.10,-62,0))
    t=up(KS,hp=(.0,-.04,-.06),hr=(4,0,-18),sp=(2,0,0),ch=(1,0,-2),hd=(-4,0,20),g=(-.19,-.23,1.52),b=(-.15,.52,.84),pR=(-.36,-.05,-.93),pL=(.25,.03,-.96),fL=(.17,-.44,.17,-2,-14),fR=(-.21,.33,.11,-56,8))
    h=up(KS,hp=(.03,-.22,-.21),hr=(18,0,12),sp=(9,0,8),ch=(10,0,10),hd=(-20,0,-22),g=(-.02,-.62,1.04),b=(.10,-.80,.58),pR=(-.7,-.2,-.68),pL=(.7,.14,-.7),fL=(.17,-.56,.10,0,0),fR=(-.20,.34,.15,-46,34))
    f=up(h,hp=(.04,-.26,-.31),hr=(25,0,20),sp=(12,0,8),ch=(15,0,16),hd=(-22,0,-30),g=(.09,-.60,.74),b=(.52,-.84,-.10),pR=(-.9,-.22,-.36),pL=(.67,0,-.74))
    e=up(f,hp=(.045,-.27,-.35),hr=(27,0,24),ch=(16,0,20),hd=(-20,0,-36),g=(.14,-.52,.64),b=(.72,-.66,-.22),pR=(-.75,.1,-.66),pL=(.81,.48,-.34))
    m=up(KS,hp=(.01,-.10,-.20),hr=(16,0,-6),sp=(8,0,4),ch=(12,0,6),hd=(-14,0,0),g=(-.03,-.42,.90),b=(.14,-.72,.68),fL=(.18,-.42,.10,0,0),fR=(-.21,.32,.12,-54,14)); return spline([(0,KS),(9,lo),(20,w),(25,up(w,hp=(-.032,.135,-.085),g=(-.24,-.01,1.42))),(27,t),(30,h),(32,f),(35,e),(39,up(e,hp=(.04,-.262,-.325),g=(.14,-.52,.665))),(48,up(e,hp=(.04,-.265,-.34),ch=(18,0,19))),(64,m),(82,KS)],82,False)
def ksweep():
    """the other one: lets the blade sink behind him, plants the front foot and hauls it round flat at the height of the ribs (frame 30); it pulls him past the middle before he can stop it"""
    lo=up(KS,hp=(-.02,.08,-.18),hr=(10,0,-46),sp=(4,0,-4),ch=(7,0,-4),hd=(-6,0,48),g=(-.29,-.15,1.05),b=(-.32,.68,.66))
    w=up(KS,hp=(-.05,.12,-.18),hr=(7,0,-66),sp=(4,0,-11),ch=(6,0,-17),hd=(-4,0,86),g=(-.35,-.10,1.08),b=(-.48,.72,.50),pR=(-.88,.44,-.2),pL=(.6,-.6,-.5),fR=(-.21,.34,.10,-66,0))
    t=up(w,hp=(-.01,-.03,-.16),hr=(9,0,-28),sp=(4,0,-2),ch=(6,0,-6),hd=(-8,0,36),g=(-.33,-.44,1.07),b=(-.88,.06,.42),pR=(-.96,.18,-.21),pL=(.6,-.13,-.79),fL=(.17,-.44,.15,-2,-12))
    h=up(KS,hp=(.03,-.19,-.20),hr=(12,0,14),sp=(5,0,8),ch=(7,0,14),hd=(-12,0,-26),g=(-.01,-.57,1.05),b=(-.42,-.76,.48),pR=(-.5,-.3,-.8),pL=(.56,.47,-.68),fL=(.17,-.54,.10,0,0),fR=(-.20,.34,.15,-46,34))
    e=up(h,hp=(.06,-.21,-.25),hr=(14,0,38),sp=(6,0,14),ch=(9,0,26),hd=(-12,0,-56),g=(.19,-.52,.98),b=(.95,.02,.10),pR=(-.88,.2,.35),pL=(.8,.44,-.43)); m=up(KS,hp=(.01,-.10,-.19),hr=(12,0,-4),sp=(6,0,4),ch=(9,0,6),hd=(-9,0,0),g=(-.02,-.42,.95),b=(.12,-.66,.74),fL=(.18,-.42,.10,0,0),fR=(-.21,.32,.12,-54,14))
    return spline([(0,KS),(9,lo),(20,w),(25,up(w,hp=(-.052,.125,-.19))),(27,t),(30,h),(34,e),(38,up(e,hp=(.055,-.20,-.23))),(47,up(e,hp=(.058,-.205,-.25),g=(.18,-.51,.93))),(63,m),(82,KS)],82,False)
KS1=up(KS,two=(0,),g=(-.30,-.20,1.12),b=(-.12,-.10,.98),l=(.24,-.24,1.10),lb=(-.4,-.6,.7),pL=(.7,.6,-.7),op=(10,))
def khurt():
    KS=KS1
    j=up(KS,hp=(-.01,.10,-.05),hr=(-8,2,-34),sp=(-8,2,0),ch=(-14,6,-2),hd=(-16,8,6),g=(-.44,-.12,1.08),b=(-.62,-.20,.70),l=(.46,-.26,1.24),fo=(.5,)); r=up(j,hp=(-.03,.24,-.09),hr=(-2,-3,-38),ch=(-4,-5,-4),hd=(6,-6,12),l=(.42,-.06,1.10),fL=(.14,-.02,.14,0,-12),fR=(-.18,.44,.12,-56,10))
    return spline([(0,KS),(4,j),(10,r),(17,up(r,hp=(-.02,.22,-.14),hr=(10,0,-30),ch=(8,0,4))),(30,KS)],30,False)
def kdodge():
    KS=KS1
    a=up(KS,hp=(0,.05,-.15),hr=(8,0,-26)); b=up(KS,hp=(0,.34,-.02),hr=(-6,0,-30),ch=(-6,0,2),fL=(.14,.10,.20,0,-10),fR=(-.17,.50,.16,-48,20),l=(.44,-.14,1.16),g=(-.46,.10,1.0)); return spline([(0,KS),(5,a),(12,b),(18,up(KS,hp=(0,.34,-.13),fL=(.15,.12,.10,2,0),fR=(-.17,.54,.10,-46,0))),(30,up(KS,hp=(0,.18,-.06),fL=(.15,-.06,.14,2,-8),fR=(-.17,.52,.12,-46,14))),(42,KS)],42,False)
def kdie():
    """the light goes out of him: sword down, both knees, then he folds forward"""
    s=up(KS,hp=(-.02,.12,-.08),hr=(-8,3,-30),ch=(-14,6,0),hd=(-24,8,6),l=(.44,-.24,1.30),g=(-.46,-.10,1.0)); k=up(KS,hp=(0,.10,-.50),hr=(8,0,-10),sp=(8,0,2),ch=(10,0,2),hd=(20,0,6),fL=(.16,-.16,.12,6,4),fR=(-.15,.44,.20,-10,62),g=(-.30,-.40,.36),b=(-.10,-.90,-.30),l=(.24,-.18,.62))
    f=up(k,hp=(0,-.02,-.66),hr=(52,4,-6),sp=(16,2,0),ch=(16,4,0),hd=(26,8,0),fL=(.16,.40,.16,6,64),fR=(-.15,.50,.16,-10,66),l=(.26,-.74,.12),lb=(-.9,-.2,.1),g=(-.34,-.80,.14),b=(-.30,-.95,-.02)); return spline([(0,KS),(6,s),(18,k),(26,up(k,hp=(0,.09,-.52))),(40,f),(46,up(f,hp=(0,-.02,-.64))),(60,f)],60,False)
# ---------------------------------------------------------------- the hollow giant's own two: the low swing it stops for, and the one it does in the middle of a run
def lowsweep():
    """right down into the knees, the blade far back along the floor, a breath, then one flat mowing cut at shin height (it goes through the middle on frame 34). The weight carries it round, and it has to brace itself on the sword before it stands again"""
    lo=up(KS,hp=(-.02,.06,-.24),hr=(14,0,-50),sp=(8,0,-6),ch=(10,0,-6),hd=(-14,0,54),g=(-.30,-.16,.84),b=(-.42,.70,.20),fL=(.21,-.34,.10,4,0))
    w=up(KS,hp=(-.07,.11,-.37),hr=(24,0,-78),sp=(12,0,-14),ch=(14,0,-20),hd=(-26,0,92),g=(-.42,.10,.58),b=(-.52,.85,-.10),pR=(-.9,.5,.1),pL=(.5,-.5,-.6),fL=(.23,-.42,.10,6,0),fR=(-.25,.38,.12,-70,8))
    t=up(w,hp=(-.03,-.02,-.38),hr=(24,0,-42),sp=(12,0,-6),ch=(14,0,-10),hd=(-26,0,48),g=(-.46,-.36,.50),b=(-.98,-.12,-.08),pR=(-.8,.5,.2),pL=(.3,.2,-.9),fL=(.23,-.54,.11,4,-4))
    h=up(KS,hp=(.03,-.17,-.40),hr=(26,0,4),sp=(14,0,6),ch=(16,0,10),hd=(-34,0,-12),g=(-.06,-.66,.46),b=(-.34,-.93,-.08),pR=(-.8,-.1,-.4),pL=(.8,.3,-.4),fL=(.23,-.60,.10,2,0),fR=(-.25,.36,.17,-48,38))
    e=up(h,hp=(.08,-.15,-.38),hr=(23,0,40),sp=(12,0,16),ch=(13,0,28),hd=(-24,0,-60),g=(.32,-.44,.52),b=(.98,.10,-.04),pR=(-.4,.2,-.8),pL=(.9,.5,.2),fL=(.23,-.60,.10,10,0),fR=(-.23,.32,.19,-34,42))
    o=up(e,hp=(.10,-.11,-.36),hr=(20,0,54),ch=(10,0,34),hd=(-18,0,-72),g=(.42,-.16,.60),b=(.72,.68,.02))
    c=up(KS,hp=(.03,-.10,-.30),hr=(20,0,14),sp=(10,0,6),ch=(14,0,8),hd=(-16,0,-14),g=(.08,-.50,.72),b=(.30,-.80,-.12),fL=(.22,-.52,.10,4,0),fR=(-.23,.32,.14,-50,20))
    m=up(KS,hp=(.01,-.02,-.18),hr=(12,0,-18),sp=(6,0,6),ch=(9,0,10),hd=(-10,0,8),g=(-.12,-.38,.96),b=(.0,-.40,.88),fL=(.20,-.40,.10,0,0))
    return spline([(0,KS),(9,lo),(20,w),(28,up(w,hp=(-.075,.115,-.385),g=(-.43,.12,.57))),(31,t),(34,h),(37,e),(41,o),(52,up(o,hp=(.10,-.11,-.375),ch=(12,0,34))),(64,c),(72,up(c,hp=(.03,-.10,-.31))),(84,m),(96,KS)],96,False)
def runsweep():
    """without breaking step: three strides on, the body drops, the blade trails behind it scraping the floor, then comes round flat over the ground (frame 28), and by the next stride it is running on"""
    R_=krun(); F=len(R_)-1; o=[{k:np.array(v,float) for k,v in q.items()} for q in R_[:-1]*3+R_[:1]]; N=3*F
    A=dict(hp=(0,0,0),hr=(0,0,0),sp=(0,0,0),ch=(0,0,0),hd=(0,0,0),g=(-.235,-.200,1.17),b=(-.17,.58,.80),pR=KS['pR'],pL=KS['pL'])
    w=dict(hp=(-.03,.03,-.16),hr=(14,0,-34),sp=(10,0,-14),ch=(12,0,-22),hd=(-26,0,66),g=(-.44,.08,.76),b=(-.44,.88,-.16),pR=(-.9,.5,.1),pL=(.5,-.5,-.6))
    t=up(w,hp=(-.01,-.02,-.19),hr=(16,0,-16),ch=(13,0,-8),hd=(-28,0,28),g=(-.46,-.38,.66),b=(-.97,-.16,-.16),pR=(-.8,.5,.2),pL=(.3,.2,-.9))
    h=dict(hp=(.02,-.05,-.20),hr=(18,0,6),sp=(13,0,6),ch=(15,0,12),hd=(-34,0,-18),g=(-.04,-.64,.62),b=(-.28,-.94,-.16),pR=(-.8,-.1,-.4),pL=(.8,.3,-.4))
    e=dict(hp=(.04,-.02,-.16),hr=(14,0,24),sp=(10,0,16),ch=(11,0,28),hd=(-24,0,-52),g=(.32,-.40,.74),b=(.97,.12,.06),pR=(-.4,.2,-.8),pL=(.9,.5,.2))
    r=dict(hp=(.02,0,-.06),hr=(5,0,8),sp=(4,0,6),ch=(5,0,12),hd=(-8,0,-14),g=(.02,-.44,1.02),b=(.35,-.45,.82),pR=(-.8,.0,-.6),pL=(.7,.1,-.7))
    u=spline([(0,A),(10,w),(22,up(w,g=(-.45,.10,.74))),(25,t),(28,h),(31,e),(35,up(e,g=(.36,-.30,.80),hd=(-20,0,-44))),(42,r),(49,A),(N,A)],N,False)
    for q,v in zip(o,u):
        for k in('hp','hr','sp','ch','hd'): q[k]=q[k]+np.array(v[k],float)
        for k in('g','b','pR','pL'): q[k]=np.array(v[k],float)
        q['two']=np.array((1.,)); q['op']=np.array((0.,))
    return o
KNIGHT={'Idle':kidle,'Walk':kwalk,'Run':krun,'Raise':raise_,'RaiseWalk':raisewalk,'Slash':kslash,'Sweep':ksweep,'Hurt':khurt,'Dodge':kdodge,'Die':kdie,**({'LowSweep':lowsweep,'RunSweep':runsweep} if K.BIG else {})}; KNIGHT_L=('Idle','Walk','Run','RaiseWalk')
# ---------------------------------------------------------------- the king
F=dict(hold=(0,),two=(0,),st=(0,),gs=(0,))
RS=dict(F,hp=(0,0,-.012),hr=(-2,0,0),sp=(-2,0,0),ch=(-2,0,0),hd=(3,0,0),fL=(.10,-.01,.10,14,0),fR=(-.10,.01,.10,-14,0),l=(.045,-.300,1.060),lb=(-.9,-.1,.25),pL=(1,.35,-.4),r=(-.040,-.315,1.075),rb=(.9,-.1,.25),pR=(-1,.35,-.4),op=(20,),opR=(20,))
def ridle(): return spline([(0,RS),(40,up(RS,hp=(0,0,-.018),ch=(0,0,0),hd=(1,2,4),l=(.045,-.303,1.052),r=(-.040,-.318,1.067))),(80,RS)],80,True)
def rtalk():
    b=up(RS,r=(-.30,-.34,1.26),rb=(.5,0,1),pR=(-.7,.5,-.9),opR=(36,),hd=(-4,3,3)); c=up(b,r=(-.38,-.32,1.36),hd=(5,-3,6),l=(.30,-.32,1.20),lb=(-.5,0,1),op=(36,)); return spline([(0,RS),(10,b),(20,c),(31,b),(42,c),(52,b),(66,RS)],66,False)
def rwalk():
    o=gait(34,.22,.05,False,True)
    for q in o: q.update(arr(F)); q['ch']=np.array(q['ch'],float)+V(-3,0,0)
    return o
def rrun():
    """runs for his life, both hands in the air"""
    o=gait(16,.26,.12,True,True)
    for i,q in enumerate(o):
        c=cos(2*pi*i/16); s_=sin(4*pi*i/16); q.update(arr(dict(F,l=(.34+.03*c,-.16+.06*s_,1.72+.05*c),lb=(-.3,-.6,.6),pL=(1,.1,-.4),r=(-.34+.03*c,-.16-.06*s_,1.72-.05*c),rb=(.3,-.6,.6),pR=(-1,.1,-.4),op=(40,),opR=(40,),hR=(0,-.2,1),hL=(0,-.2,1),hw=(.6,)))); q['hr']=V(-3,0,-5*c); q['ch']=V(-6,3*c,6*c); q['hd']=V(-12,-4*c,-4*c)
    return o
def rstart():
    j=up(RS,hp=(0,.10,.05),hr=(-8,0,0),ch=(-12,0,0),hd=(-14,0,0),l=(.34,-.30,1.60),lb=(-.3,-.6,.6),r=(-.34,-.30,1.60),rb=(.3,-.6,.6),op=(44,),opR=(44,),fL=(.12,.02,.18,14,10),fR=(-.12,.06,.18,-14,10),hw=(.6,)); return spline([(0,RS),(5,up(RS,hp=(0,0,-.10),ch=(4,0,0))),(9,j),(15,up(j,hp=(0,.12,-.08),fL=(.12,.0,.10,14,0),fR=(-.13,.10,.10,-14,0))),(28,up(j,hp=(0,.12,-.04),fL=(.12,.0,.10,14,0),fR=(-.13,.10,.10,-14,0)))],28,False)
def rcower():
    a=dict(F,hp=(0,.10,-.24),hr=(-10,0,14),sp=(6,0,4),ch=(8,0,4),hd=(16,0,-16),fL=(.11,-.08,.10,10,0),fR=(-.12,.06,.10,-20,0),l=(.13,-.36,1.50),lb=(-.5,.1,.9),pL=(1,.1,-.6),r=(-.10,-.32,1.42),rb=(.5,.1,.9),pR=(-1,.1,-.6),op=(30,),opR=(30,),hR=(0,-.1,1),hL=(0,-.1,1),hw=(.5,)); K_=[]
    for i in range(0,25,3): s_=(-1)**(i//3); K_.append((i,up(a,hp=(.005*s_*(i<24),.10,-.24-.004*s_*(i<24)),l=(.13,-.36,1.50+.012*s_*(i<24)),r=(-.10,-.32,1.42-.012*s_*(i<24)))))
    K_[-1]=(24,K_[0][1]); return spline(K_,24,True)
def rgive():
    g=up(RS,r=(-.10,-.56,1.24),rb=(.9,0,.2),pR=(-.8,.4,-.7),opR=(12,),hR=(.1,-1,.1),hw=(.4,),ch=(4,0,8),sp=(3,0,2),hd=(4,0,-4)); return spline([(0,RS),(12,g),(60,up(g,r=(-.10,-.56,1.23))),(76,RS)],76,False)
def rfetch():
    """at a crate (.74 high, its middle .72 in front of him): lifts the lid with his left hand (12 to 34), bends and feels about in the straw with his right (closes on frame 66), and comes up with something in his hand (96)"""
    W=dict(hw=(.7,),op=(6,),opR=(18,)); B=dict(hp=(0,.09,-.07),hr=(20,0,0),sp=(12,0,0),ch=(12,0,0),hd=(12,0,0),fL=(.12,-.06,.10,10,0),fR=(-.12,.10,.10,-14,0))
    lid=up(RS,**W,hp=(0,.05,-.04),hr=(14,0,0),sp=(8,0,0),ch=(8,0,-4),hd=(12,0,6),l=(.13,-.40,.82),lb=(-.9,-.2,.3),hL=(0,-1,-.1),r=(-.20,-.22,1.00)); lift=up(lid,hr=(8,0,0),sp=(5,0,0),l=(.15,-.50,1.10),lb=(-.9,0,.5),hL=(0,-.7,.7),hd=(14,0,2)); open_=up(lift,hr=(9,0,0),l=(.17,-.62,1.22),hL=(0,-.8,.6),hd=(18,0,-2))
    dn=up(open_,**B,l=(.19,-.60,1.16),r=(-.09,-.60,.80),rb=(.9,-.1,.1),hR=(0,-.5,-1),pR=(-1,.4,.1),opR=(28,)); f1=up(dn,r=(-.15,-.63,.72),hd=(16,0,-10)); f2=up(dn,r=(-.02,-.65,.71),hd=(16,0,8)); got=up(dn,r=(-.08,-.63,.70),opR=(2,),fo=(-.1,))
    out=up(RS,op=(12,),opR=(2,),fo=(-.1,),hw=(.5,),r=(-.10,-.40,1.24),rb=(.55,-.15,.85),hR=(0,-1,.2),pR=(-.8,.4,-.7),l=(.17,-.40,1.02),hd=(12,0,-4),ch=(2,0,2)); return spline([(0,RS),(12,lid),(16,lid),(27,lift),(35,open_),(46,dn),(52,f1),(59,f2),(65,got),(69,got),(84,out),(100,out)],100,False)
def rbow():
    b=up(RS,hr=(16,0,0),sp=(12,0,0),ch=(12,0,0),hd=(18,0,0),hp=(0,.07,-.03),r=(.02,-.30,1.16),rb=(.4,0,1),l=(.36,-.02,1.02),lb=(-.1,-1,.1)); return spline([(0,RS),(14,b),(34,up(b,hr=(18,0,0))),(52,RS)],52,False)
KINGC={'Idle':ridle,'Talk':rtalk,'Walk':rwalk,'Run':rrun,'Startle':rstart,'Cower':rcower,'Give':rgive,'Fetch':rfetch,'Bow':rbow,**__import__('chase_moves').king(RS)}; KING_L=('Hold','Idle','Walk','Run','Cower')
# ---------------------------------------------------------------- Sable with her staff
H_=dict(hold=(1,),two=(0,),st=(0,),gs=(0,))
MB=dict(H_,hp=(0,.02,-.055),hr=(2,0,-30),sp=(2,0,4),ch=(3,0,8),hd=(-5,0,18),fL=(.10,-.17,.10,-4,0),fR=(-.12,.18,.10,-50,0),g=(-.23,-.27,1.10),b=(.10,-.20,1),pR=(-.8,.5,-.5),l=(.20,-.38,1.20),lb=(-.5,-.2,.9),pL=(.8,.3,-.7),op=(26,),hL=(-.1,-.9,.45),hw=(.45,),ftw=(.4,))
def mbidle(): return spline([(0,MB),(28,up(MB,hp=(0,.02,-.068),g=(-.23,-.27,1.085),l=(.20,-.385,1.185),ch=(4.5,0,8))),(56,MB)],56,True)
def mdash():
    o=gait(20,.36,.18,True,False)
    for q in o: q.update(arr(dict(hold=(1,),st=(0,),gs=(0,)))); 
    return o
def mstrike():
    """both hands on the staff, a full swing from over the shoulder: contact on frame 16"""
    w=up(MB,two=(1,),hp=(-.02,.09,-.09),hr=(0,0,-46),sp=(-3,0,-8),ch=(-6,3,-12),hd=(-2,0,52),g=(-.24,.0,1.44),b=(-.45,.60,.66),pR=(-1,.2,-.2),pL=(.5,-.5,-.7),op=(0,),hw=(0,)); t=up(w,hp=(0,-.02,-.09),hr=(6,0,-26),ch=(3,0,0),g=(-.10,-.30,1.52),b=(-.20,-.10,.98),fL=(.11,-.32,.14,0,-12))
    h=up(MB,two=(1,),hp=(.03,-.16,-.14),hr=(14,0,6),sp=(7,0,10),ch=(8,0,12),hd=(-18,0,-14),g=(.06,-.58,1.14),b=(.22,-.95,.12),fL=(.11,-.40,.10,0,0),fR=(-.13,.22,.13,-40,26),pR=(-.6,.1,-.7),pL=(.8,.2,-.5),op=(0,),hw=(0,)); e=up(h,hr=(16,0,18),ch=(8,0,18),hd=(-18,0,-28),g=(.24,-.50,.98),b=(.70,-.66,-.10))
    return spline([(0,MB),(9,w),(12,up(w,hp=(-.025,.10,-.105))),(14,t),(16,h),(20,e),(28,e),(44,MB)],44,False)
def mthrust():
    """drives the glass end straight into the target and pulls the light back out of it: contact on frame 14"""
    w=up(MB,two=(1,),hp=(-.02,.12,-.12),hr=(4,0,-60),ch=(2,0,-14),hd=(-6,0,72),g=(-.30,.08,1.14),b=(.18,-.97,.12),pR=(-.8,.6,-.3),pL=(.6,-.2,-.8),op=(0,),hw=(0,)); h=up(MB,two=(1,),hp=(.03,-.18,-.15),hr=(10,0,-14),sp=(6,0,4),ch=(6,0,10),hd=(-14,0,4),g=(-.04,-.56,1.20),b=(.05,-.99,.08),fL=(.11,-.42,.10,0,0),fR=(-.13,.24,.13,-42,26),pR=(-.8,.3,-.6),pL=(.8,.3,-.6),op=(0,),hw=(0,))
    p=up(h,hp=(.0,-.02,-.10),hr=(2,0,-36),g=(-.16,-.28,1.24),b=(.05,-.80,.60),hd=(-10,0,26)); return spline([(0,MB),(9,w),(11,up(w,hp=(-.02,.13,-.13))),(14,h),(26,up(h,g=(-.04,-.55,1.20))),(36,p),(48,p),(60,MB)],60,False)
def mcast():
    """draws a ring in the air with the staff, lifts it high, then brings the foot of it down on the ground: the spell lands on frame 34"""
    a=up(MB,hp=(0,.04,-.075),ch=(1,0,2),hd=(4,0,14),g=(-.26,-.30,1.16),b=(-.45,-.30,.84),l=(.10,-.34,1.30)); c=up(a,g=(-.20,-.36,1.26),b=(.42,-.50,.76)); u_=up(MB,hp=(0,-.01,.0),hr=(-2,0,-22),sp=(-4,0,2),ch=(-8,0,4),hd=(-12,0,12),g=(-.22,-.24,1.56),b=(.02,-.05,1),pR=(-1,.0,-.2),l=(.40,-.26,1.36),lb=(-.2,-.5,.9),op=(40,))
    s=up(MB,hp=(0,-.05,-.16),hr=(8,0,-20),sp=(4,0,2),ch=(6,0,6),hd=(-14,0,12),g=(-.17,-.42,.94),b=(.02,-.06,1),pR=(-.9,.4,-.4),l=(.30,-.50,1.24),lb=(-.4,-.1,.9),op=(50,),fL=(.11,-.28,.10,0,0)); return spline([(0,MB),(8,a),(15,c),(20,up(a,g=(-.28,-.26,1.24),b=(-.10,.30,.94))),(28,u_),(31,u_),(34,s),(37,up(s,hp=(0,-.05,-.175))),(52,s),(66,MB)],66,False)
def msuper():
    """the staff goes round over her head three times and comes down hard: marks on frames 20, 40 and 62"""
    b0=up(MB,two=(0,),hp=(0,0,-.02),hr=(0,0,-10),sp=(-2,0,0),ch=(-5,0,2),hd=(-6,0,4),g=(-.14,-.20,1.70),b=(-.9,.1,.1),pR=(-1,-.1,.1),l=(.42,-.22,1.28),lb=(-.2,-.5,.9),op=(40,)); hi=up(b0,hp=(0,0,.03),fL=(.10,-.10,.13,0,20),fR=(-.11,.10,.13,-40,24),g=(-.10,-.16,1.74),b=(0,.05,1))
    s=up(MB,two=(1,),hp=(0,-.10,-.26),hr=(18,0,-10),sp=(8,0,0),ch=(10,0,0),hd=(-28,0,8),g=(-.02,-.46,.94),b=(.0,-.12,1),pR=(-.9,.3,-.4),pL=(.9,.3,-.4),fL=(.13,-.34,.10,4,0),fR=(-.14,.24,.13,-40,28),op=(0,),hw=(0,))
    q=spline([(0,MB),(8,b0),(50,b0),(57,hi),(62,s),(66,up(s,hp=(0,-.10,-.275))),(84,s),(100,MB)],100,False)
    for i in range(6,52):
        k=(i-6)/46; th=2*pi*3*(.35*k+.65*k*k*(3-2*k))*.5*2; e=min(1,(i-6)/5,(52-i)/4); q[i]['b']=V(-cos(th),sin(th),.10); q[i]['g']=np.array(q[i]['g'],float)+e*V(-.03*cos(th),-.03*sin(th),0); q[i]['ch']=np.array(q[i]['ch'],float)+e*V(3*cos(th),3*sin(th),6*sin(th)); q[i]['ftw']=V(0)*0+np.array((0.,))
    return q
def mguard():
    g=up(MB,two=(1,),hp=(0,.06,-.12),hr=(5,0,-34),ch=(6,0,8),hd=(2,0,20),g=(-.12,-.36,1.22),b=(.78,-.05,.58),pR=(-.8,.3,-.6),pL=(.8,.3,-.6),op=(0,),hw=(0,)); return spline([(0,g),(20,up(g,hp=(0,.06,-.133))),(40,g)],40,True)
def mhurt():
    j=up(MB,hp=(-.01,.09,-.05),hr=(-6,2,-36),ch=(-10,5,2),hd=(10,4,12),l=(.24,-.40,1.34),g=(-.34,-.22,1.10),b=(-.30,-.40,.80),fo=(.3,)); w=up(j,hp=(-.02,.22,-.04),hr=(-12,4,-44),sp=(-8,4,0),ch=(-16,8,-6),hd=(-24,12,4),l=(.46,-.28,1.42),g=(-.46,-.04,1.14),b=(-.60,.05,.70),fL=(.11,-.10,.15,0,-20),fR=(-.14,.32,.15,-52,18))
    d=up(w,hp=(-.02,.34,-.22),hr=(14,-2,-38),sp=(12,0,4),ch=(12,0,8),hd=(10,-4,16),l=(.05,.02,1.02),lb=(0,.1,1),g=(-.34,.06,1.04),b=(-.10,-.20,.96),fL=(.12,.06,.10,0,0),fR=(-.15,.58,.10,-54,0)); return spline([(0,MB),(2,j),(6,w),(14,d),(26,up(d,hp=(-.02,.335,-.19),hd=(-12,0,18))),(36,up(MB,hp=(0,.14,-.10),fL=(.11,-.08,.15,-4,-10),fR=(-.13,.50,.12,-52,18))),(46,MB)],46,False)
MK=up(MB,two=(1,),hp=(0,.02,-.45),hr=(12,0,-12),sp=(8,0,2),ch=(8,0,4),hd=(12,0,8),fL=(.12,-.24,.10,4,0),fR=(-.12,.38,.20,-10,62),g=(-.04,-.46,.93),b=(.03,-.02,1),pR=(-.9,.3,-.5),pL=(.9,.3,-.5),op=(0,),hw=(0,))
def mweak(): return spline([(0,MK),(22,up(MK,hp=(0,.02,-.466),ch=(11,0,4),hd=(16,0,8))),(44,MK)],44,True)
def mko():
    s=up(MB,hp=(-.01,.12,-.10),hr=(-8,3,-34),ch=(-12,5,0),hd=(-18,8,8),l=(.36,-.24,1.30)); e=up(MK,hp=(0,.03,-.47),hr=(20,0,-10),ch=(14,2,2),hd=(30,6,2)); return spline([(0,MB),(6,s),(18,MK),(26,up(MK,hp=(0,.02,-.435))),(40,e),(60,e)],60,False)
def mvic():
    """one lazy twirl, then the staff slides down through her hand until its foot stands on the ground, and she lets out a breath"""
    a=up(MB,g=(-.32,-.34,1.24),b=(-.2,-.3,.9),hd=(-4,0,10)); e=dict(H_,hp=(.012,0,-.012),hr=(0,2,-8),sp=(-1,-1,0),ch=(-2,0,2),hd=(-3,4,6),fL=(.085,-.03,.10,10,0),fR=(-.095,.03,.10,-14,0),g=(-.29,-.17,.932),b=(.02,-.03,1),pR=(-.8,.7,-.3),l=(.175,-.030,1.075),lb=(-.20,-.88,.10),pL=(1,.25,-.1),op=(0,),ftw=(.4,)); q=spline([(0,MB),(8,a),(30,up(a,hd=(-6,0,8))),(37,up(e,g=(-.30,-.19,1.02))),(42,e),(45,up(e,g=(-.29,-.17,.940))),(48,e),(80,up(e,ch=(0,0,2),hd=(-6,4,8),hp=(.012,0,-.018))),(120,e)],120,False)
    for i in range(8,31): k=(i-8)/22; th=2*pi*k*k*(3-2*k); q[i]['b']=V(-.2*cos(th)-.95*sin(th),-.3,.9*cos(th)-.2*sin(th)); q[i]['ftw']=np.array((0.,))
    return q
MAGE={'Sip':lambda:__import__('animate').sip(MB,-.09),'Toss':lambda:__import__('animate').toss(MB,-.09),'Stance':mbidle,'Dash':mdash,'Strike':mstrike,'Thrust':mthrust,'Cast':mcast,'Super':msuper,'Guard':mguard,'Hurt':mhurt,'Weak':mweak,'KO':mko,'Victory':mvic}; MAGE_L=('Stance','Dash','Guard','Weak')
