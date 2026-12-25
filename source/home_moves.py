"""Everyday moves for the hero at home and for his mother (and the villagers who share their bodies)."""
import numpy as np
from math import sin,cos,pi
from animate import door,up,spline,gait,idleSheathed,SI,V,getUp
import sculpt as K
F=dict(hold=(0,),two=(0,),st=(0,),gs=(0,))
def free(o):
    for q in o: q.update({k:np.array(v,float) for k,v in F.items()})
    return o
S0=up(SI,**F)
def talk():
    b=up(S0,r=(-.24,-.34,1.12),rb=(.5,-.1,1),pR=(-.7,.5,-.9),opR=(34,),hd=(-4,0,4),ch=(2,0,4)); c=up(b,r=(-.29,-.36,1.20),hd=(3,0,8),ch=(3,0,7)); return spline([(0,S0),(9,b),(18,c),(27,b),(36,c),(46,b),(58,S0)],58,False)
def reach():
    b=up(S0,r=(-.08,-.50,1.16),rb=(.9,0,.3),pR=(-.8,.3,-.8),opR=(24,),sp=(5,0,4),ch=(7,0,12),hd=(6,0,-6),hr=(3,0,0)); return spline([(0,S0),(10,b),(20,up(b,r=(-.06,-.52,1.13))),(34,S0)],34,False)
H0=K.BONES['hips'][0]
def makeBed(S=None):
    """makes the bed. He stands beside it, facing it, the foot end to his left. Takes the hem of the rumpled quilt, pulls it up to the pillow in two side steps (he ends
    .75 m to his right of where he began), shakes it out, smooths it with one hand, pats the pillow, and looks at his work with his hands on his hips.
    The game reads the hands to move the quilt: held from frame 34 to 122, smoothed from 136 to 166."""
    S=S or S0; L=K.LIFT; h=lambda x,y,z:(x,y,z-L+(.8*K.SHD if z-L<.92 else 0)); T=dict(tail=(0,0))
    def P(dx,l_,r_,**k):
        q=dict(hp=(dx,.10,-.075),hr=(30,0,0),sp=(12,0,0),ch=(9,0,0),hd=(-8,0,0),fL=(.15+dx,-.02,.10,8,0),fR=(-.15+dx,.05,.10,-10,0),l=h(l_[0]+dx,l_[1],l_[2]),r=h(r_[0]+dx,r_[1],r_[2]),lb=(-.55,-.25,.75),rb=(.55,-.25,.75),pL=(.8,.5,.2),pR=(-.8,.5,.2),op=(5,),opR=(5,)); q.update(k); return up(S,**q)
    see=up(S,hd=(16,0,26),ch=(4,0,6)); hips=lambda dx,**k:up(S,**{**dict(hp=(-.01+dx,.02,-.012),hr=(-2,0,-6),sp=(-3,0,2),ch=(-4,0,3),hd=(10,0,4),fL=(.16+dx,-.03,.10,14,0),fR=(-.16+dx,.04,.10,-18,0),l=h(.205+dx,.03,1.055),r=h(-.205+dx,.03,1.055),lb=(-.5,-.7,.1),rb=(.5,-.7,.1),pL=(1,.35,0),pR=(-1,.35,0),op=(12,),opR=(12,)),**k})
    A=(.40,-.52,.80); B=(.10,-.55,.80); E=-.75
    down=P(0,(.40,-.50,.86),(.10,-.52,.86),op=(30,),opR=(30,),hd=(6,0,20)); grab=P(0,A,B,hd=(4,0,18)); lift=P(-.03,(.38,-.48,.93),(.08,-.50,.93),hr=(24,0,-4),hd=(0,0,10),fL=(.15,-.02,.10,8,0),fR=(-.15,.05,.10,-10,0))
    s1=P(-.17,(.30,-.50,.92),(-.02,-.52,.93),hr=(25,0,-8),ch=(9,4,-6),fL=(.15,-.02,.10,8,0),fR=(-.42,.04,.17,-14,14)); s2=P(-.30,(.24,-.51,.90),(-.08,-.52,.92),hr=(26,0,-8),ch=(9,3,-6),fL=(.12,-.02,.12,8,24),fR=(-.54,.05,.10,-16,0))
    s3=P(-.42,(.20,-.51,.90),(-.12,-.52,.92),hr=(26,0,-6),fL=(-.24,-.02,.15,8,10),fR=(-.56,.05,.10,-14,0)); s4=P(-.57,(.16,-.50,.91),(-.15,-.52,.93),hr=(25,0,-9),ch=(9,4,-6),fL=(-.29,-.02,.10,8,0),fR=(-.82,.04,.17,-14,14))
    s5=P(-.68,(.09,-.51,.90),(-.23,-.53,.91),hr=(26,0,-8),fL=(-.34,-.02,.13,8,26),fR=(-.90,.05,.10,-12,0)); s6=P(E,(.04,-.52,.88),(-.29,-.54,.88))
    high=P(E,(.10,-.44,1.24),(-.24,-.45,1.24),hp=(E,.05,-.02),hr=(8,0,0),sp=(2,0,0),ch=(-2,0,0),hd=(4,0,0)); low=P(E,(.05,-.55,.80),(-.29,-.57,.80),hr=(33,0,0)); let=P(E,(.08,-.50,.90),(-.29,-.51,.90),op=(34,),opR=(34,))
    lean=dict(l=h(.20+E,-.27,.775),lb=(-.3,-.8,.3),op=(28,),opR=(24,),rb=(.75,-.45,.25)); sw=lambda x,y,z=.765,t=0:P(E,(0,0,0),(x,y,z),**{**lean,'ch':(10,0,t),'hd':(6,0,t),'hr':(32,0,t*.5)})
    pil=lambda z,**k:P(E,(0,0,0),(-.50,-.64,z),**{**lean,'hr':(34,0,-14),'ch':(12,0,-14),'hd':(2,0,-14),'l':h(.10+E,-.36,.775),'rb':(.8,-.2,.3),**k})
    proud=hips(E); nod=hips(E,hd=(17,0,4)); end={**S,'hp':(S['hp'][0]+E,*S['hp'][1:]),'fL':(S['fL'][0]+E,*S['fL'][1:]),'fR':(S['fR'][0]+E,*S['fR'][1:]),'l':(S['l'][0]+E,*S['l'][1:]),'r':(S['r'][0]+E,*S['r'][1:])}
    if 'g' in S: end['g']=(S['g'][0]+E,*S['g'][1:])
    return spline([(0,S),(12,see),(28,down),(34,grab),(44,lift),(54,s1),(62,s2),(70,s3),(78,s4),(86,s5),(94,s6),(106,high),(116,low),(122,low),(130,let),(138,sw(-.26,-.56,t=-4)),(152,sw(.24,-.60,t=10)),(166,sw(-.16,-.50,t=-2)),(178,pil(.93)),(184,pil(.845)),(190,pil(.93)),(196,pil(.845)),(202,pil(.93)),(208,pil(.85)),(226,proud),(238,proud),(245,nod),(253,proud),(266,proud),(284,end)],284,False)
def feelCrystal(S=None):
    """one careful hand on the crystal, sliding slowly down over it. It grabs him: he braces the arm with his other hand while the power runs into him,
    tears himself loose, stumbles back, gets his breath, then opens the hand, looks at it and closes the fist.
    The game reads it: touch at frame 34, caught at 96, loose at 164, palm at 216, fist at 238."""
    S=S or S0; W=dict(hp=(0,-.04,-.025),fL=(.10,-.11,.10,6,0),fR=(-.11,.11,.10,-12,0),hr=(3,0,0),rb=(1,.1,-.1),pR=(-.9,.35,-.75),opR=(0,),hR=(-.05,-.25,1),hL=(.1,-.12,-1),hw=(1,),fo=(.92,))
    P=lambda r,**k:up(S,**{**W,'r':r,**k})
    near=P((-.10,-.36,1.33),fo=(.6,),hd=(-5,0,-3),ch=(3,0,8)); on=P((-.07,-.525,1.45),hd=(-9,0,-3),ch=(5,0,12))
    mid=P((-.08,-.525,1.36),hd=(-5,0,-3),ch=(5,0,12)); low=P((-.09,-.525,1.25),hd=(1,0,-3),ch=(6,0,11))
    # both arms on it: the left hand holds the right forearm
    B=dict(hp=(0,-.02,-.085),hr=(9,0,0),fL=(.14,-.15,.10,10,0),fR=(-.15,.22,.10,-18,0),kp=(0,0,0),l=(-.085,-.285,1.215),lb=(0,.35,1),pL=(.8,.1,-.8),op=(0,),hL=(-1,-.25,.1),fo=(.62,))
    grab=P((-.08,-.525,1.27),**{**B,'ch':(3,0,10),'hd':(-10,0,-4)}); bow=P((-.08,-.525,1.245),**{**B,'hp':(0,-.01,-.13),'ch':(12,0,10),'sp':(5,0,0),'hd':(17,0,4)})
    pull=P((-.08,-.525,1.265),**{**B,'hp':(0,.035,-.115),'hr':(4,0,0),'ch':(6,0,14),'hd':(8,0,-8)}); up_=P((-.08,-.525,1.28),**{**B,'hp':(0,.03,-.09),'hr':(1,0,0),'ch':(-3,0,12),'hd':(-16,0,-3)})
    loose=up(S,hp=(0,.10,-.05),hr=(-3,0,0),fL=(.13,-.05,.10,8,0),fR=(-.13,.30,.12,-16,14),sp=(-3,0,0),ch=(-6,0,-18),hd=(-6,0,8),r=(-.42,-.10,1.22),rb=(.2,-.3,1),pR=(-1,.5,-.3),opR=(34,),l=(.34,-.16,1.10),lb=(-.3,-.5,.8),pL=(1,.5,-.2),op=(32,))
    ST=dict(hp=(0,.10,-.045),fL=(.13,-.04,.10,8,0),fR=(-.13,.26,.10,-16,0))
    bent=up(S,**{**ST,'hp':(0,.13,-.13)},hr=(20,0,0),sp=(9,0,0),ch=(12,0,0),hd=(4,0,0),r=(-.18,-.12,.80),rb=(.3,-.8,-.3),pR=(-.8,.6,.2),opR=(20,),l=(.18,-.14,.80),lb=(-.3,-.8,-.3),pL=(.8,.6,.2),op=(20,))
    bent2=up(bent,ch=(15.5,0,0),hd=(8,0,0),hp=(0,.13,-.137)); rise=up(S,**ST,hr=(3,0,0),ch=(2,0,-2),hd=(-3,0,0),r=(-.24,-.16,.98),l=(.23,-.04,.86))
    palm=up(S,**ST,r=(-.08,-.27,1.25),rb=(-1,-.2,.1),pR=(-.9,.45,-.65),hR=(.45,-.75,.55),hL=(.1,-.12,-1),hw=(1,),fo=(.88,),ch=(5,0,4),hd=(20,0,-7)); fist=up(palm,fo=(0,),r=(-.09,-.27,1.27),hd=(17,0,-7))
    return spline([(0,S),(20,near),(34,on),(46,on),(64,mid),(84,low),(92,low),(97,grab),(108,bow),(124,pull),(140,bow),(154,up_),(161,up_),(168,loose),(174,loose),(186,bent),(192,bent2),(198,bent),(203,bent2),(212,rise),(222,palm),(232,palm),(239,fist),(250,fist),(270,S)],270,False)
def wake():
    """asleep in bed, hears the door, sits up, rubs his eyes, swings his legs out, slumps on the edge, stands and stretches.
    He ends at the origin facing -Y. The bed is behind him: near edge y=.405, middle y=1.08, top z=.66, pillow toward +X."""
    at=lambda x,y,z:tuple(np.array((x,y,z))-H0); L=K.LIFT; h=lambda x,y,z:(x,y,z-L+(.8*K.SHD if z-L<.92 else 0)); W=dict(F,tail=(0,0),yaw=(0,),kp=(0,0,0))
    lie=dict(W,hp=at(.16,1.08,.785),hr=(-90,0,-90),sp=(2,0,0),ch=(5,0,0),hd=(16,0,-22),kp=(0,0,3),fL=(-.80,.99,.76,-90,-72),fR=(-.79,1.17,.76,-90,-70),
        l=h(.16,.76,.76),lb=(.2,0,1),pL=(.8,.7,-.2),op=(26,),r=h(.44,1.03,.935),rb=(.8,-.2,.5),pR=(-1,.5,-.1),opR=(20,))
    br=up(lie,ch=(7.5,0,0),r=h(.44,1.03,.947)); jolt=up(br,hd=(34,0,6),ch=(12,0,0),sp=(6,0,0),r=h(.40,1.0,.965)); flop=up(lie,hd=(12,0,20),r=h(.52,1.08,.935))
    half=dict(W,hp=at(.14,1.08,.775),hr=(-52,0,-90),sp=(16,0,0),ch=(18,0,4),hd=(14,0,4),kp=(0,0,3),fL=(-.70,.98,.76,-90,-66),fR=(-.66,1.18,.76,-90,-66),
        l=h(.46,.72,.74),lb=(0,-1,.2),pL=(.3,1,.1),op=(30,),r=h(.46,1.42,.74),rb=(0,1,.2),pR=(-.3,1,.1),opR=(30,))
    sit=up(half,hp=at(.13,1.08,.775),hr=(-14,0,-90),sp=(14,0,0),ch=(16,0,0),hd=(12,0,0),fL=(-.62,.97,.77,-90,-52),fR=(-.56,1.19,.77,-90,-52),l=h(.22,.74,.74),r=h(.22,1.42,.74))
    rub=up(sit,ch=(20,0,4),hd=(20,0,8),r=h(-.085,1.035,1.385),rb=(.1,-.2,1),pR=(-.7,-.6,-.8),opR=(8,)); rub2=up(rub,r=h(-.085,1.06,1.37),hd=(23,0,3)); look=up(sit,hr=(-12,0,-86),hd=(-2,0,46),ch=(10,0,10),l=h(.20,.70,.74))
    swing=dict(W,hp=at(.06,.86,.79),hr=(-20,0,-46),sp=(12,0,4),ch=(12,0,6),hd=(4,0,20),kp=(0,-.6,1.6),fL=(-.22,.30,.70,-46,-24),fR=(-.42,.50,.74,-46,-24),
        l=h(.36,.72,.74),lb=(.2,-1,.2),pL=(.5,1,.1),op=(30,),r=h(-.04,1.22,.74),rb=(-.2,.8,.2),pR=(-.4,1,.1),opR=(30,))
    edge=dict(W,hp=at(0,.56,.765),hr=(4,0,0),sp=(14,0,0),ch=(15,0,0),hd=(8,0,0),kp=(0,-.4,.4),fL=(.12,.06,.10,8,0),fR=(-.11,.09,.10,-8,0),
        l=h(.29,.47,.73),lb=(-.2,-1,.1),pL=(.5,1,.2),op=(24,),r=h(-.29,.47,.73),rb=(.2,-1,.1),pR=(-.5,1,.2),opR=(24,))
    neck=up(edge,sp=(10,0,0),ch=(10,0,-4),hd=(12,-8,-10),r=h(-.09,.50,1.375),rb=(.8,.5,.4),pR=(-1,-.2,.1),opR=(10,)); neck2=up(neck,hd=(4,9,10),r=h(-.075,.505,1.36))
    lean=up(edge,hp=at(0,.40,.79),hr=(34,0,0),sp=(12,0,0),ch=(8,0,0),hd=(-26,0,0),l=h(.17,.02,.70),lb=(-.4,-.6,.6),pL=(.8,.8,.1),r=h(-.17,.04,.70),rb=(.4,-.6,.6),pR=(-.8,.8,.1))
    rise=dict(W,hp=(0,.05,-.10),hr=(18,0,0),sp=(5,0,0),ch=(4,0,0),hd=(-14,0,0),fL=(.12,.04,.10,8,0),fR=(-.11,.07,.10,-10,0),l=h(.24,-.10,.86),lb=(-.2,-.9,.3),pL=(.6,1,-.2),op=(30,),r=h(-.24,-.08,.86),rb=(.2,-.9,.3),pR=(-.6,1,-.2),opR=(30,))
    up_=dict(W,hp=(0,-.015,.012),hr=(-5,0,0),sp=(-7,0,0),ch=(-9,0,0),hd=(-14,0,0),fL=(.12,.03,.115,8,8),fR=(-.11,.05,.115,-10,8),l=h(.17,.05,2.02),lb=(-.6,.5,.2),pL=(1,.2,.1),op=(6,),r=h(-.17,.05,2.02),rb=(.6,.5,.2),pR=(-1,.2,.1),opR=(6,))
    side=up(up_,hr=(-4,5,0),sp=(-5,8,0),ch=(-6,8,0),hd=(-8,8,0),l=h(.34,.05,1.96),r=h(.02,.05,1.98)); out_=dict(W,hp=(-.01,.0,-.02),hr=(1,0,-4),sp=(2,0,0),ch=(3,0,0),hd=(4,0,2),fL=(.13,-.02,.10,10,0),fR=(-.105,.045,.10,-15,0),l=h(.52,-.04,1.34),lb=(-.1,-1,.1),pL=(.6,1,-.3),op=(30,),r=h(-.52,-.04,1.34),rb=(.1,-1,.1),pR=(-.6,1,-.3),opR=(30,))
    end={k:v for k,v in S0.items() if k in lie or k in('hp','hr')}
    return spline([(0,lie),(14,br),(24,jolt),(34,flop),(50,flop),(64,half),(78,sit),(90,rub),(97,rub2),(104,rub),(111,rub2),(122,look),(130,look),(146,swing),(162,edge),(172,edge),(182,neck),(192,neck2),(202,neck),(214,edge),(226,lean),(238,rise),(256,up_),(268,side),(278,up_),(292,out_),(308,dict(W,**end))],308,False)
MS=dict(F,hp=(.012,0,-.012),hr=(0,2,4),sp=(0,-1,0),ch=(0,0,0),hd=(2,2,0),fL=(.085,-.02,.10,10,0),fR=(-.095,.03,.10,-14,0),l=(.055,-.215,1.000),lb=(-.9,-.1,.25),pL=(1,.35,-.5),r=(-.050,-.235,1.010),rb=(.9,-.1,.25),pR=(-1,.35,-.5),op=(26,),opR=(26,),tail=(0,0))
def mstand(): b=up(MS,hp=(.010,0,-.018),ch=(1.6,0,0),hd=(0,3,3),l=(.055,-.217,.995),r=(-.050,-.237,1.005)); return spline([(0,MS),(36,b),(72,MS)],72,True)
def mstir():
    o=[]
    for i in range(41): t=2*pi*i/40; o.append({k:np.array(v,float) for k,v in up({**dict(cf=(0,)),**MS},hr=(3,0,0),ch=(5+sin(t),0,3*cos(t)),hd=(15,0,-4+2*cos(t)),r=(-.10+.055*cos(t),-.40+.045*sin(t),1.155),rb=(.3,-.2,1),pR=(-.8,.4,-.6),opR=(0,),l=(.215,-.06,1.02),lb=(-.3,-.9,.1),pL=(1,.4,-.2)).items()})
    return o
def mtalk():
    b=up(MS,r=(-.20,-.33,1.16),rb=(.5,0,1),pR=(-.7,.5,-.9),opR=(34,),hd=(-3,4,3),ch=(2,0,3)); c=up(b,r=(-.25,-.34,1.24),hd=(4,-3,5)); return spline([(0,MS),(9,b),(19,c),(29,b),(39,c),(50,b),(62,MS)],62,False)
def mhips():
    a=up(MS,l=(.175,-.030,1.075),lb=(-.20,-.88,.10),pL=(1,.25,-.1),r=(-.175,-.030,1.075),rb=(.20,-.88,.10),pR=(-1,.25,-.1),op=(0,),opR=(0,),hd=(4,5,0)); return spline([(0,a),(30,up(a,hd=(2,7,4),ch=(1.5,0,0))),(60,a)],60,True)
def mwalk():
    o=free(gait(32,.20,.05,False,True)); return o
def unhood():
    '''both hands to the rim of the hood, lift it back over the head, let go behind the shoulders, shake the hair loose'''
    L=dict(lb=(-.3,-.4,1),rb=(.3,-.4,1),pL=(1,.25,-.7),pR=(-1,.25,-.7),op=(18,),opR=(18,))
    g=up(MS,l=(.125,-.175,1.560),r=(-.125,-.175,1.560),hd=(7,0,0),ch=(1,0,0),**L); t=up(g,l=(.120,-.130,1.700),r=(-.120,-.130,1.700),hd=(3,0,0),ch=(-2,0,0)); b=up(g,l=(.150,.020,1.640),r=(-.150,.020,1.640),hd=(6,0,0),ch=(-3,0,0)); e=up(g,l=(.170,.010,1.500),r=(-.170,.010,1.500),hd=(8,0,0),ch=(0,0,0)); dn=up(MS,l=(.23,-.12,1.02),r=(-.23,-.12,1.02),hd=(4,0,-8)); k=up(MS,hd=(-3,2,9),l=(.10,-.20,.99),r=(-.10,-.21,.99))
    return spline([(0,MS),(16,g),(22,g),(31,t),(40,b),(49,e),(62,dn),(72,k),(90,MS)],90,False)
def seated(B,mom=False):
    """the pose at the table. The origin is where they stand in front of the chair: seat centre at y=.22, seat top z=.475, table edge y=-.14 (top z=.78), bowl at y=-.31."""
    L=K.LIFT; h=lambda x,y,z:(x,y,z-L); T=dict(F,tail=(0,0)); HZ=.592-H0[2]
    base=up(B,**T,hp=(0,.215,HZ),hr=(5,0,0),sp=(5,0,0),ch=(6,0,0),hd=(4,0,0),fL=(.105,-.25,.10,6,0),fR=(-.105,-.20,.10,-6,0),
        l=h(.215,-.225,.835),lb=(-.55,-.75,.25),pL=(1,.35,-.45),op=(16,),r=h(-.215,-.225,.835),rb=(.55,-.75,.25),pR=(-1,.35,-.45),opR=(8,))
    return base,h,HZ
def sitDown(B,mom=False):
    """steps back against the chair, a hand on the table edge, and sits"""
    s,h,HZ=seated(B,mom); st=up(B,**F); 
    lean=up(st,hp=(0,.045,-.10),hr=(24,0,0),sp=(8,0,0),ch=(5,0,0),hd=(-14,0,0),fL=(.105,-.05,.10,6,0),fR=(-.105,-.02,.10,-6,0),l=h(.24,-.17,.87),lb=(-.4,-.85,.2),pL=(1,.5,-.2),op=(26,),r=h(-.24,-.17,.87),rb=(.4,-.85,.2),pR=(-1,.5,-.2),opR=(26,))
    low=up(lean,hp=(0,.16,-.34),hr=(30,0,0),sp=(10,0,0),hd=(-20,0,0),fL=(.105,-.14,.105,6,0),fR=(-.105,-.06,.10,-6,0)); land=up(s,hp=(0,.212,HZ-.008),hr=(11,0,0),ch=(9,0,0),hd=(-2,0,0),l=lean['l'],r=lean['r'],lb=lean['lb'],rb=lean['rb'],op=(26,),opR=(26,))
    return spline([(0,st),(12,lean),(25,low),(35,land),(50,up(land,hp=(0,.215,HZ),hr=(6,0,0))),(62,s)],62,False)
def sitIdle(B,mom=False):
    s,h,HZ=seated(B,mom); b=up(s,ch=(8,0,0),hd=(2,0,3),hp=(0,.215,HZ-.002)); return spline([(0,s),(40,b),(80,s)],80,True)
def read(B,mom=False):
    """in the armchair with an open book on her lap, 240 frames. The right hand turns a page between 150 and 186; the game draws the book and the page."""
    s,h,HZ=seated(B,mom); HZ+=.110; k=dict(hp=(0,.225,HZ),hr=(-4,0,0),sp=(3,0,0),ch=(7,0,0),fL=(.105,-.24,.10,6,0),fR=(-.105,-.20,.10,-6,0),lb=(-.35,-.70,.62),pL=(1,.30,-.75),rb=(.35,-.70,.62),pR=(-1,.30,-.75),op=(10,),opR=(10,))
    a=up(s,l=h(.150,-.165,0.980),r=h(-.150,-.165,0.980),hd=(17,0,5),**k); b=up(a,ch=(8,0,0),hd=(18,0,-5)); c=up(a,hd=(16,0,4))
    lift=up(a,r=h(-.120,-.185,1.035),hd=(16,0,-4)); over=up(a,r=h(.010,-.200,1.080),rb=(.75,-.45,.45),hd=(15,0,2)); down=up(a,r=h(.060,-.190,1.035),rb=(.80,-.45,.30),hd=(17,0,6))
    return spline([(0,a),(60,b),(110,c),(144,b),(156,lift),(168,over),(178,down),(198,a),(240,a)],240,True)
def eat(B,mom=False):
    """one spoonful in 96 frames: dips at 14, drinks at 46-56, back down by 78. The game holds a spoon in the right hand, its tip on the thumb side."""
    s,h,HZ=seated(B,mom); m=up(s,l=h(.150,-.300,.845),lb=(-.7,-.6,.3))
    over=up(m,r=h(-.135,-.300,.945),rb=(.80,-.15,-.42),pR=(-1,.3,-.25),opR=(4,),hr=(8,0,0),ch=(9,0,2),hd=(12,0,0)); dip=up(over,r=h(-.125,-.300,.905),hd=(14,0,0)); scoop=up(dip,r=h(-.105,-.345,.910),rb=(.86,-.10,-.30))
    lift=up(over,r=h(-.140,-.320,.965),rb=(.95,.05,-.02),pR=(-.8,.4,-.8),hr=(10,0,0),ch=(12,0,2),hd=(9,0,0)); sip=up(lift,r=h(-.122,-.200,1.070),rb=(.93,.34,.06),hr=(12,0,0),sp=(8,0,0),ch=(14,0,2),hd=(7,0,-3)); tip=up(sip,rb=(.90,.40,.14),hd=(1,0,-3),r=h(-.116,-.195,1.080))
    return spline([(0,over),(14,dip),(21,scoop),(33,lift),(46,sip),(56,tip),(66,up(lift,hd=(4,0,0))),(96,over)],96,True)

# Zaria's talking: small, dry and a little strange. One gesture per clip, from her folded hands and back to them
def zt(keys,n): return spline([(0,MS)]+[(f,up(MS,**k)) for f,k in keys]+[(n,MS)],n,False)
def zAsk():
    """a question: one palm turns up toward you, head to one side"""
    a=dict(r=(-.20,-.30,1.10),rb=(-.75,-.2,.55),pR=(-.6,.45,-1),opR=(24,),hr=(1,2,8),ch=(2,0,4),hd=(1,9,-7)); return zt([(10,a),(18,{**a,'r':(-.27,-.40,1.17),'hd':(-2,11,-9)}),(36,{**a,'r':(-.28,-.40,1.16),'hd':(1,12,-9)}),(48,{**a,'r':(-.18,-.27,1.05),'hd':(2,4,0)})],62)
def zThink():
    """thinks about it: a finger to her chin, the other hand under the elbow, eyes away"""
    a=dict(l=(-.085,-.215,1.075),lb=(-.5,-.2,.8),pL=(1,.3,-.5),r=(-.050,-.200,1.400),rb=(.35,.3,.9),pR=(-.75,.1,-1),opR=(6,),ch=(2,0,3)); return zt([(14,{**a,'hd':(4,-5,14)}),(28,{**a,'hd':(0,-7,20)}),(42,{**a,'hd':(3,-3,4)}),(52,{**a,'r':(-.055,-.24,1.39),'hd':(-2,2,-2)})],70)
def zHeart():
    """I mean it: the flat hand on her chest, a small nod"""
    a=dict(r=(.01,-.130,1.255),rb=(.35,-.15,.95),pR=(-1,.15,-.6),opR=(18,),ch=(-2,0,-2),hd=(2,-3,3)); return zt([(13,a),(22,{**a,'hd':(8,-3,2)}),(30,{**a,'hd':(0,-2,0)}),(44,{**a,'ch':(0,0,-1),'hd':(3,4,-5)})],64)
def zPoint():
    """listen: leans in, one finger up, two small beats with it"""
    a=dict(hp=(.012,-.03,-.02),hr=(5,2,4),ch=(6,0,5),hd=(-10,0,-4),r=(-.17,-.40,1.30),rb=(.35,-.1,1),pR=(-.7,.35,-1),opR=(6,),l=(.09,-.20,1.03),pL=(1,.4,-.4)); b={**a,'r':(-.165,-.45,1.255),'ch':(8,0,6)}; return zt([(11,a),(17,b),(23,a),(29,b),(37,a),(46,{**a,'r':(-.16,-.30,1.12),'hd':(-3,0,-2)})],62)
def zWide():
    """this is bigger than you think: both hands rise and open, as if something were turning between them"""
    a=dict(op=(26,),opR=(26,),l=(.13,-.33,1.13),lb=(.55,-.3,.75),pL=(.6,.45,-1),r=(-.13,-.33,1.13),rb=(-.55,-.3,.75),pR=(-.6,.45,-1),hd=(5,0,0),ch=(3,0,0)); w={**a,'l':(.33,-.33,1.28),'r':(-.33,-.33,1.28),'ch':(-5,0,0),'hd':(-7,0,0)}
    return zt([(11,a),(24,w),(33,{**w,'l':(.35,-.31,1.31),'r':(-.35,-.31,1.31),'hd':(-9,3,4)}),(46,{**w,'hd':(-3,0,-3)}),(58,{**a,'l':(.12,-.27,1.05),'r':(-.12,-.27,1.05)})],74)
def zAway():
    """never mind: looks off to the side, brushes it away with the back of one hand"""
    a=dict(l=(.20,-.29,1.12),lb=(-.55,-.35,.75),pL=(.7,.45,-1),op=(22,),hd=(3,-3,-12),ch=(1,0,-4)); return zt([(10,a),(18,{**a,'l':(.40,-.27,1.10),'lb':(-.1,-.5,.85),'hd':(5,-6,-22),'ch':(1,0,-8)}),(30,{**a,'l':(.36,-.24,1.05),'lb':(-.1,-.6,.8),'hd':(5,-5,-20)}),(44,{**a,'l':(.17,-.24,1.03),'hd':(1,2,0)})],60)
ZT=dict(Talk2=zAsk,Talk3=zThink,Talk4=zHeart,Talk5=zPoint,Talk6=zWide,Talk7=zAway)

if K.MAG: import castle_moves as C_; F.update(st=(1,)); MS.update(st=(1,)); CLIPS={**C_.MAGE,'Slide':lambda:free(__import__('chase_moves').slide(16,.36,.20,'mage')),'Stumble':lambda:free(__import__('chase_moves').stumble(16,.36,.20,'mage')),'Flee':lambda:free(__import__('chase_moves').flee(16,.36,.20,'mage')),'Hurdle':lambda:free(__import__('chase_moves').hurdle(16,.36,.20,'mage')),'Drink':lambda:free(__import__('animate').drink(MS,-.02)),'Idle':mstand,'Talk':mtalk,**ZT,'Walk':lambda:free(gait(30,.27,.06,False,True)),'Run':lambda:free(gait(20,.36,.18,True,True)),'Unhood':unhood,'PickStaff':lambda:free(__import__('chase_moves').pickstaff(MS)),'Sneak':lambda:free(__import__('animate').low(gait(36,.21,.07,False,True),.21,20)),'Crouch':lambda:free(__import__('animate').crouch(MS,.23,20)),'GetUp':lambda:getUp(MS,dict(F),-1)}; LOOPS=('Flee','Sneak','Crouch','Idle','Walk','Run',*C_.MAGE_L)
elif K.MOM: CLIPS={'Idle':mstand,'Stir':mstir,'Talk':mtalk,'Hips':mhips,'Walk':mwalk}; LOOPS=('Idle','Stir','Hips','Walk')
else: CLIPS={'Idle':lambda:free(idleSheathed()),'Walk':lambda:free(gait(30,.30,.07,False,True)),'Run':lambda:free(gait(20,.44,.24,True,True)),'Talk':talk,'Reach':reach,'Door':lambda:door(S0),'Wake':wake,'MakeBed':makeBed}; LOOPS=('Idle','Walk','Run')

if K.FOLK and not K.MOM: CLIPS={k:CLIPS[k] for k in('Idle','Walk','Run','Talk')}
if K.GAL: CLIPS={'Idle':CLIPS['Hips'],'Stand':mstand,'Talk':mtalk,'Walk':mwalk}; LOOPS=('Idle','Stand','Walk')
if (K.CAS or K.MOM) and not K.FOLK or K.MOM and not K.GAL:
    B_=MS if K.MOM else S0; CLIPS.update(SitDown=lambda:sitDown(B_,K.MOM),SitIdle=lambda:sitIdle(B_,K.MOM),Eat=lambda:eat(B_,K.MOM)); LOOPS=(*LOOPS,'SitIdle','Eat')
    if K.MOM: CLIPS['Read']=lambda:read(B_,True); LOOPS=(*LOOPS,'Read')
