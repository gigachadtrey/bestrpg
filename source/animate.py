"""Pose solver + clips. Poses are written as foot / grip targets; IK is solved here and baked to every bone."""
import os,numpy as np
from math import sin,cos,pi,radians
from mathutils import Matrix,Quaternion
from scipy.interpolate import PchipInterpolator,CubicSpline
import sculpt as K
if not K.ALT: import cloth
V=K.V;nz=K.nz
def Rx(d):a=radians(d);return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def Ry(d):a=radians(d);return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
def Rz(d):a=radians(d);return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
E=lambda e:Rz(e[2])@Ry(e[1])@Rx(e[0])      # (pitch: + = lean forward is -x.. see below, roll, yaw)
def frame(a,b): a=nz(a); b=nz(b-a*np.dot(a,b)); return np.stack([a,b,np.cross(a,b)],1)
def ik(A,T,l1,l2,pole):
    d=T-A; L=np.linalg.norm(d); L=min(L,(l1+l2)*.998); u=nz(d); T=A+u*L
    x=(l1*l1-l2*l2+L*L)/(2*L); h=np.sqrt(max(l1*l1-x*x,0)); p=nz(pole-u*np.dot(pole,u)); return A+u*x+p*h,T
D=dict(hp=(0,0,0),hr=(0,0,0),sp=(0,0,0),ch=(0,0,0),hd=(0,0,0),fL=(.13,0,.10,8,0),fR=(-.13,0,.10,-8,0),
       g=(-.30,-.10,.95),b=(0,-1,0),pR=(-.6,.6,-.5),l=(.32,-.05,.92),lb=(0,-1,0),pL=(.6,.6,-.5),two=(0,),op=(0,),tail=(0,0),coat=(0,0),floor=(0,),
       r=(-.32,-.05,.92),rb=(0,-1,0),hold=(1,),opR=(0,),gs=(0,),st=(0,),ftw=(.6,),cf=(0,),yaw=(0,),fo=(0,),hw=(0,),hR=(0,0,1),hL=(0,0,1),kp=(0,0,0),wr=(0,),wo=(0,),lim=(0,))   # wr: turns the sword round the way the hand points (it rolls through the fingers, the arm stays still), wo: opens the fingers for it. cf: grip target rides with the chest (for drawing on the move); yaw: turns the finished pose, for spins
# fo: free hands open flat; hw: how far the free hands follow hR/hL (way the hand points) and rb/lb (thumb side) exactly
# r/rb: free right hand; hold: hand on the grip; gs: grip pulled to its place on his back; st: sword clipped to the back
STOW=np.stack([K.STOW_D,K.STOW_E,np.cross(K.STOW_D,K.STOW_E)],1)@np.stack([K.f0,K.h0,np.cross(K.f0,K.h0)],1).T
def slerp(A,B,t):
    a=Matrix(A.tolist()).to_quaternion();b=Matrix(B.tolist()).to_quaternion(); return np.array(a.slerp(b if a.dot(b)>0 else -b,float(t)).to_matrix())
def turn(prev,tgt,axis,lim,gain=1.):
    """swing prev toward tgt (both square to axis) by at most lim degrees: no single-frame flips"""
    pr=lambda v:v-axis*np.dot(v,axis)
    if prev is None or np.linalg.norm(pr(prev))<.05: return nz(pr(tgt))
    a=nz(pr(prev)); t=pr(tgt)
    if np.linalg.norm(t)<1e-4: return a
    an=np.arctan2(np.dot(axis,np.cross(a,t)),np.dot(a,t)); an=np.clip(an*gain,-radians(lim),radians(lim)); return a*cos(an)+np.cross(axis,a)*sin(an)
def aim(prev,tgt,lim):
    if prev is None: return nz(tgt)
    c=np.cross(prev,tgt); n=np.linalg.norm(c); an=np.arctan2(n,np.dot(prev,tgt))
    if an<=radians(lim) or n<1e-6: return nz(tgt)
    return prev*cos(radians(lim))+np.cross(c/n,prev)*sin(radians(lim))
def smin(a,b,k=.04): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)      # the smaller of two, without a corner
SW=[(np.cos(t),np.sin(t)) for t in np.radians(np.arange(-180,180,4))]
def natural(sj,G,l1,l2,pole,Rc,s,prev):
    """lim=1: only what a shoulder can do. A hand behind the back stays low and near, and the elbow is turned round the line from shoulder to hand
    until the upper arm is not rolled past its stop (about 80 inward, 70 outward). Everything in the frame of the chest, mirrored for the right arm"""
    M=np.diag([s,1.,1.]); v=M@(Rc.T@(G-sj)); low=np.clip((-.08-v[2])/.30,0,1); v[1]=smin(v[1],.09+.21*low+.30*max(v[0],0)); 
    if v[1]>0: v[0]=-smin(-v[0],.02+.10*low)
    L=np.linalg.norm(v)
    if L<.22: v=v/(L+1e-9)*.22; L=.22
    G=sj+Rc@(M@v); u=v/L; Lc=min(L,(l1+l2)*.998); x=(l1*l1-l2*l2+Lc*Lc)/(2*Lc); h=np.sqrt(max(l1*l1-x*x,0)); pw=M@(Rc.T@pole); pw=nz(pw-u*np.dot(pw,u)); q2=np.cross(u,pw); pv=None
    if prev is not None: pv=M@(Rc.T@prev); pv=nz(pv-u*np.dot(pv,u))
    P=np.array([pw*c+q2*n for c,n in SW]); El=u*x+P*h; U=El/np.linalg.norm(El,axis=1)[:,None]; D_=u*Lc-El; D_/=np.linalg.norm(D_,axis=1)[:,None]
    # where the elbow points when the arm just falls: backwards, carried along by the swing of the upper arm
    down=np.array([0,0,-1.]); c=np.cross(down,U); d=U@down; b=np.array([0,1.,0]); nt=b+np.cross(c,b)+np.cross(c,np.cross(c,b))/(1+d+.02)[:,None]; ap=-(D_-U*np.sum(D_*U,1)[:,None]); nt-=U*np.sum(nt*U,1)[:,None]
    roll=np.degrees(np.arctan2(np.sum(U*np.cross(nt,ap),1),np.sum(nt*ap,1))); w=np.clip((.75-U[:,2])/.35,0,1)*np.clip((.985-np.sum(D_*U,1))/.02,0,1)
    cost=np.abs(np.arctan2([n for _,n in SW],[c for c,_ in SW]))**2*.5+w*(np.clip(roll-66,0,None)**2+np.clip(-66-roll,0,None)**2)/250+900*np.clip(-.02-El[:,0],0,None)**2*np.clip((El[:,1]+.14)/.10,0,1)+8*np.clip(U[:,1]-.55,0,None)*np.clip(U[:,2]+.25,0,1)
    if pv is not None: cost=cost+.35*(1-P@pv)
    i=int(np.argmin(cost)); a,b_,c_=cost[i-1],cost[i],cost[(i+1)%len(SW)]; f=np.clip(.5*(a-c_)/(a-2*b_+c_+1e-9),-.5,.5); t=radians(-180+4*(i+f)); return G,Rc@(M@(pw*cos(t)+q2*sin(t)))
DROP=float(os.environ.get('DROP','11'))      # relaxed shoulders: collarbones hang this many degrees, less as the arm goes up
def solve(q,mem=None):
    mem={} if mem is None else mem
    q={k:np.array(q.get(k,D[k]),float) for k in D}; q['g'][2]+=K.LIFT; low=lambda z:-.8*K.SHD*float(np.clip((1.04-z)/.12,0,1)); q['l'][2]+=K.LIFT+low(q['l'][2]); q['r'][2]+=K.LIFT+low(q['r'][2]);      # hanging hands come down with the shoulders
    HANG={}
    for k_,p_,h_ in(('l','pL',q['two'][0]),('r','pR',q['hold'][0])):      # ... and hang close to the body, elbows in
        w_=float(np.clip((1.12-q[k_][2])/.14,0,1)*np.clip((.42-abs(q[k_][1]))/.12,0,1))*(1-h_); x_=q[k_][0]; q[k_][0]=x_-np.sign(x_)*w_*float(np.clip(abs(x_)-(.225 if K.ALT else .25),0,.075)); q[p_][0]*=1-.6*w_; HANG[p_[1]]=w_*float(np.clip((abs(x_)-.19)/.05,0,1)*np.clip(1-(-q['hp'][2]-.05)/.08,0,1)*np.clip((1.12-q[k_][2]+K.LIFT)/.12,0,1))
    B=K.BONES; Rr={};H={}
    def put(n,R,h): Rr[n]=R;H[n]=h
    def child(n,p,R=np.eye(3)): put(n,Rr[p]@R,H[p]+Rr[p]@(B[n][0]-B[p][0]))
    put('root',np.eye(3),V(0,0,0)); put('hips',E(q['hr']),B['hips'][0]+q['hp']); child('spine','hips',E(q['sp'])); child('chest','spine',E(q['ch']))
    child('neck','chest',E(q['hd']*.35)); child('head','neck',E(q['hd']*.65)); child('hair_tail','head',Rx(q['tail'][0])@Ry(q['tail'][1])); child('hair_front','head',Rx(-abs(q['tail'][0])*.12))
    if K.MAG: [child(n,K.BONES[n][2]) for n in('hood','shade','fringe','cowl')]
    if K.DAX: child('tail2','hair_tail',Rx(q['tail'][0]*.8)@Ry(q['tail'][1]*.8))
    for s,n in((1,'L'),(-1,'R')):
        t=q['f'+n]; hj=H['hips']+Rr['hips']@(B[f'thigh.{n}'][0]-B['hips'][0]); Fr=Rz(t[3])@Rx(t[4])
        k0,a0=B[f'shin.{n}'][0],B[f'foot.{n}'][0]; h0=B[f'thigh.{n}'][0]; l1=np.linalg.norm(k0-h0); l2=np.linalg.norm(a0-k0)
        pole=Rz(t[3]*.8+q['hr'][2]*.2)@V(.08*s,-1,0)+q['kp']; lu=nz(t[:3]-hj); ku=float(np.clip((lu[2]+.30)/.35,0,1))*K.DAX
        if ku>0:      # raised leg: the kneecap turns up with the thigh, as a real hip and knee do
            w=np.cross(V(0,0,-1),lu); c_=-lu[2]; pl=nz(pole); pole=nz(pl)*(1-ku)+(pl*c_+np.cross(w,pl)+w*np.dot(w,pl)/max(1+c_,.02))*ku
        kn,an=ik(hj,t[:3],l1,l2,pole); f=V(0,-1,0)
        put(f'thigh.{n}',frame(kn-hj,pole)@frame(k0-h0,f).T,hj); put(f'shin.{n}',frame(an-kn,pole)@frame(a0-k0,f).T,kn)
        put(f'foot.{n}',Fr,an); child(f'toe.{n}',f'foot.{n}',Rx(-min(max(t[4],0),46)*.75))
    two=q['two'][0]; bl=nz(q['b']); hold=q['hold'][0]; gs=q['gs'][0]; Rc=Rr['chest']; SG=H['chest']+Rc@(K.STOW_G-V(0,.080 if K.MAG else .045,0)-B['chest'][0])
    cf=q['cf'][0]
    if cf>0: q['g']=q['g']*(1-cf)+(H['chest']+Rc@(q['g']-B['chest'][0]))*cf; bl=nz(bl*(1-cf)+Rc@bl*cf); q['r']=q['r']*(1-cf)+(H['chest']+Rc@(q['r']-B['chest'][0]))*cf
    if gs>0: q['g']=q['g']*(1-gs)+SG*gs; bl=nz(bl*(1-gs)+Rc@K.STOW_D*gs)
    for s,n in((-1,'R'),(1,'L')):
        w,h,f,nn=K.handframe(s); sg=np.sign(np.dot(np.cross(h,f),nn))
        # clavicle leans a little toward the target
        G=q['g']*hold+q['r']*(1-hold) if n=='R' else (q['g']-bl*.125)*two+q['l']*(1-two); F=nz(bl*hold+nz(q['rb'])*(1-hold)) if n=='R' else nz(bl*two+nz(q['lb'])*(1-two))
        child(f'shoulder.{n}','chest'); sj=H[f'shoulder.{n}']+Rr[f'shoulder.{n}']@(B[f'upperarm.{n}'][0]-B[f'shoulder.{n}'][0]); dz=np.clip((G-sj),-.4,.4)
        child(f'shoulder.{n}','chest',Rz(np.clip(-dz[1]*s*-32*-1,-14,14))@Ry(np.clip(-s*(dz[2]+.25)*28,-16,16)+s*DROP*float(np.clip(1-(dz[2]-.02)/.30,0,1))))
        sj=H[f'shoulder.{n}']+Rr[f'shoulder.{n}']@(B[f'upperarm.{n}'][0]-B[f'shoulder.{n}'][0])
        e0,w_0,s0=B[f'forearm.{n}'][0],B[f'hand.{n}'][0],B[f'upperarm.{n}'][0]; l1=np.linalg.norm(e0-s0);l2=np.linalg.norm(w_0-e0)
        pole=Rr['chest']@q['p'+n]; W=G.copy(); LL_=np.linalg.norm(W-sj); W=sj+(W-sj)/LL_*max(LL_,LL_+(.984*(l1+l2)+.080-LL_)*HANG[n]); G=W.copy(); hk=hold if n=='R' else two; m=mem.setdefault(n,{});
        if q['lim'][0]>0 and hk<.5: o_=m['h']*.082 if 'h' in m else 0; G,pole=natural(sj,G-o_,l1,l2,pole,Rr['chest'],s,m.get('p')); W=G.copy(); G=G+o_
        hw=q['hw'][0]*(1-hk); hdr=nz(q['h'+n]); U=nz(q['rb'] if n=='R' else q['lb'])
        for _ in range(10):
            u=nz(W-sj); p=turn(m.get('p'),pole,u,24); el,wr=ik(sj,W,l1,l2,p); d=nz(wr-el)
            if hk<1:      # free hand: thumb follows the wish, eased toward the arm's natural neutral grip
                fN=(sj-el)-d*np.dot(sj-el,d); fN=fN/(np.linalg.norm(fN)+1e-6); Ff=nz(U-d*np.dot(U,d)+.55*fN); F=nz(bl*hk+(Ff*(1-hw)+U*hw)*(1-hk)+1e-4*fN)
            else: F=bl
            if hk<1 or (n=='R' and q['st'][0]>0): F=aim(m.get('F'),F,24)
            hd=nz(d*(1-hw)+hdr*hw)
            if q['lim'][0]>0: hd=aim(d,hd,55); F=nz(F-hd*np.dot(F,hd))      # a wrist bends so far and no further
            hd=turn(m.get('h'),hd,F,24,.6); nn2=np.cross(hd,F)*sg; W=G-hd*.082-nn2*.034
        u=nz(W-sj); p=turn(m.get('p'),pole,u,24); el,wr=ik(sj,W,l1,l2,p); d=nz(wr-el); hn=-np.cross(u,p); hn0=-np.cross(nz(w_0-s0),V(0,1,0))
        put(f'upperarm.{n}',frame(el-sj,hn)@frame(e0-s0,hn0).T,sj)      # rolled by the elbow hinge, which never degenerates
        Rh=np.stack([hd,F,np.cross(hd,F)],1)@np.stack([h,f,np.cross(h,f)],1).T
        # forearm shares part of the wrist twist so the sleeve does not candy-wrap
        base=frame(d,hn)@frame(w_0-e0,hn0).T; Fp=F-d*np.dot(F,d); al=0.
        if np.linalg.norm(Fp)>.15:
            z=base@nz(f-nz(w_0-e0)*np.dot(f,nz(w_0-e0))); al=np.arctan2(np.dot(d,np.cross(z,Fp)),np.dot(z,Fp))
        al*=float(q['ftw'][0]); al0=m.get('tw',al); al=al0+np.clip(al-al0,-radians(22),radians(22))
        put(f'forearm.{n}',np.array(Matrix.Rotation(al,3,tuple(d)))@base,el); m.update(p=p,F=F,h=hd,tw=al)
        put(f'hand.{n}',Rh,wr); o=q['op'][0]*(1-two) if n=='L' else q['opR'][0]*(1-hold)+q['wo'][0]
        ax=Matrix.Rotation(radians(o*sg*1),3,K.Vector(f)) if hasattr(K,'Vector') else Quaternion(tuple(f),radians(o*sg)).to_matrix()
        fo=q['fo'][0]*(1-hk); jt=lambda a:np.array(Quaternion(tuple(f),radians(a*fo*sg)).to_matrix())
        child(f'fingers.{n}',f'hand.{n}',np.array(ax)@jt(19)); child(f'fmid.{n}',f'fingers.{n}',jt(60)); child(f'ftip.{n}',f'fmid.{n}',jt(60)); child(f'fend.{n}',f'ftip.{n}',jt(58)); child(f'thumb.{n}',f'hand.{n}',jt(46))
    st=q['st'][0]; Rw=Rr['hand.R']; Hw=H['hand.R']+Rw@(B['weapon'][0]-B['hand.R'][0])
    if abs(q['wr'][0])>1e-6: Rw=np.array(Matrix.Rotation(radians(q['wr'][0]),3,tuple(mem['R']['h'])))@Rw
    if st>0: Rw=slerp(Rw,Rc@STOW,st); Hw=Hw*(1-st)+SG*st
    put('weapon',Rw,Hw)
    if abs(q['yaw'][0])>1e-6:
        T=Rz(q['yaw'][0]); Rr={n:T@r for n,r in Rr.items()}; H={n:T@h for n,h in H.items()}
    return Rr,H
def spline(keys,F,loop):
    ts=[t for t,_ in keys]; out=[]
    allk={k for _,p in keys for k in p}; full=[{**{k:D[k] for k in allk},**p} for _,p in keys]
    fs={k:(CubicSpline if loop else PchipInterpolator)(ts,np.array([f[k] for f in full],float),axis=0,**({'bc_type':'periodic'} if loop else {})) for k in allk}
    return [{k:f(t) for k,f in fs.items()} for t in range(F+1)]
# ------------------------------------------------------------------ clips
ST=dict(hp=(0,.02,-.045),hr=(3,0,-34),sp=(1,0,8),ch=(2,0,12),hd=(-4,0,16),fL=(.13,-.24,.10,-6,0),fR=(-.17,.27,.10,-62,0),
        g=(-.10,-.335,1.05),b=(.42,-.66,.55),two=(1,),pR=(-.8,.35,-.6),pL=(.7,.25,-.7),coat=(4,3),tail=(0,0))
up=lambda a,**k:{**a,**k}
def idle():
    b=up(ST,hp=(0,.02,-.060),sp=(2.5,0,8),ch=(3.5,0,12),hd=(-6,0,16),g=(-.10,-.333,1.022),b=(.40,-.68,.50),coat=(6,5),tail=(4,2))
    return spline([(0,ST),(32,b),(64,ST)],64,True)
def footpath(run):
    """ankle path for one leg over a cycle, p=0 at ground contact. In stance the foot is planted: it rolls
    over the heel, then the ball, and travels back at exactly ground speed, so nothing slides."""
    st,y0,y1=(.36,-.30,.44) if run else (.62,-.30,.33) if K.MOM else (.62,-.385,.435)
    pk=([0,.15,.5,.75,1],[-6,0,2,20,48]) if run else ([0,.13,.58,.8,1],[-20,0,0,15,42]); pit=PchipInterpolator(*pk)
    P=[];X=[]
    for k in np.linspace(0,1,9):
        y=y0+(y1-y0)*k; a=float(pit(k)); r=radians(a)
        if a>=0: v=(y-.129+.129*cos(r)-.07*sin(r),.03+.129*sin(r)+.07*cos(r))
        else: v=(y+.058-.058*cos(r)-.10*sin(r),-.058*sin(r)+.10*cos(r))
        P.append(k*st);X.append((*v,a))
    P+=[.46,.58,.70,.82,.92] if run else [.70,.80,.90,.96]
    X+=[(.50,.36,72),(.36,.48,72),(.03,.43,42),(-.29,.32,6),(-.385,.19,-10)] if run else ([(.21,.225,48),(.0,.185,20),(-.235,.150,-10),(-.325,.130,-20)] if K.MOM else [(.31,.245,50),(.03,.195,22),(-.30,.155,-10),(-.415,.130,-20)])
    X.append(X[0]);P.append(1); return CubicSpline(P,np.array(X),axis=0,bc_type='periodic')
def gait(F,A,lift,run,free=False):
    fp=footpath(run); o=[]; tau=2*pi
    for i in range(F+1):
        p=i/F; q={}
        for n,ph,s in(('L',0,1),('R',.5,-1)):
            y,z,a=fp((p+ph)%1); q['f'+n]=(s*(.062 if run else .078),y+(.03 if run else .01),z,s*(3 if run else 6),a)
        c=cos(tau*(p-(.93 if run else .97))); sw=sin(tau*(p-.05))     # c: +1 left leg reaching; sw: +1 weight over the left foot
        if run: q['hp']=(.012*sin(tau*(p-.0)),-.015,-.062-.030*cos(2*tau*(p-.15))); q['hr']=(6,2.2*sin(tau*(p+.02)),-7*c); q['sp']=(2.5,-1,6*c); q['ch']=(2.5+1.2*cos(2*tau*(p-.2)),-1.5*sin(tau*p),10*c); q['hd']=(-8,0,-9*c)
        else: q['hp']=(.020*sin(tau*(p-.06)),0,-(.030 if K.MOM else .046)+(.013 if K.MOM else .020)*cos(2*tau*(p-.32))); q['hr']=(2,-2.6*sin(tau*(p-.04)),-8*c); q['sp']=(0,1.5*sin(tau*(p-.04)),5*c); q['ch']=(1,1*sin(tau*(p-.04)),8*c); q['hd']=(-1.5+.6*cos(2*tau*p),0,-4*c)
        def arm(s,g):      # g: +1 hand fully forward
            f=(g+1)/2
            if run: return (s*(.315-.105*f),.20-.51*f,1.030+.170*f*f-.030*sin(pi*f)-K.LIFT)
            return (s*(.350-.065*f),.125-.345*f,.935+.075*f*f+.018*(1-f)-K.LIFT)
        q['l']=arm(1,-cos(tau*(p-(.95 if run else 1.0)))); q['lb']=(-.22,-.62,.72) if run else (-.28,-1,.10); q['pL']=(.34,1,-.45) if run else (.35,1,-.2); q['op']=(16 if run else 34,)
        if free: q['r']=arm(-1,cos(tau*(p-(.95 if run else 1.0)))); q['rb']=(.22,-.62,.72) if run else (.28,-1,.10); q['pR']=(-.34,1,-.45) if run else (-.35,1,-.2); q['opR']=q['op']; q['hold']=(0,); q['st']=(1,)
        else:              # sword carried low, trailing behind him; that arm swings less because of the weight
            g=cos(tau*(p-(1.0 if run else 1.05))); b=cos(2*tau*(p-(.22 if run else .12)))
            q['g']=(-.372,.045-(.075 if run else .055)*g,(1.045 if run else .985)+.010*b-K.LIFT); q['b']=(-.30,.86,-.30-.05*b) if run else (-.20+.02*g,.80,-.50-.02*b); q['pR']=(-.55,.9,-.1)
        q['coat']=(13+4*cos(2*tau*(p-.3)),12+7*cos(2*tau*(p-.4))) if run else (3+1.5*cos(2*tau*(p-.2)),3+3*cos(2*tau*(p-.3)))
        q['tail']=(20+9*cos(2*tau*(p-.30)),7*sin(tau*(p-.1))) if run else (5+3*cos(2*tau*(p-.2)),4*sin(tau*(p-.1)))
        o.append(q)
    return o
def slash():
    wind=up(ST,hp=(-.03,.09,-.10),hr=(0,0,-52),sp=(-4,0,-10),ch=(-8,4,-14),hd=(-2,0,62),g=(-.30,.02,1.52),b=(-.30,.72,.62),pR=(-1,.2,-.2),pL=(.5,-.5,-.7),coat=(2,0),tail=(-6,8))
    top=up(wind,hp=(0,-.02,-.10),hr=(8,0,-30),sp=(4,0,0),ch=(6,0,0),hd=(-10,0,28),g=(-.10,-.32,1.62),b=(-.15,-.10,1),fL=(.13,-.38,.14,-4,-14),coat=(12,4),tail=(8,0),pL=(.8,0,-.7))
    hit=up(ST,hp=(.03,-.18,-.17),hr=(17,0,4),sp=(8,0,10),ch=(10,0,12),hd=(-24,0,-16),g=(.08,-.70,1.11),b=(.18,-.95,-.10),fL=(.13,-.46,.10,-2,0),fR=(-.17,.28,.13,-40,24),coat=(26,12),tail=(24,-6))
    thr=up(hit,hp=(.04,-.20,-.20),hr=(20,0,16),sp=(10,0,14),ch=(10,0,16),hd=(-24,0,-32),g=(.34,-.56,.86),b=(.72,-.25,-.36),coat=(10,22),tail=(6,-16),pR=(-.4,-.2,-1),pL=(.9,.6,-.3))
    hold=up(thr,hp=(.04,-.19,-.205),coat=(6,3),tail=(0,-4),g=(.35,-.55,.855))
    mid=up(ST,hp=(.01,-.06,-.10),hr=(9,0,-16),g=(.06,-.42,1.02),b=(.62,-.62,.20),fL=(.13,-.33,.12,-4,-4),fR=(-.17,.27,.11,-52,8))
    return spline([(0,ST),(11,wind),(15,up(wind,hp=(-.035,.10,-.11),g=(-.31,.03,1.525))),(18,top),(20,hit),(23,thr),(32,hold),(42,mid),(52,ST)],52,False)
# relaxed stand with the sword on his back, weight on his right leg
SI=dict(hp=(-.022,.0,-.014),hr=(0,-2.5,-10),sp=(-1,2,2),ch=(0,1,3),hd=(-1,0,8),fL=(.135,-.07,.10,12,0),fR=(-.10,.04,.10,-20,0),l=(.302,-.045,.885),lb=(-.12,-1,.10),pL=(.6,1,-.3),
        r=(-.310,-.035,.880),rb=(.12,-1,.12),pR=(-.6,1,-.3),g=(-.335,-.035,.880),b=(.12,-1,.12),two=(0,),op=(36,),opR=(36,),hold=(0,),st=(1,),gs=(0,),coat=(2,1),tail=(0,0))
def low(o,d=.27,lean=22):
    """the same steps, but crouched: hips down and back, chest over the knees, chin up, hands out in front"""
    for q in o:
        g=lambda k:np.array(q.get(k,(0,0,0)),float)
        q['hp']=g('hp')+V(0,.05,-d); q['hr']=g('hr')+V(lean,0,0); q['sp']=g('sp')+V(5,0,0); q['ch']=g('ch')+V(5,0,0); q['hd']=g('hd')-V(lean+4,0,0)
        for k,s in(('l',1),('r',-1)): q[k]=g(k)*np.array((1,.55,1))+V(-.02*s,-.25,-d+.09)
        q['lb']=V(.35,.35,.55); q['rb']=V(-.35,.35,.55)
    return o
def crouch(S,d=.31,lean=24,**k):
    a=up(S,hr=(2,0,-12),hd=(0,0,14),fL=(.15,-.17,.10,8,0),fR=(-.13,.19,.13,-22,34),**k); b=up(a,hp=np.array(a.get('hp',(0,0,0)),float)+V(.006,0,-.018),hd=(1,0,-10)); return low(spline([(0,a),(30,b),(60,up(b,hd=(2,0,16))),(92,a)],92,True),d,lean)
def idleSheathed():
    b=up(SI,hp=(-.024,0,-.020),sp=(0,2,2),ch=(1.8,1,3),hd=(-3,0,7),l=(.306,-.050,.879),r=(-.314,-.040,.874),tail=(4,1),coat=(3,2))
    c=up(SI,hp=(-.018,0,-.015),hd=(-1,1,-6),hr=(0,-2,-9)); d=up(b,hp=(-.018,0,-.020),hd=(-3,1,-4))
    return spline([(0,SI),(28,b),(58,c),(86,d),(116,SI)],116,True)
BEHIND=dict(two=(0,),pR=(-.75,-.35,.55))         # right arm folded up over the shoulder
def swordSheathe():
    side_=up(ST,hp=(0,.01,-.05),hr=(2,0,-26),hd=(-3,0,18),two=(0,),l=(.30,-.24,1.06),lb=(-.4,-.9,.1),op=(15,),g=(-.34,-.34,1.12),b=(-.55,-.44,.71),pR=(-.44,-.29,-.5),fL=(.13,-.18,.10,0,0),fR=(-.15,.18,.10,-48,0),coat=(5,4))
    high=up(side_,hp=(0,0,-.03),hr=(0,0,-20),ch=(-3,-3,2),hd=(2,3,22),g=(-.32,-.15,1.66),b=(-.36,.45,.82),pR=(-1.0,-1.2,.55),l=(.36,-.16,.98),fL=(.13,-.12,.10,6,0),fR=(-.12,.10,.10,-32,0))
    over=up(high,**BEHIND,ch=(-4,-4,-2),g=(-.30,.05,1.80),b=(-.02,.97,.12),hd=(4,4,26))
    down=up(over,g=(-.25,.10,1.80),b=(.40,.50,-.77),hd=(5,4,28),ch=(-3,-4,-4))
    seat=up(down,gs=(1,),hp=(-.01,0,-.028),hd=(6,3,26),coat=(3,3)); click=up(seat,hp=(-.01,0,-.040),ch=(1,-3,-3),st=(1,),tail=(5,0))
    let=up(click,hp=(-.015,0,-.02),hold=(0,),r=(-.42,-.10,1.52),rb=(.62,-.55,-.45),opR=(35,),pR=(-1,.1,-.1),hd=(0,1,16),fL=(.133,-.09,.10,10,0),fR=(-.11,.06,.10,-24,0),l=(.33,-.08,.90),op=(30,))
    swordSheathe.keys=[(0,ST),(9,side_),(17,high),(23,over),(28,down),(33,seat),(35,seat),(39,click),(43,up(click,hp=(-.01,0,-.028))),(51,let),(66,SI)]
    return spline(swordSheathe.keys,66,False)
REACH=dict(r=(-.42,-.10,1.52),rb=(.62,-.55,-.45),opR=(35,),pR=(-1,.1,-.1),gs=(1,))
def swordUnsheathe():
    reach=up(SI,**REACH,g=(-.284,.149,1.631),b=(.60,.08,-.79),hp=(-.02,0,-.022),hr=(0,-2,-14),ch=(-2,-2,-4),hd=(2,2,18))
    grab=up(reach,**BEHIND,hold=(1,),opR=(0,),hp=(-.015,0,-.045),hr=(2,0,-20),ch=(1,-3,-6),hd=(3,3,24),l=(.35,-.12,.96),op=(25,),fL=(.133,-.12,.10,6,0),fR=(-.12,.09,.10,-30,0),coat=(4,3))
    pull=up(grab,st=(0,)); out=up(pull,gs=(0,),hp=(0,0,-.025),ch=(-4,-4,-2),g=(-.26,.10,1.80),b=(.40,.50,-.77),l=(.38,-.20,1.04),tail=(4,0))
    over=up(out,g=(-.30,.05,1.80),b=(-.02,.97,.12),ch=(-5,-4,0)); high=up(over,g=(-.32,-.12,1.70),b=(-.25,.35,.90),pR=(-1,-.1,-.1),ch=(-3,-2,4),fL=(.13,-.18,.12,2,-6),fR=(-.15,.17,.10,-46,0))
    cut=up(ST,two=(0,),l=(.26,-.27,1.06),lb=(.1,-.8,.4),op=(20,),hp=(0,0,-.095),hr=(7,0,-22),hd=(-8,0,12),g=(-.13,-.56,1.16),b=(.16,-.93,.16),pR=(-.8,.3,-.6),coat=(12,8),tail=(10,-4),st=(0,),hold=(1,))
    swordUnsheathe.keys=[(0,SI),(9,reach),(14,grab),(17,grab),(21,pull),(25,out),(30,over),(35,high),(41,cut),(46,up(cut,hp=(0,.0,-.085))),(60,ST)]
    return spline(swordUnsheathe.keys,60,False)
def draw(F,A,lift,run,cyc):
    """draw the sword without breaking stride: legs keep the loop's rhythm, the right arm acts on top"""
    a,b=gait(F,A,lift,run,True),gait(F,A,lift,run); N=F*cyc
    c=dict(cf=(1,),two=(0,)); reach=dict(c,**REACH,hold=(0,),st=(1,),g=(-.28,.14,1.63),b=(.60,.08,-.79)); grab=dict(reach,**{**BEHIND,'hold':(1,),'opR':(0,)}); pull=dict(grab,st=(0,))
    out=dict(pull,gs=(0,),g=(-.27,.10,1.80),b=(.40,.50,-.77)); over=dict(out,g=(-.31,.04,1.80),b=(-.02,.97,.12)); high=dict(over,g=(-.34,-.14,1.68),b=(-.22,.25,.94),pR=(-1,-.1,-.1)); front=dict(high,g=(-.28,-.36,1.36),b=(-.12,-.38,.92),pR=(-.9,.2,-.7))
    t=lambda x:x*N; mid=spline([(0,reach),(t(.16),reach),(t(.27),grab),(t(.32),grab),(t(.40),pull),(t(.47),out),(t(.56),over),(t(.65),high),(t(.74),front),(t(.81),dict(front,g=(-.40,-.30,1.08),b=(-.42,-.90,-.10))),(t(.87),dict(front,g=(-.40,-.05,.96),b=(-.62,-.15,-.62),pR=(-.55,.9,-.1))),(N,dict(front,g=(-.345,.03,.93),b=(-.28,.80,-.42),pR=(-.55,.9,-.1)))],N,False)
    ease=lambda x:(lambda k:k*k*(3-2*k))(min(max(x,0),1)); o=[]
    for i in range(N+1):
        x=i/N; A_,B_=a[i%F],b[i%F]; k0=ease(x/.16); k1=ease((x-.86)/.14); kl=ease((x-.3)/.5); v=lambda d,k:np.array(d.get(k,D[k]),float)
        q={k:v(A_,k)*(1-kl)+v(B_,k)*kl for k in D}
        for k in mid[i]: q[k]=(v(A_,k)*(1-k0)+mid[i][k]*k0)*(1-k1)+v(B_,k)*k1
        e=k0*(1-k1); q['hd']=q['hd']+e*V(2,2,8); q['ch']=q['ch']+e*V(-3,-3,-4); o.append(q)
    return o
def victory():
    """lifts the sword straight up to the sky and holds it there, puts it away over the shoulder, then fists on hips. Every arm pose has been checked with armcheck.py: nothing a real arm cannot do"""
    dip=up(ST,two=(0,),hp=(0,.02,-.09),hr=(6,0,-30),ch=(5,0,8),hd=(4,0,14),op=(15,),g=(-.33,-.36,1.12),b=(-.40,-.40,.82),pR=(-.44,-.29,-.5),l=(.30,-.26,1.06),lb=(-.3,-.9,.1),coat=(6,6))
    out=up(dip,hp=(0,-.02,-.03),hr=(2,0,-22),ch=(1,0,6),hd=(-3,0,14),g=(-.36,-.56,1.36),b=(-.16,.24,.96),pR=(-.7,.1,-.8),l=(.30,-.10,1.00),lb=(-.1,-.95,.1),coat=(5,4)); T_=26
    sky=up(dip,hp=(0,-.01,-.012),hr=(-2,0,-20),sp=(-3,0,2),ch=(-6,-2,0),hd=(-14,0,14),g=(-.34,-.26,1.72),b=(-.06,.13,.99),pR=(-.43,.35,-.83),l=(.36,-.10,1.00),lb=(-.1,-.95,.1),fL=(.14,-.14,.10,4,0),fR=(-.15,.13,.10,-36,0),coat=(4,3))
    high=up(sky,hp=(0,0,-.03),ch=(-3,-3,2),hd=(0,2,20),g=(-.32,-.15,1.68),b=(-.36,.45,.82),pR=(-1.0,-.9,.6),l=(.36,-.16,.98))
    over=up(high,**BEHIND,ch=(-4,-4,-2),g=(-.30,.05,1.80),b=(-.02,.97,.12),hd=(4,4,26)); down=up(over,g=(-.25,.10,1.80),b=(.40,.50,-.77),hd=(5,4,28),ch=(-3,-4,-4))
    seat=up(down,gs=(1,),pR=(.60,-1.60,.60),hp=(-.01,0,-.028),hd=(6,3,26),coat=(3,3)); click=up(seat,hp=(-.01,0,-.045),ch=(1,-3,-3),st=(1,),tail=(5,0))
    let=up(click,hold=(0,),hp=(-.005,0,-.022),r=(-.42,-.10,1.52),rb=(.62,-.55,-.45),opR=(30,),pR=(-1,.1,-.1),hd=(0,1,14),l=(.34,-.12,.96),op=(20,))
    HX=float(os.environ.get('HX','.034')); HH=dict(l=(.204-HX,-.030,1.085),lb=(-.20,-.88,.10),r=(-.208+HX,-.022,1.100),rb=(.20,-.88,.10),pL=(1,.42,.05),pR=(-1,.42,.05),op=(0,),opR=(0,))
    hero=up(let,**HH,hp=(0,.0,-.016),hr=(-1,0,-12),sp=(-3,0,2),ch=(-6,0,4),hd=(-6,0,4),fL=(.175,-.03,.10,16,0),fR=(-.175,.03,.10,-22,0),coat=(3,2),tail=(-3,0))
    rise=up(hero,l=(.36,-.16,1.02),r=(-.37,-.14,1.10),hp=(0,-.01,-.040),hr=(2,0,-20),sp=(0,0,1),ch=(-1,0,1),hd=(2,0,14),fL=(.165,-.09,.125,10,-4),fR=(-.165,.08,.115,-30,8),coat=(7,6),tail=(6,0))
    puff=up(hero,hp=(0,0,-.012),sp=(-4,0,2),ch=(-8.5,0,4),hd=(-9,0,3),coat=(5,4),tail=(3,1))
    # raised in front of him, two quick turns, caught upright, then up to the sky
    w=lambda p,t,o=0:up(p,wr=(t,),wo=(o,)); K_=[(0,ST),(7,dip),(13,out),(15,w(out,25,16)),(18,w(out,130,30)),(22,w(up(out,g=(-.36,-.57,1.38)),310,30)),(26,w(out,500,30)),(30,w(up(out,g=(-.36,-.57,1.37)),660,24)),(33,w(out,716,8)),(35,w(out,720,0))]
    return spline(K_+[(t,w(p,720)) for t,p in [(13+T_,up(dip,g=(-.38,-.42,1.47),b=(-.17,-.17,.97),pR=(-.28,.44,-.85),hp=(0,0,-.05),ch=(0,0,4),hd=(-6,0,14))),(20+T_,sky),(26+T_,up(sky,hp=(0,-.01,-.02),g=(-.34,-.26,1.70))),(38+T_,up(sky,hp=(0,-.01,-.010))),(44+T_,up(high,g=(-.31,-.18,1.70),b=(-.31,.30,.89),pR=(-.78,-1.73,.54))),(48+T_,up(high,g=(-.34,-.10,1.72),b=(-.32,.62,.69),pR=(-.88,-1.83,.69))),(53+T_,over),(59+T_,down),(65+T_,seat),(67+T_,seat),(71+T_,click),(76+T_,up(click,hp=(-.01,0,-.030))),(84+T_,let),(94+T_,rise),(104+T_,hero),(116+T_,puff),(134+T_,hero),(152+T_,puff),(170+T_,hero)]],170+T_,False)
def guard():
    g=up(ST,hp=(0,.06,-.13),hr=(5,0,-40),sp=(4,0,8),ch=(5,0,10),hd=(-7,0,20),fL=(.15,-.25,.10,-4,0),fR=(-.18,.30,.10,-62,0),g=(-.17,-.36,1.13),b=(.80,-.10,.46),coat=(5,4))
    return spline([(0,g),(20,up(g,hp=(0,.06,-.142),g=(-.17,-.355,1.115))),(40,g)],40,True)
def hurt():
    """the bite lands: chest is driven back and the head whips after it, he stumbles a long step, drops low clutching his ribs, then pushes back up on guard"""
    jolt=up(ST,hp=(-.01,.07,-.055),hr=(-5,2,-40),sp=(-6,2,2),ch=(-10,5,2),hd=(12,4,12),two=(0,),l=(.30,-.42,1.24),lb=(-.2,-.5,.8),g=(-.24,-.30,1.08),b=(-.30,-.70,.62),pR=(-.9,.2,-.5),fL=(.13,-.24,.115,-6,-8),op=(20,),fo=(.3,),coat=(-8,-6),tail=(-14,6))
    whip=up(jolt,hp=(-.02,.19,-.030),hr=(-11,4,-48),sp=(-10,4,0),ch=(-17,8,-6),hd=(-26,12,4),l=(.50,-.34,1.40),lb=(-.1,-.4,.9),g=(-.50,-.10,1.24),b=(-.78,-.10,.60),fL=(.13,-.19,.155,-4,-24),fR=(-.18,.33,.17,-60,20),op=(12,),fo=(.8,),coat=(-14,-10),tail=(-24,14))
    reel=up(whip,hp=(-.03,.34,-.080),hr=(-7,-3,-52),sp=(-6,-3,0),ch=(-10,-6,-8),hd=(-16,-8,16),l=(.52,.02,1.30),g=(-.52,.08,1.06),b=(-.84,-.05,.30),fL=(.14,-.06,.17,-2,-20),fR=(-.20,.66,.15,-64,18),coat=(4,-12),tail=(4,-10))
    drop=up(reel,hp=(-.02,.42,-.235),hr=(14,-3,-46),sp=(12,-2,4),ch=(14,-3,8),hd=(12,-6,18),l=(.26,.05,1.00),lb=(-.1,-.3,1),pL=(.9,.5,-.7),g=(-.50,.10,.88),b=(-.62,-.62,-.34),pR=(-.9,.4,-.2),fL=(.14,.04,.10,-4,0),fR=(-.20,.70,.10,-66,0),op=(5,),fo=(.5,),coat=(22,10),tail=(24,-6))
    clutch=up(drop,hp=(-.02,.41,-.255),hr=(16,-2,-44),sp=(12,0,6),ch=(12,0,10),hd=(4,0,18),l=(.04,.115,.955),lb=(0,.1,1),pL=(.9,.6,-.8),g=(-.50,.08,.87),fo=(.45,),hw=(.5,),hL=(-1,.15,0),coat=(8,6),tail=(4,0))
    breath=up(clutch,hp=(-.02,.405,-.225),sp=(10,0,6),ch=(9,0,10),hd=(-14,0,20),l=(.04,.120,.975),g=(-.49,.06,.90),coat=(3,3))
    step=up(ST,hp=(0,.20,-.115),hr=(8,0,-38),sp=(5,0,8),ch=(5,0,10),hd=(-10,0,18),two=(0,),l=(.22,-.20,1.05),lb=(-.5,-.6,.5),pL=(.8,.1,-.6),g=(-.30,-.22,1.00),b=(-.20,-.78,.42),fL=(.13,-.14,.17,-4,-10),fR=(-.18,.62,.13,-62,22),coat=(12,6),tail=(8,-2))
    plant=up(ST,hp=(0,.04,-.095),hr=(6,0,-34),g=(-.13,-.35,1.03),b=(.30,-.70,.52),fL=(.13,-.24,.10,-6,0),fR=(-.175,.42,.17,-60,22),two=(.85,),l=(-.02,-.30,1.0),coat=(8,8),tail=(4,2))
    return spline([(0,ST),(2,jolt),(6,whip),(11,reel),(16,drop),(20,clutch),(27,breath),(34,step),(40,plant),(48,ST)],48,False)
def cast():
    r=dict(two=(0,),pR=(-.8,.2,-.7)); a=up(ST,**r,hp=(0,.03,-.05),hr=(1,0,-24),sp=(-1,0,4),ch=(-2,0,6),hd=(4,0,14),g=(-.13,-.33,1.20),b=(.02,-.04,1),l=(.03,-.30,1.36),lb=(-.5,-.3,.8),op=(45,),pL=(.9,.3,-.4),fL=(.13,-.18,.10,0,0),fR=(-.16,.20,.10,-48,0),coat=(6,6))
    b=up(a,hp=(0,.03,-.030),g=(-.13,-.31,1.27),l=(.02,-.29,1.46),hd=(8,0,12),coat=(14,14),tail=(16,4)); c=up(a,hp=(.02,-.08,-.10),hr=(7,0,-6),sp=(3,0,-8),ch=(3,0,-16),hd=(-8,0,20),g=(-.36,-.06,1.05),b=(-.55,.45,.55),l=(.13,-.60,1.34),lb=(-.2,-.1,1),op=(60,),coat=(16,18),tail=(18,-6),fL=(.13,-.32,.10,-2,0))
    return spline([(0,ST),(9,a),(20,b),(26,up(b,g=(-.13,-.32,1.25))),(31,c),(40,up(c,hp=(.02,-.075,-.105),coat=(8,8))),(52,ST)],52,False)
def kneel():   # leaning on the planted sword
    return up(ST,hp=(0,.02,-.47),hr=(12,0,-16),sp=(5,0,4),ch=(6,0,6),hd=(10,0,8),fL=(.15,-.25,.10,4,0),fR=(-.13,.40,.20,-10,62),g=(-.05,-.70,.84),b=(.05,-.60,-.80),two=(1,),pR=(-.9,.3,-.7),pL=(.9,.3,-.7),coat=(6,8),tail=(-6,0))
def weak():
    k=kneel(); return spline([(0,k),(22,up(k,hp=(0,.02,-.485),ch=(8,0,6),hd=(13,0,8))),(44,k)],44,True)
def ko():
    k=kneel(); d=up(k,hp=(0,.02,-.48),sp=(8,0,2),ch=(8,2,4),hd=(30,4,2),coat=(3,4),tail=(-20,4)); h=up(ST,hp=(-.01,.09,-.18),hr=(-3,2,-36),ch=(-6,3,6),hd=(16,4,6),g=(-.12,-.38,1.16),b=(.05,-.60,-.80))
    return spline([(0,ST),(6,h),(17,k),(26,up(k,hp=(0,.02,-.46))),(40,d),(60,d)],60,False)
def castLightning():
    """steps back and draws the sword arm back, takes the grip in both hands, coils, then stamps forward and cuts up at the sky"""
    lift=up(ST,two=(0,),hp=(-.01,.07,-.06),hr=(0,0,-44),ch=(0,0,8),hd=(-3,0,26),fR=(-.18,.38,.19,-64,14),g=(-.26,-.26,1.08),b=(-.30,-.50,.70),pR=(-.9,.3,-.4),l=(.26,-.34,1.16),lb=(-.4,-.6,.5),op=(20,),coat=(3,2))
    back=up(lift,hp=(-.03,.17,-.115),hr=(-3,0,-58),sp=(-2,0,-8),ch=(-3,3,-8),hd=(-2,0,62),fL=(.13,-.24,.11,-4,-4),fR=(-.19,.47,.10,-72,0),g=(-.46,.20,1.10),b=(-.50,.74,.30),pR=(-.7,.5,-.5),l=(.20,-.46,1.26),lb=(-.5,-.2,.8),op=(10,),fo=(.7,),coat=(12,8),tail=(8,6))
    sett=up(back,hp=(-.03,.185,-.140),g=(-.46,.22,1.08),coat=(4,3),tail=(-3,0))
    grab=up(sett,two=(1,),hp=(-.03,.18,-.135),sp=(-1,0,-14),ch=(0,2,-18),hd=(-3,0,76),g=(-.33,-.02,1.03),b=(-.62,.72,.10),pR=(-.9,.4,-.3),pL=(.5,-.5,-.8),op=(0,),l=(.02,-.20,1.05))
    coil=up(grab,hp=(-.035,.205,-.185),hr=(3,0,-64),g=(-.34,.03,.98),b=(-.60,.78,-.10),coat=(3,2))
    knee=up(coil,hp=(0,.07,-.075),hr=(0,0,-52),fL=(.13,-.30,.34,-4,-8),fR=(-.19,.46,.13,-62,14),g=(-.34,.02,1.02),b=(-.72,.66,-.12),coat=(8,4),tail=(6,0))
    land=up(ST,hp=(.02,-.15,-.17),hr=(10,0,-22),sp=(4,0,-6),ch=(5,0,-6),hd=(-14,0,20),fL=(.13,-.52,.10,-4,0),fR=(-.18,.33,.162,-46,32),g=(-.30,-.38,.98),b=(-.86,-.42,-.20),pR=(-.9,.2,-.5),pL=(.6,.1,-.8),coat=(24,10),tail=(20,-4))
    rise=up(land,hp=(.02,-.15,-.12),hr=(3,0,-12),sp=(0,0,2),ch=(-1,0,4),hd=(-18,0,6),g=(-.10,-.52,1.30),b=(-.20,-.92,.40),coat=(22,16))
    sky=up(land,hp=(.02,-.13,-.035),hr=(-3,0,-8),sp=(-5,0,2),ch=(-9,0,4),hd=(-20,0,4),fL=(.13,-.46,.10,-4,0),fR=(-.17,.28,.16,-42,36),g=(-.035,-.20,1.83),b=(.03,.06,1),pR=(-.95,-.25,.1),pL=(.95,-.25,.1),coat=(14,20),tail=(-10,4))
    over=up(sky,hp=(.02,-.13,-.020),ch=(-11,0,4),g=(-.030,-.155,1.86),b=(.04,.20,.98),tail=(4,0)); hold=up(sky,hp=(.02,-.13,-.045),coat=(6,7),tail=(0,2))
    low=up(ST,hp=(.01,-.06,-.09),hr=(4,0,-22),fL=(.13,-.34,.12,-5,-4),fR=(-.17,.28,.12,-54,12),g=(-.08,-.40,1.28),b=(.22,-.50,.84),coat=(8,6))
    return spline([(0,ST),(5,lift),(11,back),(16,sett),(22,grab),(28,coil),(32,knee),(36,land),(38,rise),(41,sky),(44,over),(50,hold),(60,up(hold,g=(-.034,-.19,1.835),b=(.03,.08,1))),(70,low),(80,ST)],80,False)
def castFireball():
    """winds up, leaps into a full turn with the blade held wide, lands on the front foot and throws the cut forward"""
    wind=up(ST,two=(0,),hp=(-.02,.08,-.17),hr=(8,0,-60),sp=(2,0,-10),ch=(3,0,-14),hd=(-6,0,72),fL=(.13,-.22,.10,-8,0),fR=(-.17,.25,.10,-60,0),g=(-.45,.16,1.02),b=(-.55,.80,.05),pR=(-.7,.5,-.6),l=(.10,-.42,1.18),lb=(-.6,-.2,.7),op=(12,),coat=(4,3),tail=(-4,0))
    push=up(wind,hp=(0,.01,-.03),hr=(2,0,-40),ch=(0,0,-6),hd=(-4,0,44),fL=(.10,-.14,.165,-4,30),fR=(-.13,.18,.185,-40,38),g=(-.50,-.02,1.16),b=(-.86,.46,.10),l=(.34,-.32,1.20))
    air=up(push,hp=(0,0,.115),hr=(0,0,-14),sp=(0,0,0),ch=(0,-4,2),hd=(-2,0,16),fL=(.09,-.10,.36,0,34),fR=(-.10,.14,.30,-16,52),g=(-.54,-.16,1.24),b=(-.95,.22,.08),pR=(-.5,.6,-.6),l=(.42,-.14,1.24),lb=(-.2,-.7,.7),fo=(.7,),coat=(22,18),tail=(22,12))
    fall=up(air,hp=(0,-.04,.02),hr=(4,0,-24),ch=(2,0,-10),hd=(-6,0,26),fL=(.12,-.36,.24,-4,-6),fR=(-.15,.22,.18,-34,30),g=(-.48,-.10,1.40),b=(-.72,.52,.46),coat=(20,14),tail=(14,-6))
    hit=up(ST,hp=(.03,-.18,-.17),hr=(17,0,4),sp=(8,0,8),ch=(10,0,10),hd=(-24,0,-14),two=(0,),fL=(.13,-.48,.10,-2,0),fR=(-.17,.28,.158,-40,30),g=(-.02,-.72,1.18),b=(-.02,-.98,.06),pR=(-.8,.2,-.6),l=(.40,.02,1.10),lb=(.2,-.6,.8),op=(10,),fo=(.7,),pL=(.8,.6,-.2),coat=(26,14),tail=(24,-6))
    thr=up(hit,hp=(.04,-.20,-.195),hr=(20,0,16),ch=(10,0,18),hd=(-24,0,-32),g=(.30,-.60,1.02),b=(.80,-.50,-.12),pR=(-.4,-.2,-1),l=(.44,.14,1.06),coat=(12,22),tail=(6,-16)); hold=up(thr,hp=(.04,-.19,-.20),coat=(6,4),tail=(0,-4))
    mid=up(ST,hp=(.01,-.06,-.10),hr=(9,0,-16),two=(.6,),g=(.06,-.42,1.02),b=(.62,-.62,.20),fL=(.13,-.33,.13,-4,-4),fR=(-.17,.27,.12,-52,10),l=(.24,-.28,1.02))
    q=spline([(0,ST),(9,wind),(13,up(wind,hp=(-.02,.085,-.185))),(16,push),(21,air),(25,fall),(30,hit),(34,thr),(44,hold),(54,mid),(64,ST)],64,False)
    for i,p in enumerate(q): x=min(max((i-14.5)/13.5,0),1); p['yaw']=V(360*(.35*x+.65*x*x*(3-2*x)))*(i<28)
    return q
def castHeal():
    """sword home on his back, a short prayer, then the arms open and he looks up into the light; draws again to finish"""
    swordSheathe(); swordUnsheathe(); sh={k:p for k,p in swordSheathe.keys}; un={k:p for k,p in swordUnsheathe.keys}
    P=dict(rb=(0,1,.30),lb=(0,1,.30),hR=(0,-.30,1),hL=(0,-.30,1),hw=(1,),fo=(1,),op=(0,),opR=(0,))
    pray=up(SI,hp=(0,.01,-.030),hr=(2,0,-4),sp=(4,0,0),ch=(6,0,1),hd=(26,0,2),fL=(.10,-.05,.10,8,0),fR=(-.10,.03,.10,-10,0),r=(.013,-.315,1.275),l=(-.013,-.315,1.275),pR=(-.9,.05,-.75),pL=(.9,.05,-.75),tail=(-10,0),coat=(3,2),**P)
    pre=up(pray,sp=(1,0,0),ch=(1,0,1),hd=(10,0,6),r=(-.15,-.34,1.17),l=(.15,-.34,1.17),fo=(.85,))
    deep=up(pray,hp=(0,.012,-.045),ch=(8,0,1),hd=(30,0,2),r=(.013,-.310,1.258),l=(-.013,-.310,1.258))
    cup=dict(rb=(-.55,.8,.1),lb=(.55,.8,.1),hw=(.75,),fo=(.72,))
    gather=up(pre,hp=(0,.0,-.055),ch=(3,0,1),hd=(12,0,1),r=(-.15,-.37,1.12),l=(.15,-.37,1.12),hR=(.25,-.9,.35),hL=(-.25,-.9,.35),**{**cup,'rb':(-.9,-.2,.1),'lb':(.9,-.2,.1)})
    bloom=up(SI,hp=(0,-.01,.012),hr=(-2,0,-4),sp=(-4,0,0),ch=(-9,0,1),hd=(-20,0,2),fL=(.105,-.05,.125,10,12),fR=(-.105,.03,.125,-12,12),r=(-.530,-.250,1.330),l=(.530,-.250,1.330),hR=(-.72,-.52,.45),hL=(.72,-.52,.45),pR=(-.35,.35,-1),pL=(.35,.35,-1),coat=(14,16),tail=(-14,4),**cup)
    rest=up(bloom,hp=(0,0,-.010),ch=(-8,0,1),fL=(.105,-.05,.10,10,0),fR=(-.105,.03,.10,-12,0),r=(-.530,-.235,1.305),l=(.530,-.235,1.305),coat=(6,6),tail=(2,0))
    k=[(0,ST),(6,sh[9]),(11,sh[17]),(15,sh[23]),(19,sh[28]),(23,sh[33]),(24,sh[35]),(27,sh[39]),(34,sh[51]),(43,pre),(51,pray),(60,deep),(68,pray),(74,gather),(82,bloom),(90,rest),(101,up(rest,r=(-.50,-.24,1.345),l=(.50,-.24,1.345)))]
    return spline(k+[(112,un[9]),(117,un[14]),(120,un[17]),(124,un[21]),(128,un[25]),(133,un[30]),(138,un[35]),(144,un[41]),(149,un[46]),(162,ST)],162,False)
# ---- the special, Twofold Toll: a ready stance, a low sprint, and three cuts that hand over to one another
LOW=dict(two=(0,),g=(-.40,.24,.92),b=(-.42,.86,-.12),pR=(-.7,.6,-.4))
def spReady():
    """drops low, blade trailing behind him, free hand forward: then holds, coiled"""
    r=up(ST,**LOW,hp=(-.01,.10,-.24),hr=(12,0,-48),sp=(6,0,-4),ch=(6,0,-6),hd=(-18,0,54),fL=(.14,-.36,.10,-4,0),fR=(-.18,.40,.14,-66,22),l=(.14,-.52,1.16),lb=(-.5,-.2,.8),fo=(.8,),op=(5,),coat=(10,8),tail=(8,0))
    return spline([(0,ST),(5,up(ST,hp=(0,-.02,-.02),g=(-.20,-.26,1.16),b=(-.05,-.40,.90),two=(.4,),l=(.16,-.36,1.14))),(13,r),(18,up(r,hp=(-.01,.11,-.262))),(26,up(r,hp=(-.01,.115,-.268),coat=(4,3),tail=(0,3)))],26,False)
def spDash():
    """flat-out sprint, chest almost level, sword streaming behind"""
    o=gait(14,.50,.22,True)
    for i,q in enumerate(o):
        c=cos(2*pi*i/14); q.update({k:np.array(v,float) for k,v in dict(two=(0,),g=(-.36,.44+.02*c,1.06),b=(-.30,.93,.12),pR=(-.7,.5,-.3),l=(.33,.32-.03*c,1.10),lb=(.3,-.2,.9),pL=(.7,.5,-.2),fo=(.8,),op=(5,),coat=(34,10),tail=(38,5*c)).items()})
        q['hp']=np.array(q['hp'],float)+V(0,-.05,-.07); q['hr']=np.array((20,0,-5*c)); q['sp']=np.array((9,0,4*c)); q['ch']=np.array((9,0,6*c)); q['hd']=np.array((-34,0,-5*c))
    return o
C1_=dict(hp=(.03,-.16,-.20),hr=(12,0,30),sp=(6,0,12),ch=(6,0,18),hd=(-14,0,-46),fL=(.14,-.44,.10,-4,0),fR=(-.19,.30,.13,-44,24),two=(1,),pL=(.9,.5,-.3),pR=(-.5,-.2,-1))
def spCut1():
    """out of the sprint: rising cut from low on his right to high on his left"""
    a=up(ST,**LOW,hp=(-.01,.02,-.20),hr=(12,0,-46),sp=(5,0,-8),ch=(5,0,-14),hd=(-14,0,56),fL=(.14,-.40,.13,-4,-10),fR=(-.18,.34,.14,-60,30),l=(.24,-.40,1.10),lb=(-.3,-.5,.8),coat=(22,8),tail=(20,0))
    m=up(ST,**{**C1_,'hr':(12,0,2),'ch':(6,0,2),'hd':(-16,0,-6)},g=(-.06,-.66,1.06),b=(-.30,-.95,-.02),coat=(26,14),tail=(20,-8))
    e=up(ST,**C1_,g=(.40,-.50,1.40),b=(.74,-.06,.67),coat=(14,22),tail=(4,-20))
    return spline([(0,a),(3,up(a,hp=(-.01,.0,-.215))),(7,m),(10,e),(15,up(e,g=(.41,-.49,1.41),hp=(.03,-.16,-.21),coat=(6,6),tail=(0,-4)))],15,False)
def spCut2():
    """whips straight back across at chest height, left to right"""
    a=up(ST,**C1_,g=(.41,-.49,1.41),b=(.74,-.06,.67),coat=(6,6)); w=up(ST,**{**C1_,'hp':(.03,-.12,-.15),'hr':(4,0,36),'ch':(0,0,24)},g=(.42,-.36,1.34),b=(.84,.36,.40),coat=(6,-10),tail=(-4,10))
    m=up(ST,hp=(.0,-.20,-.19),hr=(12,0,-8),sp=(6,0,0),ch=(6,0,0),hd=(-16,0,6),fL=(.13,-.46,.10,-3,0),fR=(-.18,.28,.13,-44,26),g=(.02,-.68,1.20),b=(.10,-.99,.02),coat=(24,-12),tail=(22,8))
    e=up(ST,hp=(-.02,-.17,-.20),hr=(10,0,-46),sp=(5,0,-14),ch=(5,0,-20),hd=(-12,0,68),fL=(.14,-.44,.10,-3,0),fR=(-.18,.32,.11,-56,8),g=(-.42,-.34,1.12),b=(-.86,.48,-.06),pL=(.4,-.5,-.9),coat=(12,-22),tail=(4,18))
    return spline([(0,a),(4,w),(8,m),(11,e),(16,up(e,g=(-.43,-.32,1.11),coat=(5,-5),tail=(0,3)))],16,False)
def spCut3():
    """gathers, leaps with the blade overhead and brings it down through everything"""
    a=up(ST,hp=(-.02,-.17,-.20),hr=(10,0,-46),sp=(5,0,-14),ch=(5,0,-20),hd=(-12,0,68),fL=(.14,-.44,.10,-3,0),fR=(-.18,.32,.11,-56,8),g=(-.43,-.32,1.11),b=(-.86,.48,-.06),pL=(.4,-.5,-.9),coat=(5,-5))
    sq=up(a,hp=(0,-.08,-.27),hr=(16,0,-34),ch=(4,0,-6),hd=(-18,0,40),g=(-.34,-.16,1.26),b=(-.52,.66,.54),fL=(.13,-.34,.10,0,0),fR=(-.17,.18,.13,-44,30))
    air=up(ST,hp=(0,-.10,.36),hr=(-8,0,-14),sp=(-8,0,-2),ch=(-12,0,-2),hd=(2,0,16),g=(-.03,.02,1.84+.36),b=(-.06,.92,.38),pR=(-1,-.2,.1),pL=(1,-.2,.1),fL=(.12,-.30,.60,-4,26),fR=(-.13,.34,.56,-14,74),coat=(30,18),tail=(30,0))
    cu=up(ST,hp=(.01,-.22,.04),hr=(20,0,-4),sp=(12,0,2),ch=(14,0,2),hd=(-24,0,2),g=(.0,-.62,1.44),b=(.0,-.72,.69),fL=(.13,-.44,.18,-3,-8),fR=(-.17,.22,.24,-34,40),coat=(-8,-6),tail=(-18,0))
    hit=up(ST,hp=(.02,-.22,-.28),hr=(26,0,2),sp=(12,0,4),ch=(14,0,4),hd=(-34,0,-6),g=(.02,-.72,.80),b=(.02,-.96,-.28),fL=(.14,-.50,.10,-2,0),fR=(-.18,.30,.16,-40,38),coat=(34,16),tail=(34,0))
    hold=up(hit,hp=(.02,-.21,-.30),g=(.02,-.71,.785),coat=(8,5),tail=(2,0)); mid=up(ST,hp=(.01,-.08,-.13),hr=(10,0,-16),g=(-.02,-.44,1.0),b=(.24,-.86,.30),fL=(.13,-.36,.13,-4,-6),fR=(-.17,.28,.12,-54,12),coat=(8,6))
    return spline([(0,a),(6,sq),(14,air),(17,up(air,hp=(0,-.12,.38))),(20,cu),(23,hit),(36,hold),(46,mid),(56,ST)],56,False)
# ---- Spear: the blade level at his hip, a flat-out charge, and one thrust that goes in at the front and out at the back
HIP=dict(two=(1,),g=(-.23,-.02,1.02),b=(.05,-.995,.06),pR=(-.7,.6,-.2),pL=(.9,.3,-.4))
def spearReady():
    """turns his side to it, draws the blade back beside his face, lets the point sink level (14) and coils"""
    f=dict(fL=(.13,-.36,.10,-4,0),fR=(-.19,.38,.12,-62,20)); hi=up(ST,**f,two=(1,),hp=(-.01,.08,-.14),hr=(4,0,-40),sp=(0,0,-8),ch=(-2,0,-14),hd=(-2,0,56),g=(-.24,.06,1.42),b=(.12,-.98,.14),pR=(-1,.3,.0),pL=(.6,-.2,-.8),coat=(6,6))
    lo=up(ST,**{**HIP,'g':(-.25,.08,1.10)},**f,hp=(-.01,.13,-.25),hr=(16,0,-40),sp=(6,0,-6),ch=(6,0,-10),hd=(-22,0,50),coat=(10,8),tail=(8,0))
    return spline([(0,ST),(8,hi),(16,lo),(22,up(lo,hp=(-.01,.15,-.27),g=(-.25,.10,1.09),coat=(5,3)))],22,False)
def spearRun():
    """flat out behind the point"""
    o=gait(14,.50,.22,True)
    for i,q in enumerate(o):
        c=cos(2*pi*i/14); q.update({k:np.array(v,float) for k,v in dict(HIP,g=(-.20,-.06+.015*c,1.03+.012*c),coat=(36,8),tail=(40,5*c)).items()})
        q['hp']=np.array(q['hp'],float)+V(0,-.05,-.08); q['hr']=np.array((22,0,-14-3*c)); q['sp']=np.array((9,0,-4+2*c)); q['ch']=np.array((8,0,-6+3*c)); q['hd']=np.array((-36,0,22-3*c))
    return o
def spearHit(z=0.,tilt=.0):
    """lunges and drives it home up to the guard (5), leans on it (5 to 22), wrenches it out with a step back (30), shakes it off and stands ready again. z, tilt: for something low or tall"""
    a=up(ST,**HIP,hp=(0,.0,-.18),hr=(18,0,-18),sp=(8,0,-6),ch=(8,0,-8),hd=(-30,0,28),fL=(.12,-.40,.16,-8,-10),fR=(-.17,.34,.16,-60,26),coat=(30,8),tail=(30,0))
    B=(.0,-cos(tilt),sin(tilt)); L=dict(two=(1,),fL=(.13,-.56,.10,-2,0),fR=(-.18,.40,.13,-62,14),pR=(-.7,.4,-.7),pL=(.8,.3,-.6))
    e=up(ST,**L,hp=(.01,-.28,-.27+z*.10),hr=(20-z*14,0,6),sp=(8-z*8,0,4),ch=(8-z*10,0,8),hd=(-28+z*8,0,-12),g=(-.02,-.80,1.14+z),b=B,coat=(34,10),tail=(34,0)); pr=up(e,hp=(.01,-.31,-.285+z*.10),g=(-.02,-.83,1.135+z),coat=(8,4),tail=(4,0))
    tw=up(e,hp=(.01,-.24,-.25+z*.10),hr=(16-z*12,0,0),g=(-.05,-.70,1.13+z)); outp=up(ST,two=(1,),hp=(-.01,.10,-.15),hr=(6,0,-34),sp=(2,0,-8),ch=(0,0,-14),hd=(-8,0,48),fL=(.14,-.30,.12,-6,0),fR=(-.18,.36,.10,-58,10),g=(-.26,.02,1.16),b=(.08,-.98,.16),coat=(-8,8),tail=(-10,6))
    fl=up(ST,two=(0,),hp=(-.01,.06,-.12),hr=(5,0,-38),ch=(0,0,-10),hd=(-6,0,48),fL=(.14,-.30,.10,-4,0),fR=(-.19,.34,.10,-60,4),g=(-.46,.04,1.00),b=(-.55,-.50,-.66),pR=(-.7,.5,-.5),l=(.24,-.34,1.10),lb=(-.4,-.5,.7),op=(14,),coat=(6,8))
    return spline([(0,a),(5,e),(9,pr),(21,pr),(24,tw),(30,outp),(38,fl),(44,up(fl,hp=(-.01,.06,-.13),coat=(3,2))),(58,ST)],58,False)
def xslash():
    """two diagonal cuts that cross on the target (frames 12 and 24), then a step back out of the light with the blade held wide (34)"""
    F1=dict(fL=(.14,-.42,.10,-4,0),fR=(-.18,.28,.13,-46,24)); w1=up(ST,hp=(-.02,.03,-.10),hr=(2,0,-46),sp=(-2,0,-10),ch=(-4,3,-14),hd=(-4,0,58),g=(-.32,-.02,1.52),b=(-.42,.62,.66),pR=(-1,.1,-.2),pL=(.4,-.6,-.7),coat=(4,2))
    c1=up(ST,**F1,hp=(.03,-.18,-.17),hr=(16,0,4),sp=(8,0,8),ch=(9,0,10),hd=(-22,0,-12),g=(.06,-.70,1.10),b=(.30,-.93,-.16),coat=(26,12),tail=(22,-6)); e1=up(c1,hr=(16,0,24),ch=(8,0,18),hd=(-18,0,-38),g=(.40,-.50,.86),b=(.84,-.32,-.42),pR=(-.4,-.2,-1),coat=(10,20))
    w2=up(ST,**F1,hp=(.03,-.12,-.09),hr=(2,0,34),sp=(-2,0,10),ch=(-5,-3,20),hd=(-6,0,-54),g=(.32,-.24,1.54),b=(.48,.52,.70),pR=(-.4,-.7,-.6),pL=(1,.1,-.2),coat=(4,-8))
    c2=up(ST,**F1,hp=(-.01,-.20,-.19),hr=(17,0,-10),sp=(8,0,-2),ch=(9,0,-4),hd=(-24,0,14),g=(-.04,-.70,1.10),b=(-.28,-.94,-.18),coat=(28,-12),tail=(24,8)); e2=up(c2,hr=(14,0,-46),sp=(5,0,-14),ch=(6,0,-18),hd=(-16,0,66),g=(-.44,-.32,.84),b=(-.86,.20,-.42),pL=(.4,-.5,-.9),coat=(10,-22),tail=(2,16))
    out=up(ST,two=(0,),hp=(-.02,.04,-.12),hr=(4,0,-52),sp=(0,0,-6),ch=(-2,0,-8),hd=(-6,0,60),fL=(.14,-.30,.10,-4,0),fR=(-.19,.36,.10,-66,0),g=(-.50,.06,1.02),b=(-.74,.62,-.20),pR=(-.7,.5,-.5),l=(.26,-.36,1.10),lb=(-.4,-.5,.7),op=(18,),coat=(6,6)); return spline([(0,ST),(7,w1),(9,up(w1,hp=(-.02,.04,-.115))),(12,c1),(15,e1),(20,w2),(21,w2),(24,c2),(27,e2),(34,out),(48,up(out,hp=(-.02,.04,-.13),coat=(3,2))),(62,ST)],62,False)
def door(b0=None):
    """takes the handle with his right hand, turns it and draws the door"""
    b0=b0 or SI; a=up(b0,r=(-.09,-.47,.965),rb=(.85,-.1,.5),pR=(-.8,.5,-.8),opR=(14,),sp=(4,0,3),ch=(5,0,9),hd=(8,0,-6),hp=(-.01,-.02,-.02)); g=up(a,r=(-.09,-.485,.955),opR=(2,)); t=up(g,r=(-.10,-.48,.94),rb=(.6,-.1,.8)); p=up(b0,r=(-.20,-.27,.96),rb=(.7,-.2,.7),pR=(-.7,1,-.5),opR=(4,),ch=(1,0,-6),sp=(0,0,-2),hd=(3,0,6))
    return spline([(0,b0),(9,a),(12,g),(17,t),(27,p),(33,p),(45,b0)],45,False)
def coatTug():
    """takes both lapels, looks down at himself, gives the coat a tug or two, then looks up again"""
    L=dict(lb=(-.55,-.35,.75),rb=(.55,-.35,.75),pL=(.9,.5,-.55),pR=(-.9,.5,-.55),op=(4,),opR=(4,))
    g=up(SI,l=(.088,-.235,1.245),r=(-.088,-.235,1.245),hd=(20,0,0),ch=(3,0,0),sp=(0,0,0),hr=(0,0,-4),**L); d=up(g,l=(.098,-.262,1.170),r=(-.098,-.262,1.170),hd=(27,0,0),ch=(-1,0,0),coat=(10,3)); u=up(g,l=(.090,-.240,1.235),r=(-.090,-.240,1.235),hd=(24,0,-3),ch=(2,0,0))
    d2=up(d,l=(.100,-.265,1.160),r=(-.100,-.265,1.160),hd=(28,0,3),coat=(12,4)); see=up(SI,hd=(24,0,-9),ch=(4,0,-3),l=(.33,-.12,.92),r=(-.30,-.13,.93),op=(26,),opR=(26,)); see2=up(see,hd=(25,0,10),ch=(4,0,4)); ok=up(SI,hd=(-6,0,4),ch=(-3,0,2),sp=(-2,0,0))
    return spline([(0,SI),(13,g),(17,g),(21,d),(27,u),(31,d2),(41,d2),(55,see),(66,see),(78,see2),(88,see2),(101,ok),(118,SI)],118,False)
def takeIt():
    """somebody hands him something: holds out his right hand (closes on frame 20), brings it to his chest and looks it over with both hands on it (50 to 110), nods"""
    H=dict(pR=(-.8,.45,-.7),hw=(.6,)); a=up(SI,**H,r=(-.09,-.46,1.17),rb=(.9,-.1,.35),hR=(.05,-1,.1),opR=(22,),ch=(4,0,7),sp=(3,0,2),hd=(5,0,-4)); g=up(a,r=(-.09,-.49,1.18),opR=(2,)); b=up(SI,**H,r=(-.10,-.30,1.17),rb=(.9,-.25,.2),hR=(.35,-.9,.2),opR=(2,),l=(.10,-.31,1.18),lb=(-.9,-.25,.2),hL=(-.35,-.9,.2),pL=(.8,.45,-.7),op=(6,),hd=(21,0,0),ch=(4,0,0)); c=up(b,r=(-.11,-.31,1.20),l=(.11,-.31,1.21),hd=(19,0,5)); n=up(b,hd=(2,0,3))
    return spline([(0,SI),(13,a),(19,g),(26,g),(44,b),(62,c),(82,b),(96,n),(110,n),(128,SI)],128,False)
def drink(S,m=0.):
    """a cup in his right hand: holds it up and smells it (18), drinks (40 to 66), lowers it, lets out a breath (84 to 104)"""
    C=dict(rb=(.10,-.10,1),pR=(-.85,.45,-.65),opR=(4,),hR=(.45,-.9,.0),hw=(.7,),fo=(0,),hold=(0,),two=(0,)); a=up(S,**C,r=(-.10,-.31,1.20),hd=(12,0,-3),ch=(2,0,1)); sm=up(a,r=(-.085,-.285,1.36+m),hd=(10,0,-3)); sip=up(a,r=(-.075,-.225,1.455+m),rb=(.10,-.42,.90),hd=(-3,0,-2),ch=(-1,0,0)); tip=up(sip,r=(-.075,-.220,1.480+m),rb=(.10,-.70,.71),hd=(-13,0,-2),ch=(-3,0,0)); ah=up(a,hd=(-5,0,5),ch=(-4,0,1),r=(-.11,-.31,1.18))
    return spline([(0,S),(12,a),(22,sm),(30,sm),(40,sip),(50,tip),(60,tip),(68,sip),(82,ah),(96,ah),(104,a),(118,S)],118,False)
def sip(S,m=0.,**o):
    """in a fight, with the weapon still in his right hand: the left takes something from the belt (8), holds it up (16), tips it back (25 to 40), lowers it with a breath (48)"""
    C=dict(two=(0.,),fo=(0.,),op=(8,),hw=(.6,),**o); bl=up(S,**C,l=(.225,-.06,.93),lb=(-.12,-1,.10),pL=(.7,.9,-.3),hd=(8,0,16)); see=up(S,**C,l=(.13,-.33,1.24+m),lb=(-.9,-.22,.25),pL=(.85,.45,-.65),hL=(-.35,-.9,.05),hd=(9,0,4))
    s1=up(S,**C,l=(.075,-.225,1.455+m),lb=(-.10,-.45,.88),pL=(.85,.45,-.65),hL=(-.45,-.9,.0),hd=(-3,0,2)); s2=up(s1,l=(.075,-.220,1.480+m),lb=(-.10,-.72,.68),hd=(-14,0,2)); ah=up(see,l=(.17,-.30,1.12+m),hd=(-2,0,-4))
    return spline([(0,S),(8,bl),(11,bl),(17,see),(20,see),(25,s1),(30,s2),(38,s2),(42,s1),(49,ah),(53,ah),(64,S)],64,False)
def toss(S,m=0.,**o):
    """takes something from the belt (8) and lobs it underhand to a friend straight ahead: out of the hand on frame 24"""
    C=dict(two=(0.,),fo=(0.,),op=(8,),hw=(.5,),**o); bl=up(S,**C,l=(.225,-.06,.93),lb=(-.12,-1,.10),pL=(.7,.9,-.3),hd=(6,0,10)); lo=up(S,**C,l=(.27,.08,.90),lb=(-.12,-1,.10),pL=(-.2,-1,-.2),hL=(0,-.4,-.9),hd=(-2,0,0))
    out=up(S,**{**C,'op':(34,)},l=(.11,-.72,1.13+m),lb=(-.9,-.1,.35),pL=(-.1,.1,1),hL=(0,-.95,.35),hd=(-5,0,0)); f=up(out,l=(.11,-.70,1.24+m))
    return spline([(0,S),(8,bl),(11,bl),(18,lo),(24,out),(29,f),(35,f),(48,S)],48,False)
def pocket():
    """leans over a table, picks something small off it with the right hand (closed on frame 20), holds it up for a look, drops it in the coat pocket (gone on frame 60) and gives the pocket a pat"""
    R=dict(rb=(.05,-1,-.10),pR=(-.95,.35,-.55),opR=(30,)); pre=up(SI,**R,r=(-.16,-.34,1.06),hr=(4,0,4),ch=(4,0,5),hd=(16,0,-2))
    out=up(pre,r=(-.10,-.64,.965),rb=(.04,-.93,-.36),hr=(15,0,8),sp=(8,0,4),ch=(10,0,8),hd=(12,0,-10),hp=(0,.03,-.02)); grab=up(out,opR=(6,),r=(-.10,-.64,.955)); lift=up(pre,r=(-.13,-.37,1.285),rb=(.25,-.75,.60),pR=(-.85,.3,-.9),opR=(6,),hr=(2,0,2),ch=(2,0,3),hd=(12,0,-5))
    over=up(lift,r=(-.29,-.20,1.10),rb=(.10,-.60,-.75),pR=(-1,.9,-.1),hd=(16,0,-12)); in_=up(over,r=(-.215,-.085,.955),rb=(.10,-.22,-.97),pR=(-1,.9,.1),hd=(20,0,-18),ch=(3,0,-3)); pull=up(in_,r=(-.27,-.12,1.03),opR=(24,)); pat=up(in_,r=(-.225,-.10,.975),opR=(8,),coat=(3,1))
    return spline([(0,SI),(8,pre),(18,out),(21,grab),(33,lift),(44,up(lift,r=(-.13,-.37,1.295),hd=(12,0,-1))),(53,over),(60,in_),(68,pull),(73,pat),(78,pull),(92,SI)],92,False)
def getUp(S0,W={},side=1,L_=None):
    """flat on his back in the sand, comes round, sits up with a hand to his head, looks about, gets a foot under him and stands. Head toward +Y; he ends standing at the origin facing -Y"""
    z=K.BONES['hips'][0][2]; hz=lambda y,h,x=0.:(x,y,h-z); C={**dict(two=(0,),coat=(0,0),tail=(0,0),floor=(1,)),**W}; F_=lambda x,y,h,yaw,p:(x,y,h,yaw,p)
    lie=dict(S0,**C,hp=hz(.50,.135),hr=(-88,0,0),sp=(1,0,0),ch=(2,0,0),hd=(8,0,-26*side),kp=(0,0,3),fL=F_(.16,-.36,.12,24,-66),fR=F_(-.19,-.34,.12,-30,-66),l=(.48,.70,.10),lb=(.3,.4,.6),pL=(.2,.3,1),op=(20,),r=(-.52,.86,.10),rb=(-.3,.4,.6),pR=(-.2,.3,1),opR=(20,))
    if K.MAG: lie.update(fL=F_(.08,-.42,.11,10,-70),fR=F_(-.09,-.40,.11,-12,-70))      # legs straight, or the robe tents over the knees
    br=up(lie,ch=(4,0,0),hd=(9,0,-24*side)); turn_=up(lie,hd=(12,0,18*side),ch=(5,0,0)); hand=up(turn_,hd=(14,0,4*side),cf=(1,),r=(-.070,-.215,1.555),rb=(-.35,1,.1),pR=(-1,.25,-.55),opR=(8,))
    half=dict(S0,**C,hp=hz(.50,.13),hr=(-46,0,0),sp=(14,0,0),ch=(14,0,0),hd=(16,0,6*side),kp=(0,0,3),fL=F_(.15,-.30,.12,16,-58),fR=F_(-.16,-.10,.10,-14,0),l=(.32,.97,.07),lb=(-.2,-1,.2),pL=(.45,1,-.1),op=(26,),r=(-.32,.97,.07),rb=(.2,-1,.2),pR=(-.45,1,-.1),opR=(26,))
    sit=up(half,hr=(-16,0,0),sp=(14,0,0),ch=(14,0,0),hd=(14,0,0),fL=F_(.15,-.18,.10,12,0),fR=F_(-.15,-.06,.10,-12,0),l=(.30,.93,.07),r=(-.30,.93,.07))
    head=up(sit,hd=(20,0,-6),ch=(18,0,-4),cf=(1,),r=(-.070,-.225,1.555),rb=(-.35,-.1,1),pR=(-1,.25,-.55),opR=(8,)); shake=up(head,hd=(20,0,8)); via=up(sit,r=(-.44,.42,.42),rb=(-.2,-.5,.8),pR=(-.7,.6,-.6),hd=(15,0,-3)); look=up(sit,hd=(-4,0,40),ch=(10,0,8)); look2=up(sit,hd=(-6,0,-44),ch=(10,0,-8))
    lean=dict(S0,**C,hp=hz(.20,.40),hr=(40,0,0),sp=(12,0,0),ch=(8,0,0),hd=(-30,0,0),kp=(0,-1,.6),fL=F_(.13,-.16,.10,8,0),fR=F_(-.14,.16,.16,-10,38),l=(.17,-.24,.42),lb=(.5,-.3,.5),pL=(.2,-.1,-1),r=(-.20,-.02,.44),rb=(-.5,-.3,.5),pR=(-.2,-.1,-1),op=(16,),opR=(16,))
    rise=dict(S0,**C,hp=(0,.05,-.16),hr=(26,0,0),sp=(8,0,0),ch=(6,0,0),hd=(-14,0,0),kp=(0,-1,.4),fL=F_(.13,-.10,.10,10,0),fR=F_(-.12,.10,.11,-14,10),l=(.25,-.16,.80),lb=(.3,-.9,.3),pL=(.6,1,-.2),r=(-.25,-.10,.80),rb=(-.3,-.9,.3),pR=(-.6,1,-.2),op=(26,),opR=(26,))
    end=dict(S0,**{**C,'coat':S0.get('coat',(0,0)),'tail':S0.get('tail',(0,0))},kp=(0,0,0))
    return spline([(0,lie),(16,br),(30,lie),(46,turn_),(60,hand),(74,hand),(92,half),(104,sit),(113,via),(124,head),(131,shake),(138,head),(145,shake),(155,via),(166,look),(174,look),(186,look2),(195,look2),(207,sit),(222,lean),(242,rise),(262,end),(270,end)],270,False)
C_=lambda:__import__('chase_moves')
CLIPS={'Sip':lambda:sip(ST),'Toss':lambda:toss(ST),'SpearReady':spearReady,'SpearRun':spearRun,'SpearHit':spearHit,'SpearLow':lambda:spearHit(-.30,-.24),'SpearHigh':lambda:spearHit(.36,.42),'Slide':lambda:C_().slide(16,.44,.26,'hero'),'Stumble':lambda:C_().stumble(16,.44,.26,'hero'),'Flee':lambda:C_().flee(16,.44,.26,'hero'),'Hurdle':lambda:C_().hurdle(16,.44,.26,'hero'),'Receive':lambda:C_().receive(SI),'Unlock':lambda:C_().unlock(SI),'UnlockHigh':lambda:C_().unlock(SI,1.50),'Sneak':lambda:low(gait(36,.25,.10,False,True)),'Crouch':lambda:crouch(SI),'Pocket':pocket,'Drink':lambda:drink(SI),'TakeIt':takeIt,'GetUp':lambda:getUp(SI),'MakeBed':lambda:__import__('home_moves').makeBed(SI),'FeelCrystal':lambda:__import__('home_moves').feelCrystal(SI),'Door':door,'coatTug':coatTug,'Idle':idle,'Walk':lambda:gait(30,.30,.07,False),'Run':lambda:gait(20,.44,.24,True),'Slash':slash,'XSlash':xslash,'swordSheathe':swordSheathe,'swordUnsheathe':swordUnsheathe,'walkUnsheathe':lambda:draw(30,.30,.07,False,2),'runUnsheathe':lambda:draw(20,.44,.24,True,2),'idleSheathed':idleSheathed,'walkSheathed':lambda:gait(30,.30,.07,False,True),'runSheathed':lambda:gait(20,.44,.24,True,True),'Guard':guard,'Hurt':hurt,'Cast':cast,'castLightning':castLightning,'castFireball':castFireball,'castHeal':castHeal,'spReady':spReady,'spDash':spDash,'spCut1':spCut1,'spCut2':spCut2,'spCut3':spCut3,'Weak':weak,'KO':ko,'Victory':victory}
LOOPS=('SpearRun','Flee','Sneak','Crouch','spDash','Guard','Weak','walkUnsheathe','runUnsheathe','Idle','Walk','Run','idleSheathed','walkSheathed','runSheathed')
def run(rig,sc):
    global CLIPS,LOOPS
    if K.DAX: import dax_moves as X; CLIPS,LOOPS=X.CLIPS,X.LOOPS
    if K.KNI or K.KING: import castle_moves as X; CLIPS,LOOPS=(X.KNIGHT,X.KNIGHT_L) if K.KNI else (X.KINGC,X.KING_L)
    if K.CAS or K.MOM: import home_moves as X; CLIPS,LOOPS=X.CLIPS,X.LOOPS
    import bpy
    sc.render.fps=30; rest={b.name:b.matrix_local.copy() for b in rig.data.bones}; order=list(K.BONES); rig.animation_data_create()
    for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
    for name,fn in CLIPS.items():
        if os.environ.get('ONLY') and name not in os.environ['ONLY'].split(','): continue
        fr=fn(); mem={}; [solve(q,mem) for q in fr if name in LOOPS]; poses=[solve(q,mem) for q in fr]; K.ALT or cloth.simulate(poses,fr,name in LOOPS); act=bpy.data.actions.new(name); act.use_fake_user=True; rig.animation_data.action=act; last={}
        for i,q in enumerate(fr):
            Rr,H=poses[i]; PM={}
            for n in order:
                R,h=Rr[n],H[n]; d=Matrix.Translation(h.tolist())@Matrix(R.tolist()).to_4x4()@Matrix.Translation((-K.BONES[n][0]).tolist()); PM[n]=d@rest[n]
                p=K.BONES[n][2]; b=(PM[p]@rest[p].inverted()@rest[n]).inverted()@PM[n] if p else rest[n].inverted()@PM[n]
                pb=rig.pose.bones[n]; l,r,_=b.decompose()
                if n in last and last[n].dot(r)<0: r=-r
                last[n]=r.copy(); pb.rotation_quaternion=r; pb.keyframe_insert('rotation_quaternion',frame=i)
                if n in('hips','weapon'): pb.location=l; pb.keyframe_insert('location',frame=i)
    rig.animation_data.action=bpy.data.actions.get('Idle') or bpy.data.actions[0]; sc.frame_end=64
