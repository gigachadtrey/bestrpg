"""Running for their lives, jumping over what lies in the way, and the king's sword going from the wall into his hands and from his hands into Owen's.
Thumb direction = rb / lb. Palms up: the thumbs point outward."""
import numpy as np
from math import sin,cos,pi
from animate import up,spline,gait,V
arr=lambda d:{k:np.array(v,float) for k,v in d.items()}
def flee(F,A,lift,who):
    """three strides, and on the third a look back over the left shoulder. Leaning well forward, the arms pumping"""
    g=gait(F,A,lift,True,True); o=[{k:np.array(v,float) for k,v in q.items()} for q in g[:-1]*2+g]; o=o if len(o)%2 else o; N=len(o)-1
    o=[{k:np.array(v,float) for k,v in q.items()} for q in g[:-1]*3+g[:1]]; N=3*F
    for i,q in enumerate(o):
        p=i/F; c=cos(2*pi*(p-.93)); t=(i/N-.56)/.34; w=sin(pi*min(max(t,0),1))**2          # w: how far round he is looking
        q['hr']=q['hr']+V(9,0,0); q['ch']=q['ch']+V(3,0,20*w); q['hd']=q['hd']+V(-9+4*w,0,48*w)
        for n,s in(('l',1),('r',-1)): q[n]=q[n]+V(0,-.05,.05+.03*s*c)
        if who=='dax': q.update(arr(dict(hold=(0,),st=(0,),gs=(0,),op=(-6,),opR=(-6,),fo=(-.28,),tail=(60+8*sin(4*pi*p),12*cos(2*pi*p)))))
        elif who=='mage': b=.03*cos(4*pi*p); q.update(arr(dict(l=(.25,-.20,.90+b),lb=(-.25,-.9,.3),pL=(1,.7,-.2),op=(4,),fo=(-.2,))))      # her left hand holds the robe up, out of the way of her feet
        else: q['coat']=q['coat']+V(9,12); q['op']=q['opR']=V(6)
    return o
def hurdle(F,A,lift,who):
    """over something knee high: off the right foot, left leg first, both feet tucked (highest on frame 9), lands running on frame 18. The game lifts the body"""
    g=flee(F,A,lift,who); a=g[0]; z=g[0]; f=arr(dict(op=(-6,),opR=(-6,),fo=(-.28,))) if who=='dax' else {}
    pre={**a,**arr(dict(hp=(0,-.02,-.13),hr=(20,0,-6),hd=(-14,0,0),fL=(.09,-.20,.24,8,0),fR=(-.09,.16,.13,-40,20),l=(.30,.16,1.08),r=(-.30,.10,1.06)))}
    top={**a,**arr(dict(hp=(0,-.02,.02),hr=(24,0,-14),sp=(6,0,0),ch=(8,0,14),hd=(-22,0,4),fL=(.10,-.56,.62,4,0),fR=(-.20,.34,.64,70,-20),l=(.30,.10,1.16),lb=(-.3,-.8,.5),r=(-.14,-.52,1.42),rb=(.3,-.3,.9)))}
    ld={**a,**arr(dict(hp=(0,-.03,-.15),hr=(18,0,4),hd=(-14,0,0),fL=(.08,-.26,.13,-6,0),fR=(-.10,.30,.42,60,0),l=(.32,-.02,1.02),r=(-.30,-.18,1.10)))}
    if who=='mage':
        for q in(pre,top,ld): q.update(arr(dict(l=(.25,-.24,.98),lb=(-.25,-.9,.3))))
    return spline([(0,a),(3,pre),(9,top),(13,{**top,'fL':V(.09,-.44,.40,-4,0),'fR':V(-.16,.30,.60,66,-10)}),(18,ld),(22,z)],22,False)
def slide(F,A,lift,who):
    """feet first under something chest high: down on the right hip (5), left leg stretched out in front, the right hand trailing on the floor, up again (17) and running (24)"""
    a=flee(F,A,lift,who)[0]; m=who=='mage'
    pre={**a,**arr(dict(hp=(0,.02,-.30),hr=(4,0,-10),sp=(4,0,0),ch=(6,0,4),hd=(-6,0,4),fL=(.10,-.52,.14,-18,0),fR=(-.12,.10,.10,20,10),l=(.34,-.32,.92),r=(-.36,.22,.74)))}
    dn={**a,**arr(dict(hp=(0,.06,-.60),hr=(-26,0,-16),sp=(8,0,2),ch=(10,0,8),hd=(12,0,10),fL=(.10,-.86,.13,-26,0),fR=(-.17,-.26,.09,-4,-24),l=(.30,-.40,.66),lb=(-.4,-.7,.6),r=(-.40,.40,.16),rb=(.3,-.8,.2)))}
    up_={**a,**arr(dict(hp=(0,-.06,-.32),hr=(24,0,-4),sp=(6,0,0),ch=(4,0,0),hd=(-18,0,2),fL=(.09,-.30,.09,0,0),fR=(-.12,.26,.16,36,10),l=(.32,-.02,.86),r=(-.32,-.28,.92)))}
    if m:
        for q in(pre,dn,up_): q.update(arr(dict(l=(.26,-.30,.80 if q is not dn else .56),lb=(-.25,-.9,.3))))
    return spline([(0,a),(3,pre),(6,dn),(11,{**dn,'hp':V(0,.05,-.605),'hr':V(-23,0,-14)}),(15,dn),(20,up_),(25,a)],25,False)
def stumble(F,A,lift,who):
    """caught a foot on something: pitches forward, arms flung out, three wild steps, and running again"""
    a=flee(F,A,lift,who)[0]
    b={**a,**arr(dict(hp=(.02,-.10,-.16),hr=(36,4,-10),sp=(8,0,0),ch=(4,0,8),hd=(-26,0,0),fL=(.10,.34,.40,60,0),fR=(-.10,-.24,.10,0,0),l=(.44,-.50,1.02),lb=(-.3,-.6,.7),r=(-.46,-.36,1.16),rb=(.3,-.6,.7)))}
    c={**b,**arr(dict(hp=(-.03,-.14,-.27),hr=(46,-5,10),fL=(.12,-.46,.12,-4,0),fR=(-.10,.36,.30,56,0),l=(.40,-.62,.70),r=(-.44,-.10,1.12)))}
    d={**b,**arr(dict(hp=(.02,-.08,-.17),hr=(28,3,-6),fL=(.10,.30,.30,50,0),fR=(-.10,-.36,.11,-4,0),l=(.40,-.16,1.10),r=(-.38,-.44,.98)))}
    return spline([(0,a),(4,b),(10,c),(16,d),(24,a)],24,False)
# ---- the sword. It lies across both palms, his hands .54 apart; Owen's go between them
PALM=dict(rb=(-1,0,.12),lb=(1,0,.12),pR=(-.7,.55,-1),pL=(.7,.55,-1),op=(10,),opR=(10,),hR=(0,-1,.10),hL=(0,-1,.10),hw=(.85,))
def king(RS):
    P=lambda w,y,z,**k:up(RS,**PALM,r=(-w,y,z),l=(w,y,z),**k); see=P(.25,-.38,1.40,hd=(-8,0,0)); under=P(.27,-.50,1.455,hp=(0,-.02,.0),hr=(3,0,0),hd=(-10,0,0)); lift=P(.27,-.50,1.535,hp=(0,-.02,.012),hr=(3,0,0),hd=(-13,0,0)); off=P(.27,-.40,1.50,hd=(-8,0,0)); hold=P(.27,-.33,1.075,hd=(13,0,0),ch=(2,0,0)); lo=P(.27,-.33,1.055,hd=(15,0,0),ch=(3,0,0),hp=(0,0,-.02))
    give=P(.27,-.52,1.06,hr=(5,0,0),sp=(3,0,0),ch=(4,0,0),hd=(-2,0,0),hp=(0,.02,-.02)); free=P(.31,-.48,.985,hr=(4,0,0),ch=(2,0,0),hd=(4,0,0)); back=P(.25,-.28,.98,hd=(2,0,0))
    return dict(TakeDown=lambda:spline([(0,RS),(16,see),(28,under),(34,under),(43,lift),(54,off),(72,lo),(82,hold)],82,False),Hold=lambda:spline([(0,hold),(30,up(hold,r=(-.27,-.33,1.068),l=(.27,-.33,1.068),ch=(1,0,0))),(60,hold)],60,True),HandOver=lambda:spline([(0,hold),(18,give),(48,give),(60,free),(72,back),(90,RS)],90,False))
def receive(S):
    """both hands under it (22), the weight comes into them (36), he draws it in and looks along the blade (62 to 120)"""
    P=lambda w,y,z,**k:up(S,**{**PALM,'hold':(0,)},r=(-w,y,z),l=(w,y,z),**k); r=P(.125,-.50,1.105,hr=(4,0,0),hd=(8,0,0)); w=P(.125,-.49,1.075,hr=(4,0,0),hd=(14,0,0),hp=(0,0,-.03),ch=(3,0,0)); i=P(.135,-.36,1.13,hd=(17,0,-6)); i2=P(.135,-.36,1.15,hd=(15,0,10),ch=(-1,0,2))
    return spline([(0,S),(14,P(.135,-.36,1.02,hd=(4,0,0))),(22,r),(32,r),(38,w),(46,r),(62,i),(90,i2),(120,i)],120,False)

def unlock(S,h=1.09):
    """the key comes out of the pocket (14), he looks at it (28), into the lock (46, home at 54), round it goes (62 to 80), he lets go (90), both palms on the door (104), leans in (112) and walks it open (to 150)"""
    A_=dict(pR=(-.8,.5,-1),op=(-20,),hw=(.8,)); P=lambda **k:up(S,**{**A_,**k}); UP=(.35,0,1); SD=(-1,0,.12); IN=(0,-1,.02)
    dig=P(r=(-.27,-.02,.90),rb=(.5,-.6,-.2),hR=(0,-.2,-1),hd=(14,0,-16),hr=(3,0,-4)); see=P(r=(-.10,-.33,1.24),rb=UP,hR=(.1,-1,.35),hd=(13,0,-6),op=(-24,))
    at=P(r=(-.24,-.44,h),rb=UP,hR=IN,hr=(7,0,0),hd=(15,0,-12),hp=(0,-.02,-.02)); inn=P(r=(-.24,-.52,h),rb=UP,hR=IN,hr=(9,0,0),hd=(16,0,-14),hp=(0,-.03,-.03),op=(-26,))
    tw=P(r=(-.24,-.52,h),rb=SD,hR=IN,hr=(9,3,-3),ch=(0,3,-3),hd=(17,4,-14),hp=(0,-.03,-.03),op=(-26,)); go=P(r=(-.25,-.36,h-.01),rb=(-.4,0,1),hR=IN,hd=(8,0,-8),op=(8,))
    pl=lambda y,z,**k:up(S,**{**dict(r=(-.24,y,z),l=(.24,y,z),rb=(.9,0,.3),lb=(-.9,0,.3),hR=(0,-.25,1),hL=(0,-.25,1),pR=(-1,.4,-.7),pL=(1,.4,-.7),op=(10,),opR=(10,),hw=(.9,),hold=(0,)),**k})
    on=pl(-.44,1.20,hd=(2,0,0)); ln=pl(-.40,1.20,hr=(17,0,0),hp=(0,-.06,-.07),hd=(-10,0,0),fL=(.09,-.24,.07,0,0),fR=(-.10,.34,.13,30,20))
    st=lambda s:{**ln,**arr(dict(fL=(.09,-.26,.07,0,0) if s>0 else (.09,.30,.13,30,20),fR=(-.09,-.26,.07,0,0) if s<0 else (-.09,.30,.13,30,20),hr=(17,0,4*s)))}
    return spline([(0,S),(14,dig),(28,see),(34,see),(46,at),(54,inn),(62,inn),(80,tw),(86,tw),(92,go),(104,on),(112,ln),(121,st(-1)),(130,st(1)),(139,st(-1)),(152,on),(170,S)],170,False)

def pickstaff(S):
    """down on one knee (24), both hands round the staff on the floor (30), up with it across her (56), she stands it up in her right hand (84) and looks up at the moon on it"""
    A_=dict(rb=(.95,-.1,.3),lb=(-.95,-.1,.3),pR=(-1,.3,.2),pL=(1,.3,.2),op=(4,),opR=(4,),hw=(.6,)); P=lambda **k:up(S,**{**A_,**k})
    lo=dict(hp=(0,.02,-.38),fL=(.11,-.30,.09,0,0),fR=(-.10,.32,.12,48,0)); a=P(hp=(0,0,-.12),hr=(18,0,0),hd=(12,0,0),fL=(.10,-.22,.10,0,0),fR=(-.10,.20,.12,24,0),r=(-.24,-.38,.72),l=(.24,-.38,.72))
    dn=P(**lo,hr=(34,0,0),sp=(12,0,0),ch=(12,0,0),hd=(4,0,0),r=(-.21,-.44,.13),l=(.21,-.44,.13),op=(16,),opR=(16,)); gr=P(**lo,hr=(35,0,0),sp=(12,0,0),ch=(12,0,0),hd=(4,0,0),r=(-.21,-.44,.105),l=(.21,-.44,.105),op=(-14,),opR=(-14,))
    G=dict(op=(-14,),opR=(-14,)); mid=P(**G,hp=(0,0,-.16),hr=(16,0,0),ch=(6,0,0),hd=(10,0,0),fL=(.10,-.22,.10,0,0),fR=(-.10,.20,.12,24,0),r=(-.21,-.40,.66),l=(.21,-.40,.66)); hi=P(**G,r=(-.21,-.36,1.02),l=(.21,-.36,1.02),hd=(14,0,0))
    up_=P(**G,r=(-.27,-.31,1.07),rb=(.1,-.25,1),l=(.02,-.34,1.24),lb=(-.4,-.2,.9),hd=(-2,0,-6)); st=P(opR=(-14,),r=(-.29,-.27,1.05),rb=(.05,-.15,1),l=(.20,-.12,.92),lb=(-.35,-.8,.3),op=(8,),hd=(-12,0,-7),ch=(-2,0,-2))
    return spline([(0,S),(10,a),(24,dn),(30,gr),(36,gr),(48,mid),(60,hi),(76,up_),(88,st),(120,{**st,'hd':V(-9,0,-4)}),(150,st)],150,False)
