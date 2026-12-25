"""Hand-sculpted low-poly hero. Every vertex comes from the profiles below (Z up, facing -Y, metres)."""
import os,numpy as np
WHO=os.environ.get('WHO','hero'); DAX=WHO=='dax'; KID,ELD,VEN,GAL=(WHO==w for w in('kid','elder','vendor','gal')); KING=WHO=='king'; BIG=WHO=='giant'; KNI=WHO=='knight' or BIG; FOLK=KID or ELD or VEN or GAL or KING; CAS=WHO=='casual' or KID or ELD or VEN; MAG=WHO=='mage'; MOM=WHO=='mom' or MAG or GAL; ALT=DAX or CAS or MOM or KNI or KING   # same skeleton and tools for everyone; ALT = anyone not in the battle coat
from math import sin,cos,pi,radians
V=lambda *a:np.array(a,float)
def nz(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
def interp(t,tab):
    tab=np.array(tab,float); return np.array([np.interp(t,tab[:,0],tab[:,i]) for i in range(1,tab.shape[1])])
from scipy.interpolate import PchipInterpolator
def smooth(tab):
    tab=np.array(tab,float); f=PchipInterpolator(tab[:,0],tab[:,1:],axis=0)
    lo,hi=tab[0,0],tab[-1,0]
    one=tab.shape[1]==2
    return (lambda t:float(f(np.clip(t,lo,hi))[0])) if one else (lambda t:f(np.clip(t,lo,hi)))

# ---------- skeleton -------------------------------------------------------
S=1  # +x is the character's left
def side(p,s): return V(p[0]*s,p[1],p[2])
SH=V(.178,.012,1.432); AD=nz(V(.60,.0,-.80))
EL=SH+AD*.272+V(0,.008,0); WR=EL+nz(AD+V(0,-.05,0))*.248
HIP=V(.086,.012,.93); KN=V(.102,-.006,.505); AN=V(.108,.024,.10); BALL=V(.116,-.105,.03)
BONES={ # name:(head,tail,parent)
 'root':(V(0,0,0),V(0,-.25,0),None),
 'hips':(V(0,.012,.95),V(0,.01,1.06),'root'),
 'spine':(V(0,.01,1.06),V(0,.008,1.22),'hips'),
 'chest':(V(0,.008,1.22),V(0,.018,1.475),'spine'),
 'neck':(V(0,.018,1.475),V(0,.014,1.565),'chest'),
 'head':(V(0,.014,1.565),V(0,.012,1.78),'neck'),
 'hair_tail':(V(0,.115,1.64),V(0,.165,1.46),'head'),
 'hair_front':(V(.02,-.07,1.75),V(.06,-.115,1.62),'head'),
}
if MAG: BONES.update(hood=(V(0,.075,1.500),V(0,.075,1.62),'head'),shade=(V(0,.020,1.655),V(0,.020,1.75),'head'),fringe=(V(0,.020,1.655),V(0,.020,1.75),'head'),cowl=(V(0,.070,1.470),V(0,.070,1.56),'chest'))
for s,n in((1,'L'),(-1,'R')):
    m=lambda p:side(p,s)
    H=nz(WR-EL)
    BONES[f'shoulder.{n}']=(m(V(.03,.015,1.44)),m(SH),'chest')
    BONES[f'upperarm.{n}']=(m(SH),m(EL),f'shoulder.{n}')
    BONES[f'forearm.{n}']=(m(EL),m(WR),f'upperarm.{n}')
    BONES[f'hand.{n}']=(m(WR),m(WR+H*.09),f'forearm.{n}')
    BONES[f'fingers.{n}']=(m(WR+H*.085),m(WR+H*.13),f'hand.{n}')
    # knuckle, middle and end joints (shared by the four fingers) and the thumb, so the hand can open flat
    _h=nz(m(WR)-m(EL)); _f=nz(V(0,-1,0)-_h*np.dot(V(0,-1,0),_h)); _n=np.cross(_h,_f); _n=-_n if _n[0]*s>0 else _n; _q=m(WR)+_h*.084; _p=[_q+_h*.026+_n*.010,_q+_h*.030+_n*.044,_q+_h*.004+_n*.062,_q-_h*.018+_n*.050]
    BONES[f'fmid.{n}']=(_p[0],_p[1],f'fingers.{n}'); BONES[f'ftip.{n}']=(_p[1],_p[2],f'fmid.{n}'); BONES[f'fend.{n}']=(_p[2],_p[3],f'ftip.{n}')
    _t=m(WR)+_h*.022+_f*.030; BONES[f'thumb.{n}']=(_t,_t+_h*.05+_f*.013+_n*.04,f'hand.{n}')
    BONES[f'thigh.{n}']=(m(HIP),m(KN),'hips')
    BONES[f'shin.{n}']=(m(KN),m(AN),f'thigh.{n}')
    BONES[f'foot.{n}']=(m(AN),m(BALL),f'shin.{n}')
    BONES[f'toe.{n}']=(m(BALL),m(BALL+V(.004,-.075,0)),f'foot.{n}')
HD=nz(WR-EL)
def handframe(s):
    h=side(HD,s); f=nz(V(0,-1,0)-h*np.dot(V(0,-1,0),h)); n=np.cross(h,f)
    if n[0]*s>0:n=-n      # palm faces the body
    return side(WR,s),h,f,n
w0,h0,f0,n0=handframe(-1)
GRIP=w0+h0*.082+n0*.034
BONES['weapon']=(GRIP,GRIP+f0*.3,'chest')   # hangs off the chest so it can sit in the hand or on his back

# ---------- mesh accumulator -----------------------------------------------
class Mesh:
    def __init__(s): s.v=[];s.w=[];s.f=[];s.uv=[];s.part=[];s.flat=[];s.parts=[]
M=Mesh(); OPEN=[False]; KEEP={'palm','finger0','finger1','finger2','finger3','thumb'} if KNI else {'pelvis','palm','finger0','finger1','finger2','finger3','thumb','head','neck','ear','scalp'}|({'lock','tail','tie'} if WHO=='casual' else set()); DROP_={'kid':('vest','cord','pend'),'elder':('cord','pend'),'vendor':('vest','cord','pend')}.get(WHO,()); SWAP={'trouser':'dpants','glove':'armor' if KNI else 'skin','coat':'dshirt','lining':'dshirt','trim':'dshirt'}
def add(name,mat,rings,wts,closed=True,cap0=False,cap1=False,dens=1.,flat=False,flip=None,tri=False):
    if ALT:
        if DROP_ and name.startswith(DROP_): return
        if not OPEN[0] and (name.split('.')[0] not in KEEP or MOM and name=='pelvis'): return
        mat=mat if name=='tie' else SWAP.get(mat,mat)
    """rings: [nv][nu][3]; wts: list per ring (dict) or per ring per vert. Grid UVs, one atlas island."""
    if MAG and name in('ear','scalp'): wts={'fringe':1}      # out of sight while the hood is up
    R=np.array(rings,float); nv,nu,_=R.shape; b=len(M.v); pid=len(M.parts)
    for i in range(nv):
        for j in range(nu):
            M.v.append(R[i,j]); w=wts if isinstance(wts,dict) else wts[i]
            M.w.append(w[j] if isinstance(w,list) else w)
    c=nu if closed else nu-1
    seg=np.linalg.norm(np.diff(R,axis=0),axis=2).mean(1); vv=np.r_[0,np.cumsum(seg)]; H=vv[-1]
    RR=np.concatenate([R,R[:,:1]],1) if closed else R
    sg=np.linalg.norm(np.diff(RR,axis=1),axis=2).mean(0); uu=np.r_[0,np.cumsum(sg)]; W=uu[-1]
    vv=vv/max(H,1e-6); uu=uu/max(W,1e-6)
    faces=[]
    for i in range(nv-1):
        for j in range(c):
            k=(j+1)%nu
            faces.append(([b+i*nu+j,b+i*nu+k,b+(i+1)*nu+k,b+(i+1)*nu+j],
                          [(uu[j],vv[i]),(uu[j+1],vv[i]),(uu[j+1],vv[i+1]),(uu[j],vv[i+1])]))
    if tri: faces=[([f[i] for i in t],[u[i] for i in t]) for f,u in faces for t in((0,1,2),(0,2,3))]   # both cloth layers fold alike
    for do,i,v in((cap0,0,0.),(cap1,nv-1,1.)):
        if do is not False:
            ce=R[i].mean(0) if do is True else np.asarray(do,float)
            M.v.append(ce); w=wts if isinstance(wts,dict) else wts[i]; M.w.append(w[0] if isinstance(w,list) else w); q=len(M.v)-1
            for j in range(c):
                k=(j+1)%nu; t=[b+i*nu+j,q,b+i*nu+k]; u=[(uu[j],v),((uu[j]+uu[j+1])/2,v),(uu[j+1],v)]
                if i: t=t[::-1];u=u[::-1]
                faces.append((t,u))
    if flip is None:   # orient closed solids outwards by signed volume
        vol=0;P=M.v;o=R.reshape(-1,3).mean(0)
        for f,_ in faces:
            for a in range(1,len(f)-1): vol+=np.dot(P[f[0]]-o,np.cross(P[f[a]]-o,P[f[a+1]]-o))
        flip=vol<0
    for f,u in faces:
        if flip: f=f[::-1];u=u[::-1]
        M.f.append(f);M.uv.append(u);M.part.append(pid);M.flat.append(flat)
    M.parts.append(dict(name=name,mat=mat,W=max(W,.004)*dens,H=max(H,.004)*dens))
def lerpw(*pairs):
    """pairs (t,{bone:w}) -> function"""
    def f(t):
        for (a,wa),(b,wb) in zip(pairs,pairs[1:]):
            if t<=b:
                k=np.clip((t-a)/(b-a),0,1); out={}
                for n,x in wa.items(): out[n]=out.get(n,0)+x*(1-k)
                for n,x in wb.items(): out[n]=out.get(n,0)+x*k
                return {n:x for n,x in out.items() if x>1e-3}
        return pairs[-1][1]
    return f
def ell(c,a,b,ra,rb,n,p=2.,ph=0):
    """super-ellipse ring round c in the plane of a,b"""
    o=[]
    for j in range(n):
        t=2*pi*j/n+ph; x,y=cos(t),sin(t)
        o.append(c+a*ra*np.sign(x)*abs(x)**(2/p)+b*rb*np.sign(y)*abs(y)**(2/p))
    return o
def tube(name,mat,pts,rad,wts,n=8,ref=V(0,-1,0),p=2.,**k):
    pts=np.array(pts,float); rings=[]
    for i,c in enumerate(pts):
        t=nz(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)])
        a=nz(ref-t*np.dot(ref,t)); b=np.cross(t,a); r=rad[i]
        ra,rb=(r,r) if np.isscalar(r) else r
        rings.append(ell(c,a,b,ra,rb,n,p))
    add(name,mat,rings,wts,**k)
TUBE=tube
def slab(name,mat,c,x,y,z,sx,sy,sz,w,bev=.7,**k):
    """bevelled box centred at c with half sizes"""
    sq=[(-1,-1),(1,-1),(1,1),(-1,1)]
    rs=[[c+z*sz*h+x*sx*q*a+y*sy*q*b for a,b in sq] for h,q in((-1,bev),(-.55,1),(.55,1),(1,bev))]
    add(name,mat,rs,w,cap0=True,cap1=True,flat=True,**k)

X,Y,Z=V(1,0,0),V(0,1,0),V(0,0,1)
# ---------- torso ----------------------------------------------------------
TORSO=smooth([(.862,.050,.044,.014),(.888,.118,.080,.014),(.94,.156,.110,.014),(1.0,.146,.102,.010),(1.07,.130,.091,.004),
 (1.15,.135,.095,.0),(1.24,.153,.108,-.002),(1.32,.166,.114,.0),(1.39,.166,.108,.006),(1.44,.140,.088,.014),(1.475,.092,.066,.018),(1.50,.064,.058,.018)])
tw=lerpw((.9,{'hips':1}),(1.0,{'hips':1}),(1.12,{'spine':1}),(1.2,{'spine':.7,'chest':.3}),(1.3,{'chest':1}))
def trow(z,n,off=0,p=2.3):
    rx,ry,cy=TORSO(z); return ell(V(0,cy,z),-Y,X,ry+off,rx+off,n,p)
zs=[.862,.888,.94,1.0,1.03]; add('pelvis','trouser',[trow(z,14) for z in zs],[tw(z) for z in zs],cap0=True)
zs=[1.01,1.07,1.15,1.24,1.32,1.39,1.44,1.475,1.502]; add('shirt','shirt',[trow(z,14) for z in zs],[tw(z) for z in zs],dens=1.2)

# ---------- legs, boots -----------------------------------------------------
LEG=smooth([(-.10,.060,.058),(-.05,.080,.078),(0,.090,.092),(.12,.092,.093),(.3,.083,.083),(.5,.069,.070),(.62,.061,.060),(.70,.061,.058),(.78,.062,.058),(.9,.066,.060),(1.0,.058,.053)])
for s,n in((1,'L'),(-1,'R')):
    a,b,c=side(HIP+V(0,0,-.005),s),side(KN,s),side(V(.106,.018,.29),s)
    lw=lerpw((-.10,{'hips':1}),(0,{'hips':.5,f'thigh.{n}':.5}),(.14,{f'thigh.{n}':1}),(.60,{f'thigh.{n}':1}),(.67,{f'thigh.{n}':.5,f'shin.{n}':.5}),(.74,{f'shin.{n}':1}),(1,{f'shin.{n}':1}))
    ts=[-.10,-.05,0,.06,.12,.28,.45,.6,.67,.74,.86,1.0]; k=.67
    pts=[a+(b-a)*(t/k) if t<=k else b+(c-b)*((t-k)/(1-k)) for t in ts]
    tube('leg.'+n,'trouser',pts,[LEG(t) for t in ts],[lw(t) for t in ts],n=10,p=2.2,dens=1.1)
    # knee guard
    kc=b+V(0,-.058,.005)
    rs=[]
    for z,w,d in((-.062,.024,.0),(-.03,.044,-.010),(.012,.049,-.017),(.05,.040,-.008),(.066,.022,.002)):
        rs.append([kc+V(w*q,d+abs(q)**2*.030,z) for q in(-1,-.5,0,.5,1)])
    add('knee.'+n,'metal',rs,{f'shin.{n}':.55,f'thigh.{n}':.45},closed=False,flip=False,flat=True,dens=1.3)
    # boot shaft
    p0=[(.375,.071,.068),(.355,.074,.071),(.27,.064,.061),(.18,.052,.049),(.12,.048,.046),(.07,.050,.046)]
    pts=[side(V(np.interp(z,[.1,.505],[.108,.102]),np.interp(z,[.07,.1,.29,.505],[.028,.026,.018,-.006]),z),s) for z,_,_ in p0]
    bw=lerpw((.09,{f'foot.{n}':1}),(.13,{f'foot.{n}':.5,f'shin.{n}':.5}),(.18,{f'shin.{n}':1}))
    tube('boot.'+n,'boot',pts,[(q,r) for _,q,r in p0],[bw(z) for z,_,_ in p0],n=10,dens=1.1)
    # foot: sections from heel to toe (y, half-width, height, x drift)
    rs=[];ws=[]
    for y,w,h,dx in((.082,.022,.062,0),(.070,.037,.088,0),(.025,.042,.118,0),(-.035,.044,.096,.003),(-.09,.050,.068,.007),(-.135,.048,.052,.008),(-.168,.034,.040,.007),(-.180,.016,.028,.005)):
        cx=.108+dx; prof=[(-1,0),(-1.04,.24),(-.9,.6),(-.45,.95),(0,1.03),(.45,.95),(.9,.6),(1.04,.24),(1,0),(0,0)]
        rs.append([side(V(cx+w*q,y,.003+h*r+(.006 if y<-.15 else 0)),s) for q,r in prof])
        ws.append({f'toe.{n}':1} if y<-.12 else {f'toe.{n}':.4,f'foot.{n}':.6} if y<-.08 else {f'foot.{n}':1})
    add('foot.'+n,'boot',rs,ws,cap0=True,cap1=True,dens=1.2)
    # boot straps
    for z,r in((.315,.0735),(.145,.0535)):
        c=V(np.interp(z,[.1,.505],[.108,.102])*s,np.interp(z,[.07,.1,.29,.505],[.028,.026,.018,-.006]),z)
        add(f'bstrap{z}.{n}','leather',[ell(c+Z*d,-Y,X,r+.001,r-.001,10) for d in(-.013,.013)],bw(z),flip=False,dens=1.3)
        slab(f'bbuck{z}.{n}','brass',c+V(.6*s,-.8,0)*(r+.002),nz(V(.8*s,.6,0)),Z,nz(V(.6*s,-.8,0)),.013,.016,.004,bw(z))

# ---------- arms ------------------------------------------------------------
ARM=smooth([(0,.060,.058),(.10,.069,.066),(.25,.063,.059),(.45,.054,.051),(.55,.053,.050),(.70,.051,.047),(.86,.046,.042),(1,.044,.040)])
for s,n in((1,'L'),(-1,'R')):
    a,b,c=side(SH,s),side(EL,s),side(WR,s); inn=side(V(.105,.014,1.445),s)
    aw=lerpw((-.2,{'chest':.8,f'shoulder.{n}':.2}),(0,{'chest':.15,f'shoulder.{n}':.35,f'upperarm.{n}':.5}),(.12,{f'upperarm.{n}':1}),(.44,{f'upperarm.{n}':1}),(.523,{f'upperarm.{n}':.5,f'forearm.{n}':.5}),(.6,{f'forearm.{n}':1}),(1,{f'forearm.{n}':1}))
    k=.523; ts=[0,.1,.24,.42,.523,.62,.74]
    P=lambda t:a+(b-a)*(t/k) if t<=k else b+(c-b)*((t-k)/(1-k))
    pts=[inn]+[P(t) for t in ts]
    rad=[(.046,.040)]+[ARM(t) for t in ts]; rad[-1]=(.060,.056); rad[-2]=(.056,.052)
    # sculpt shoulder ring so it slopes from the neck
    tube('sleeve.'+n,'coat',pts,rad,[aw(-.2)]+[aw(t) for t in ts],n=10,dens=1.1)
    # turned cuff showing lining
    tube('cuff.'+n,'lining',[P(.735),P(.72),P(.665),P(.655)],[(.052,.048),(.065,.061),(.064,.060),(.054,.050)],{f'forearm.{n}':1},n=10,dens=1.2)
    # glove gauntlet
    ts=[.70,.80,.90,.965,1.02]; tube('gaunt.'+n,'glove',[P(t) for t in ts],[(.049,.045),(.047,.042),(.042,.036),(.041,.033),(.043,.034)],[aw(.9)]*5,n=8,dens=1.4)
    add('gstrap.'+n,'leather',[ell(P(t),-Y,nz(np.cross(nz(c-b),-Y)),.0445,.039,8) for t in(.885,.925)],{f'forearm.{n}':1},flip=(s>0),dens=1.3)
    # hand: palm + four curled fingers + thumb
    w,h,f,nn=handframe(s); hw={f'hand.{n}':1}; fw={f'fingers.{n}':1}
    rs=[]
    for d,wd,th,o in((-.030,.020,.016,0),(-.008,.034,.024,0),(.03,.040,.019,.002),(.07,.044,.017,.0),(.092,.042,.014,.002)):
        rs.append(ell(w+h*d+nn*o,f,nn,wd,th,8,2.8))
    add('palm.'+n,'glove',rs,hw,cap0=True,cap1=True,dens=1.6)
    for i,(o,l) in enumerate(((.032,.95),(.011,1.05),(-.011,1.0),(-.031,.85))):
        q=w+h*.084+f*o
        path=[q-nn*.001,q+(h*.026+nn*.010)*l,q+(h*.030+nn*.044)*l,q+(h*.004+nn*.062)*l,q+(-h*.018+nn*.050)*l]
        tube(f'finger{i}.{n}','glove',path,[(.0112,.0118),(.0112,.0118),(.0105,.011),(.0098,.010),(.0075,.0075)],[{f'hand.{n}':.4,f'fingers.{n}':.6},{f'fingers.{n}':.5,f'fmid.{n}':.5},{f'fmid.{n}':.5,f'ftip.{n}':.5},{f'ftip.{n}':.5,f'fend.{n}':.5},{f'fend.{n}':1}],n=5,ref=f,cap1=True,dens=1.4)
    q=w+h*.022+f*.030
    tube('thumb.'+n,'glove',[q,q+h*.026+f*.016+nn*.016,q+h*.050+f*.013+nn*.040,q+h*.062+f*.004+nn*.062],[(.015,.015),(.0145,.0145),(.012,.012),(.0085,.0085)],[{f'hand.{n}':.5,f'thumb.{n}':.5}]+[{f'thumb.{n}':1}]*3,n=5,ref=h+f,cap1=True,dens=1.4)
    if s<0: continue

# ---------- pauldron (left shoulder only, three lames) ----------------------
w='L'; a=SH; d=AD; up=nz(np.cross(V(0,1,0),d)); up=up if up[2]>0 else -up
for i,(t,r,l) in enumerate(((-.035,.088,.070),(.030,.082,.052),(.074,.074,.044))):
    rs=[]
    for u,k in((0,.90),(.12,1.0),(.75,1.05),(1,1.03)):
        c=a+d*(t+l*u); row=[]
        for q in np.linspace(-1,1,9):
            th=q*radians(98 if i==0 else 84); row.append(c+(up*cos(th)*1.0-Y*sin(th)*.96)*r*k*(1 if i or u else .62)-(d*.018 if (i==0 and u==0) else 0))
        rs.append(row)
    # direction so normals face out
    add(f'pauldron{i}','plate',rs,{'upperarm.L':.45,'shoulder.L':.4,'chest':.15} if i==0 else {'upperarm.L':.75,'shoulder.L':.25} if i==1 else {'upperarm.L':1},closed=False,flip=False,dens=1.4)
    M_last=len(M.parts)-1

# ---------- coat ------------------------------------------------------------
COAT=smooth([(.44,.232,.205,.022),(.62,.212,.180,.020),(.80,.192,.155,.016),(.92,.193,.143,.014),(1.0,.168,.123,.010),(1.05,.149,.108,.006),
 (1.12,.150,.110,.002),(1.22,.167,.123,-.001),(1.32,.184,.130,.0),(1.39,.186,.123,.007),(1.435,.163,.103,.014),(1.465,.118,.083,.018),(1.49,.092,.074,.018)])
def coat(ph,z,off=0,p=2.25):
    rx,ry,cy=COAT(z); x,y=sin(ph),-cos(ph)
    return V((rx+off)*np.sign(x)*abs(x)**(2/p),cy+(ry+off)*np.sign(y)*abs(y)**(2/p),z)
def shell(name,grid,wts,th=.007,dens=1.1):
    """two-sided cloth: outer coat, inner lining and a rim"""
    G=np.array(grid); du=np.gradient(G,axis=1); dv=np.gradient(G,axis=0); N=np.cross(du,dv); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9
    I=G-N*th
    add(name,'coat',G,wts,closed=False,flip=False,dens=dens,tri=True); add(name+'_in','lining',I,wts,closed=False,flip=True,dens=dens*.7,tri=True)
    nv,nu,_=G.shape; loop=[(0,j) for j in range(nu)]+[(i,nu-1) for i in range(1,nv)]+[(nv-1,j) for j in range(nu-2,-1,-1)]+[(i,0) for i in range(nv-2,0,-1)]
    W=lambda i,j:(wts[i][j] if isinstance(wts[i],list) else wts[i])
    add(name+'_rim','trim',[[I[q] for q in loop],[G[q] for q in loop]],[[W(*q) for q in loop]]*2,flip=False,dens=1)
zs=[1.0,1.05,1.12,1.22,1.32,1.39,1.435,1.465]
gap=smooth([(1.0,.20),(1.05,.17),(1.12,.24),(1.22,.36),(1.32,.50),(1.39,.60),(1.435,.72),(1.465,.85)])
g=[]
for z in zs:
    o=float(gap(z)); g.append([coat(p,z) for p in np.linspace(o,2*pi-o,17)])
shell('jacket',g,[tw(z) for z in zs])
# lapels: folded-back flaps showing lining
for s,n in((1,'L'),(-1,'R')):
    rs=[]
    for z in(1.13,1.2,1.28,1.36,1.42,1.455):
        o=float(gap(z)); wd=np.interp(z,[1.13,1.3,1.4,1.455],[.03,.30,.40,.22])
        rs.append([coat(s*(o+wd*q),z,.004+.009*sin(pi*min(q+.12,1))) for q in(0,.5,1)])
    add('lapel.'+n,'lining',rs,[tw(z) for z in(1.13,1.2,1.28,1.36,1.42,1.455)],closed=False,flip=s<0,dens=1.3)
# stand collar
rs=[]
for z,rx,ry,o,cy in((1.452,.128,.086,.80,.018),(1.485,.100,.082,.72,.018),(1.525,.099,.090,.70,.022),(1.562,.108,.100,.78,.028)):
    rs.append([V(sin(p)*rx,cy-cos(p)*ry,z+.016*(1-abs(cos(p/2))**2*1)-.012*(p<.9 or p>2*pi-.9)) for p in np.linspace(o,2*pi-o,13)])
shell('collar',rs,[{'chest':1},{'chest':1},{'chest':.85,'neck':.15},{'chest':.7,'neck':.3}],dens=1.3)
# skirts: two tails split at the back, longer behind; the left side is cut longer.
# Each tail hangs on a grid of bones (5 chains x 3 links) that animate.py drives as cloth.
CH_N,ROWS,LEV=5,8,(0,2,4,7)
_lap=lambda q:np.clip((q-.72)/.2,0,1)
def skirtpt(s,q,v):
    o=np.interp(v,[0,.3,1],[.26,.56,.96]); e=pi+np.interp(v,[0,.5,1],[.10,.09,.02] if s>0 else [.03,.02,-.02])      # the left tail laps over the right one
    hem=.60-.15*q**1.4-(.05 if s>0 else 0)
    return coat(s*(o+(e-o)*q),1.02+(hem-1.02)*v,.004+.010*v*sin(q*pi*5)+(.011*_lap(q) if s>0 else 0))
for s,n in((1,'L'),(-1,'R')):
    for c in range(CH_N):
        P=[skirtpt(s,c/(CH_N-1),l/(ROWS-1)) for l in LEV]
        for k in range(3): BONES[f'coat{c}{k}.{n}']=(P[k],P[k+1],f'coat{c}{k-1}.{n}' if k else 'hips')
    g=[];ws=[]
    for i in range(ROWS):
        row=[];wr=[]; seg=[k for k in range(3) if LEV[k]<=i<=LEV[k+1]]
        for j in range(9):
            c=j/2; c0=int(min(c,CH_N-2)); f=c-c0; d={}
            for k in seg:
                for cc,x in((c0,1-f),(c0+1,f)):
                    if x>0: d[f'coat{cc}{k}.{n}']=x/len(seg)
            row.append(skirtpt(s,j/8,i/(ROWS-1))); wr.append(d if i else {'hips':1})
        if s<0: row=row[::-1];wr=wr[::-1]
        g.append(row);ws.append(wr)
    shell('skirt.'+n,g[::-1],ws[::-1],dens=1.0)

# ---------- belts, strap, pouch ---------------------------------------------
add('belt','leather',[[coat(p,z,.010) for p in np.linspace(0,2*pi,18,endpoint=False)] for z in(1.005,1.05)],{'hips':.8,'spine':.2},flip=False,dens=1.3)
rs=[]
for d in(-.022,.022): rs.append([coat(p,1.0-.05*sin(p-.5)+d-.012,.013) for p in np.linspace(0,2*pi,18,endpoint=False)])
add('belt2','leather',rs,{'hips':1},flip=False,dens=1.3)
c=coat(0,1.028,.014); slab('buckle','brass',c,X,Z,-Y,.030,.028,.006,{'hips':.8,'spine':.2},dens=2)
rs=[]
for d in(-.02,.02): rs.append([coat(p,1.245+.165*sin(p)*(-1)*-1+d*(1 if abs(cos(p))>.3 else 1),.0115) for p in np.linspace(0,2*pi,22,endpoint=False)])
add('strap','leather',rs,[[tw(q[2]) for q in r] for r in rs],flip=False,dens=1.3)
c=coat(.25,1.245+.165*sin(.25),.016); o=nz(V(sin(.25),-cos(.25),0)); t=nz(V(cos(.25),sin(.25),.75)); slab('sbuckle','brass',c,t,nz(np.cross(o,t)),o,.020,.026,.005,{'chest':1},dens=2)
for i,p in enumerate((-1.25,-1.75)):
    c=coat(p,.965,.044); o=nz(V(sin(p),-cos(p),0)); t=nz(np.cross(Z,o)); slab(f'pouch{i}','leather',c,t,Z,o,.036,.044,.022,({'coat10.R':.5,'coat20.R':.5} if i==0 else {'coat20.R':1}),bev=.85,dens=1.3)
    slab(f'pouchb{i}','brass',c+o*.023-Z*.004,t,Z,o,.007,.010,.004,({'coat10.R':.5,'coat20.R':.5} if i==0 else {'coat20.R':1}))

# ---------- head -------------------------------------------------------------
CH,HT=1.548,.229
HW=smooth([(0,.016),(.05,.031),(.12,.0455),(.22,.0595),(.36,.0665),(.5,.0715),(.64,.0745),(.78,.0715),(.89,.056),(.96,.034),(1,.012)])
HF=smooth([(0,-.080),(.05,-.0865),(.11,-.0855),(.15,-.0865),(.20,-.0885),(.26,-.0885),(.36,-.0885),(.46,-.0875),(.53,-.0895),(.60,-.0935),(.70,-.0915),(.80,-.080),(.90,-.056),(.96,-.032),(1,-.008)])
HB=smooth([(0,-.02),(.05,.0),(.12,.022),(.22,.048),(.36,.078),(.5,.097),(.64,.104),(.78,.097),(.89,.074),(.96,.047),(1,.02)])
PHI=[0,8,17,29,43,60,80,104,134,180]; PHI=PHI+[360-p for p in PHI[1:-1]][::-1]
g2=lambda x,s:np.exp(-(x/s)**2)
def headpt(deg,t):
    w,f,b=float(HW(t)),float(HF(t)),float(HB(t)); a=radians(deg); x,y=sin(a),-cos(a); yc=.006 if t>.1 else -.02; p=2.35
    px=w*np.sign(x)*abs(x)**(2/p) if y>0 else w*np.sign(x)*abs(x)**(1.0)
    py=yc+(b-yc)*abs(y)**(2/2.1) if y>0 else yc+(f-yc)*max(1-abs(px/w)**p,0)**(1/p)
    if y<0:
        ax=abs(px); dy=0
        dy+=.0085*g2(ax-.031,.016)*g2(t-.475,.055)               # eye socket
        dy-=.0040*g2(ax-.030,.020)*g2(t-.575,.035)               # brow
        dy-=.0050*g2(ax-.046,.016)*g2(t-.375,.06)                # cheekbone
        dy+=.0035*g2(ax-.045,.014)*g2(t-.21,.06)                 # hollow cheek
        dy-=.0045*g2(ax,.015)*g2(t-.195,.030)                    # lips
        dy-=.0040*g2(ax,.013)*g2(t-.055,.035)                    # chin
        nose=np.interp(t,[.255,.275,.315,.36,.42,.49,.56],[0,.016,.0235,.0195,.0135,.0075,0])
        dy-=nose*g2(ax,.0085+.006*np.clip((.36-t)/.08,0,1))
        py+=dy
    return V(px,py,CH+HT*t)
TT=[0,.05,.11,.155,.19,.225,.262,.29,.325,.375,.43,.48,.53,.585,.66,.75,.84,.92,.97]
add('head','face',[[headpt(p,t) for p in PHI] for t in TT],{'head':1},cap1=V(0,.006,CH+HT),cap0=V(0,-.045,CH+.004),dens=2.6)
zs=[1.455,1.50,1.545,1.60]; add('neck','skin',[ell(V(0,y,z),-Y,X,r,q,10) for z,y,r,q in((1.455,.020,.056,.062),(1.50,.022,.049,.049),(1.545,.022,.048,.046),(1.60,.028,.050,.047))],[{'chest':1},{'chest':.3,'neck':.7},{'neck':.6,'head':.4},{'head':1}],dens=1.3)
for s in(1,-1):
    e=V(.0715*s,.012,CH+HT*.42); rs=[]
    for z,w,o in((-.026,.006,.002),(-.014,.011,.006),(.006,.016,.011),(.022,.015,.012),(.031,.008,.008)):
        c=e+V(o*s*.5,.004+z*.18,z); rs.append(ell(c,Y,X*s,w,.004+o*.45,6))
    add('ear','skin',rs,{'head':1},cap0=True,cap1=True,dens=1.6)

# ---------- hair --------------------------------------------------------------
SC=V(0,.008,CH+HT*.66)
def skull(az,el,off=.0):   # az 0=front, + = character's left; el degrees above ear line
    a,e=radians(az),radians(el); d=V(sin(a)*cos(e),-cos(a)*cos(e),sin(e))
    r=V(.0775,.0985 if d[1]<0 else .099,.0815)+off; return SC+d*r,d
rs=[]
for k in range(7):
    row=[]
    for j in range(16):
        az=360*j/16; q=az if az<180 else az-360; low=np.interp(abs(q),[0,40,62,80,100,130,180],[20,18,2,-4,-22,-46,-52] if DAX else [34,28,2,-4,-22,-46,-52])
        row.append(skull(az,low+(86-low)*k/6,.0105+(.022*np.clip((k-1)/3,0,1) if DAX else 0))[0])
    rs.append(row)
add('scalp','hair',rs,{'head':1},cap1=True,dens=1.5)
def lock(az,el,tip,w,t=.011,bulge=.03,mat='hair',wt=None,n=5,twist=None):
    r,d=skull(az,el,-.004); tip=np.asarray(tip,float); m=(r+tip)/2+d*bulge
    P=[];ts=np.linspace(0,1,n)
    for q in ts: P.append((1-q)**2*r+2*q*(1-q)*m+q*q*tip)
    rings=[]
    for i,c in enumerate(P):
        tg=nz(P[min(i+1,n-1)]-P[max(i-1,0)]); o=nz(c-SC+V(0,0,1e-3)); o=nz(o-tg*np.dot(o,tg)); sd=np.cross(tg,o)
        k=np.interp(ts[i],[0,.3,.7,1],[.75,1,.72,.04]); rings.append([c+sd*w*k,c+o*t*k,c-sd*w*k,c-o*t*.55*k])
    if wt is None: W={'head':1}
    else: W=[{'head':1-q,wt:q} if 0<q<1 else ({'head':1} if q==0 else {wt:1}) for q in np.clip(ts*1.15,0,1)]
    add('lock',mat,rings,W,cap0=True,cap1=True,dens=1.25)
T=CH+HT  # crown height
hf='hair_front'
# parting sits on his right; the fringe sweeps across to his left
for az,el,tip,w,b,mat in[
 (-14,62,(.020,-.112,1.678),.017,.030,'hair'),(-4,60,(.044,-.110,1.660),.019,.034,'hair'),(8,58,(.064,-.096,1.640),.019,.034,'pale'),
 (22,56,(.080,-.074,1.622),.018,.030,'hair'),(36,50,(.088,-.050,1.604),.019,.024,'hair'),(-10,66,(.006,-.115,1.705),.011,.034,'hair')]:
    lock(az,el,tip,w,.010,b,mat,hf)
for az,el,tip,w,b in[(-26,58,(-.046,-.104,1.690),.015,.026),(-38,54,(-.068,-.086,1.662),.017,.024),(-52,48,(-.082,-.062,1.630),.018,.022),(-68,38,(-.088,-.034,1.606),.018,.016)]:
    lock(az,el,tip,w,.010,b,'hair',hf)
lock(20,70,(.074,-.074,1.668),.022,.011,.026,'hair',hf); lock(34,66,(.086,-.048,1.650),.022,.011,.022,'hair',hf); lock(-24,70,(-.040,-.098,1.708),.018,.011,.024,'hair',hf)
# side locks over the ears
for s in(1,-1):
    for az,el,x,y,z,w in[(60,40,.090,-.022,1.592,.018),(78,34,.093,.006,1.588,.020),(96,26,.088,.040,1.584,.021),(116,14,.078,.072,1.572,.022),(138,2,.056,.098,1.560,.022)]:
        lock(az*s,el,(x*s,y,z+(.008 if s<0 else 0)),w,.012,.018)
# crown: locks that hug the skull, layered like roof tiles, all swept back and to his left
def hug(a0,e0,a1,e1,off,w,lift=.016,mat='hair',wt=None):
    r=skull(a0,e0,-.004)[0]; tip=skull(a1,e1,off)[0]; da=(a1-a0+180)%360-180
    md=skull(a0+da*.5,(e0+e1)/2,lift)[0]; m=2*md-(r+tip)/2; d=skull(a0,e0)[1]
    lock(a0,e0,tip,w,.012,float(np.dot(m-(r+tip)/2,d)),mat,wt)
for i in range(13):                       # middle tier
    az=62+i*(236/12); j=(i*37%11)/11-.5
    hug(az,56+6*j,az+(10 if i%2 else -8),4+20*j-(14 if 100<az<260 else 0),.020+.010*(i%3==0),.024,.017)
for i in range(11):                       # upper tier
    az=30+i*(300/10); j=(i*29%7)/7-.5
    hug(az-10,74,az+12*(1 if az<180 else -1)+8*j,32+14*j,.024+.014*(i%3==1),.026,.020)
for a0,e0,a1,e1,o,w in((-30,80,60,58,.030,.024),(-60,82,128,54,.034,.024),(-20,84,178,50,.040,.025),(-150,84,-128,52,.034,.024),(-40,78,-86,50,.030,.024),(-25,72,-60,36,.026,.022),(-18,76,24,56,.030,.022)):
    hug(a0,e0,a1,e1,o,w,.026)
for az,el,tip,w,b in((165,24,(.030,.126,1.600),.022,.012),(-165,24,(-.030,.126,1.600),.022,.012),(158,-10,(.034,.104,1.545),.020,.010),(-158,-10,(-.034,.104,1.545),.020,.010),(180,-8,(0,.110,1.540),.020,.010)):
    lock(az,el,tip,w,.012,b)
# tied-back tail
tie=V(0,.118,1.640)
tube('tie','lining',[tie+V(0,-.012,.006),tie+V(0,.014,-.006)],[.0165,.0165],{'head':1},n=8,ref=X,cap0=True,cap1=True,dens=1.5)
for dx,dy,l,w in((0,.050,.215,.020),(.022,.036,.175,.015),(-.022,.040,.185,.015),(.006,.075,.150,.014)):
    P=[tie+V(0,.005,0),tie+V(dx*.7,.038+dy*.3,-.030),tie+V(dx,dy+.012,-l*.55),tie+V(dx*1.2,dy,-l)]
    tube('tail','hair',P,[.012,(w,w*.8),(w*.8,w*.62),.002],[{'head':1},{'head':.4,'hair_tail':.6},{'hair_tail':1},{'hair_tail':1}],n=5,ref=X,cap1=True,dens=1.25)

# ---------- weapon: a tuning-fork greatsword -----------------------------------
gl,ed,th=f0,h0,n0       # blade axis, edge direction, thickness
G=lambda l,e,t:GRIP+gl*l+ed*e+th*t
W={'weapon':1}
def wt(name,mat,secs,**k): add(name,mat,[[G(l,e,t) for e,t in sec] for l,sec in secs],W,cap0=True,cap1=True,flat=True,**k)
rnd=lambda r,q=1.,n=8:[(r*cos(2*pi*i/n)*q,r*sin(2*pi*i/n)) for i in range(n)]
wt('grip','grip',[(-.215,rnd(.0135,1.1)),(-.10,rnd(.0150,1.15)),(.0,rnd(.0140,1.1)),(.075,rnd(.0155,1.15))],dens=1.5)
wt('pommel','brass',[(-.262,rnd(.010)),(-.250,rnd(.022)),(-.226,rnd(.022)),(-.212,rnd(.0150))],dens=1.6)
wt('collarW','brass',[(.070,rnd(.021)),(.082,rnd(.026)),(.096,rnd(.021))],dens=1.6)
box=lambda e0,e1,t:[(e0,-t*.6),(e0+.006,-t),(e1-.006,-t),(e1,-t*.6),(e1,t*.6),(e1-.006,t),(e0+.006,t),(e0,t*.6)]
wt('yoke','steel',[(.092,box(-.030,.034,.016)),(.125,box(-.056,.066,.021)),(.180,box(-.060,.074,.021)),(.215,box(-.050,.060,.016))],dens=1.6)
# resonator crystal drum
c=G(.152,.008,0); rs=[ell(c+th*z,gl,ed,r,r,10) for z,r in((-.034,.016),(-.028,.023),(.028,.023),(.034,.016))]
add('drum','glow',rs,W,cap0=True,cap1=True,flat=True,dens=2)
dia=lambda e0,em,e1,t:[(e0,0),(e0+(em-e0)*.5,-t),(em,-t),(e1,0),(em,t),(e0+(em-e0)*.5,t)]
# long leading prong (cutting edge outwards) and shorter back prong
wt('prongA','blade',[(.20,dia(.012,.036,.058,.0095)),(.32,dia(.013,.036,.066,.0085)),(.62,dia(.013,.034,.062,.0075)),(.95,dia(.013,.030,.054,.0062)),(1.12,dia(.015,.026,.042,.0045)),(1.225,dia(.017,.019,.021,.001))],dens=1.5)
wt('prongB','blade',[(.20,dia(.002,-.020,-.046,.0095)),(.32,dia(.001,-.020,-.050,.0085)),(.60,dia(.001,-.018,-.044,.0072)),(.80,dia(.0,-.014,-.034,.0058)),(.925,dia(-.002,-.004,-.007,.001))],dens=1.5)
for i,l in enumerate((.36,.50)): wt(f'bridge{i}','brass',[(l,box(-.012,.026,.0125)),(l+.028,box(-.008,.022,.0125))],dens=1.5)

# where the sword rides when sheathed (finished-body space, chest at rest), and the clip that holds it
STOW_D=nz(V(.60,.08,-.79)); STOW_G=V(-.20,.160,1.615)-STOW_D*.14; STOW_N=nz(Y-STOW_D*STOW_D[1]); STOW_E=np.cross(STOW_N,STOW_D)
cw={'chest':1}; c=STOW_G+STOW_D*.435-V(0,0,.095); c=V(c[0]/1.085,c[1],c[2]); by=coat(pi,c[2],.006)[1]
slab('clipbase','leather',V(c[0],by+.010,c[2]),STOW_E,STOW_D,Y,.062,.040,.012,cw,dens=1.4)
for sg in(1,-1):
    a=V(c[0],0,c[2])+STOW_E*.074*sg; dp=(c[1]+.018-by)/2
    slab(f'cliparm{sg}','brass',V(a[0],by+dp,a[2]),STOW_E,STOW_D,Y,.007,.020,dp,cw,dens=1.6)

DAXHEAD='''# hachimaki: plain red band across the forehead, knotted behind, two long tails
def bp(az,up,o):
    q=abs((az+180)%360-180); el=np.interp(q,[0,60,120,180],[12,10,2,-6]); r,d=skull(az,el,o); return r+Z*up
rs=[[bp(360*j/24,u,o) for j in range(24)] for u,o in((-.0135,.0085),(-.0125,.0165),(.0,.0185),(.0125,.0165),(.0135,.0085))]
add('hband','band',rs,{'head':1},dens=1.5)
kn=bp(180,0,.026); slab('hknot','band',kn,X,Z,Y,.019,.017,.011,{'head':1},bev=.6,dens=1.6)
BONES['hair_tail']=(kn,kn+V(0,.075,-.15),'head'); BONES['tail2']=(kn+V(0,.075,-.15),kn+V(0,.10,-.33),'hair_tail')
for sx,ln in((1,1.),(-1,.86)):
    pts=[kn+V(.004*sx,.004,-.002),kn+V(.020*sx,.030,-.035*ln),kn+V(.034*sx,.056,-.10*ln),kn+V(.040*sx,.076,-.17*ln),kn+V(.046*sx,.090,-.25*ln),kn+V(.054*sx,.102,-.335*ln)]
    tube(f'htail{sx}','band',pts,[(.009,.004),(.017,.0035),(.021,.003),(.021,.003),(.022,.003),(.024,.002)],[{'head':1},{'hair_tail':1},{'hair_tail':1},{'hair_tail':.5,'tail2':.5},{'tail2':1},{'tail2':1}],n=6,ref=X,cap0=True,cap1=True,dens=1.4)
# spikes: thick wedges that stand off the skull in every direction, longest at the crown
def spike(az,el,az1,el1,R,w,bend=.0):
    #a straight-sided wedge: broad where it leaves the skull, tapering evenly to a point, kinked slightly near the end#
    a,e=radians(az1),radians(el1); r,d=skull(az,el,-.022); tip=SC+V(sin(a)*cos(e),-cos(a)*cos(e)*1.05,sin(e))*R; ax=nz(tip-r); o=nz(Z-ax*ax[2]) if abs(ax[2])<.93 else nz(Y-ax*ax[1]); sd=np.cross(ax,o); L=np.linalg.norm(tip-r); rs=[]
    for t,k in((0,1.),(.36,.78),(.70,.40),(1,.02)):
        c=r+(tip-r)*t+o*bend*L*sin(pi*t); rs.append([c+sd*w*k,c+(sd*.45+o*.75)*w*k,c+(-sd*.45+o*.75)*w*k,c-sd*w*k,c-o*w*.70*k])
    add('spike','hair',rs,{'head':1},cap1=True,dens=1.1)
j=lambda i,m:((i*37+11)%m)/m-.5
# a thick mop swept up and back: tall spikes over the crown, shorter ones fanning from the sides, small ones filling between
L=[(4,50,-10,74,.212,.044),(-30,54,-60,72,.228,.046),(34,54,50,73,.218,.046),(0,78,170,86,.250,.048),(70,56,92,62,.230,.046),(-70,56,-100,63,.236,.046),(120,62,146,64,.246,.048),(-126,62,-150,66,.240,.048),(180,60,180,58,.244,.048)]
for i in range(12): az=30*i+12; q=abs((az+180)%360-180); L.append((az,36,az+(8 if az<180 else -8),56-q*.13+7*j(i,5),.196+.024*q/180+.022*j(i,7),.044))        # shoulder ring, broad enough to overlap
for i in range(13): az=48+22*i; q=abs((az+180)%360-180); L.append((az,24,az+(9 if az<180 else -9),30-q*.17+8*j(i,5),.176+.012*q/180+.020*j(i,7),.038))       # just above the band
for i in range(11): az=100+16*i; q=abs((az+180)%360-180); L.append((az,-8-(q-100)*.13,az+(5 if az<180 else -5),-22-(q-100)*.18+8*j(i,5),.146+.012*j(i,7),.028))   # nape, below the band
for az,el,az1,el1,R,w in L: spike(az,el,az1,el1,R,w,.07)
for az,tip,w in((-20,(-.040,-.122,1.708),.015),(4,(.012,-.134,1.694),.017),(26,(.058,-.112,1.704),.015)): lock(az,48,tip,w,.010,.034,'hair',None,5)
for s in(1,-1): lock(66*s,14,(.088*s,-.026,1.628),.014,.010,.012); lock(80*s,10,(.090*s,.002,1.612),.015,.010,.012)
'''
CASUAL='''
# sleeveless slate vest left open, with the same orange lining as his coat, and a little brass fork on a cord
SWAP.update(coat='vest',lining='vlining',trim='vlining')
zs_=[1.0,1.05,1.12,1.22,1.32,1.39,1.435,1.462]; gp=smooth([(1.0,.62),(1.12,.52),(1.32,.50),(1.435,.66),(1.462,.80)]); gv=[]
for z in zs_:
    o=float(gp(z)); rx,ry,cy=TORSO(z); e=np.interp(z,[1.0,1.12,1.3,1.45],[.046,.036,.027,.020]); pp=2/2.3
    gv.append([V((rx+e)*np.sign(sin(p))*abs(sin(p))**pp,cy-(ry+e)*np.sign(cos(p))*abs(cos(p))**pp,z) for p in np.linspace(o,2*pi-o,19)])
shell('vest',gv,[tw(z) for z in zs_],th=.008,dens=1.2)
SWAP.update(coat='dshirt',lining='dshirt',trim='dshirt')
add('dbelt','dbelt',[trow(z,18,.013) for z in(.990,.992,1.024,1.026)],{'hips':.9,'spine':.1},dens=1.2)
cd=lambda q:V(.074*sin(q*pi/2),TORSO(1.468-.105*(1-abs(q))**1.2)[2]-(TORSO(1.468-.105*(1-abs(q))**1.2)[1]+.019)*(1 if abs(q)<.8 else .8),1.470-.105*(1-abs(q))**1.2)
tube('cord','dbelt',[cd(q) for q in np.linspace(-1,1,11)],[.0028]*11,{'chest':1},n=4)
c=cd(0)+V(0,-.004,-.014)
for x,h,z in((0,.014,.006),(-.007,.013,-.018),(.007,.013,-.018)): slab(f'pend{x}','brass',c+Z*z,X,Y,Z,.0028,.0028,h,{'chest':1},dens=2)
slab('pendb','brass',c-Z*.006,X,Y,Z,.0095,.003,.003,{'chest':1},dens=2)
'''
MOTHER='''
# long gathered skirt; it follows the thighs lower down so a step or a turn does not poke through
SK=smooth([(0,.128,.094,.006),(.05,.142,.108,.008),(.16,.172,.134,.012),(.35,.196,.160,.014),(.7,.226,.196,.016),(1,.250,.222,.018)]); rs=[];ws=[]
for v in(0,.03,.08,.16,.28,.42,.58,.76,.92,1.0):
    rx,ry,cy=SK(v); z=1.050-.925*v; row=[];wr=[]
    for q in range(36):
        t=2*pi*q/36; k=1+.055*v**.7*sin(q*pi/2+.6*sin(q*.9)); x,y=sin(t)*rx*k,cy-cos(t)*ry*k; row.append(V(x,y,z+(.010*sin(q*1.7) if v==1 else 0)))
        f=np.clip((v-.10)/.5,0,1)*.62; a_=np.clip(.5+x/.16,0,1); wr.append({k_:w_ for k_,w_ in {'hips':1-f,'thigh.L':f*a_,'thigh.R':f*(1-a_)}.items() if w_>1e-3})
    rs.append(row);ws.append(wr)
add('mskirt','mskirt',rs[::-1],ws[::-1],dens=.9)
add('mhem','mhem',[[V(q[0]*k,.018+(q[1]-.018)*k,z) for q in rs[-1]] for k,z in((.93,.16),(.955,.105),(.99,.120))],[ws[-1]]*3,flip=False,dens=.6)
# apron: skirt panel, bib, waistband and a bow behind
def apt(a,v,o=.010): rx,ry,cy=SK(v); return V(sin(a)*(rx*1.045+o),cy-cos(a)*(ry*1.045+o),1.050-.925*v)
g_=[[apt(a*np.interp(v,[0,.5,1],[.95,1.05,1.0]),v,.012+.004*sin(a*9)) for a in np.linspace(-1.0,1.0,13)] for v in(.62,.60,.45,.30,.18,.08,.0)]
def skw(q): v=(1.050-q[2])/.925; f=np.clip((v-.10)/.5,0,1)*.62; a_=np.clip(.5+q[0]/.16,0,1); return {k_:w_ for k_,w_ in {'hips':1-f,'thigh.L':f*a_,'thigh.R':f*(1-a_)}.items() if w_>1e-3}
add('apron','apron',g_,[[skw(q) for q in r_] for r_ in g_],closed=False,flip=False,dens=1.1)
rs=[]
for z,w_ in((1.045,.098),(1.10,.094),(1.18,.090),(1.26,.088),(1.335,.082),(1.345,.078)):
    row=[]
    for q in np.linspace(-1,1,9):
        x=q*w_; rx,ry,cy=TORSO(z); y=cy-(ry+.004)*max(1-abs(x/(rx+.004))**2.3,0)**(1/2.3); row.append(bust(V(x,y,z))+V(0,-.012,0))
    rs.append(row)
add('bib','apron',rs,[tw(z) for z in(1.045,1.10,1.18,1.26,1.335,1.345)],closed=False,flip=False,dens=1.2)
for s in(1,-1):
    P_=[]
    for q in np.linspace(0,1,8):
        z=np.interp(q,[0,.45,.6,1],[1.335,1.462,1.462,1.10]); x=s*np.interp(q,[0,.45,.6,1],[.072,.088,.088,.020]); rx,ry,cy=TORSO(z); d=(ry+.014)*max(1-abs(x/(rx+.02))**2.3,0)**(1/2.3); P_.append(V(x,(cy-d if q<.45 else cy+d if q>.6 else cy),z+(.018 if .4<q<.65 else 0))+(V(0,-.030,0)*np.exp(-((z-1.292)/.05)**2) if q<.4 else 0))
    tube(f'mstrap{s}','apron',P_,[(.013,.0035)]*8,[tw(p[2]) for p in P_],n=4,ref=X,dens=1.2)
add('mband','apron',[[V(sin(t)*(.131+o),.006-cos(t)*(.097+o),z) for t in np.linspace(0,2*pi,24,endpoint=False)] for z,o in((1.024,.012),(1.030,.018),(1.062,.014),(1.066,.004))],{'hips':.7,'spine':.3},flip=False,dens=1.2)
kn=V(0,.124,1.045); slab('mknot','apron',kn,X,Z,Y,.014,.014,.009,{'hips':1},bev=.6)
for s in(1,-1):
    tube(f'mbow{s}','apron',[kn,kn+V(.035*s,.014,.026),kn+V(.070*s,.012,.018),kn+V(.066*s,.010,-.014),kn+V(.030*s,.012,-.014),kn],[(.007,.004),(.016,.004),(.018,.004),(.018,.004),(.014,.004),(.006,.004)],{'hips':1},n=5,ref=Y,dens=1.2)
    tube(f'mtail{s}','apron',[kn,kn+V(.018*s,.022,-.07),kn+V(.034*s,.040,-.17),kn+V(.040*s,.052,-.27)],[(.007,.003),(.013,.003),(.015,.003),(.017,.002)],{'hips':1},n=5,ref=X,cap1=True,dens=1.2)
# hair: parted in the middle, drawn back over the ears into a low bun, two loose strands at the temples
for s in(1,-1):
    for k,(a0,e0,a1,e1,o,w) in enumerate(((3,72,72,14,.024,.030),(3,60,66,22,.020,.026),(5,84,104,20,.028,.032),(8,88,138,14,.030,.034),(30,50,92,2,.020,.026),(62,40,128,-10,.020,.028),(92,44,150,-14,.022,.030),(130,50,164,-20,.024,.032),(168,60,176,-22,.024,.030))): hug(a0*s,e0,a1*s,e1,o,w,.026,'pale' if k==1 and s>0 else 'hair')
    # one loose strand in front of each ear, laid along the outside of the face so no part of it can sink into the skin
    P_=[]
    for a_,t_,o_ in((74,.90,.004),(70,.80,.009),(68,.68,.011),(69,.55,.012),(72,.42,.013),(76,.30,.015),(80,.19,.019)):
        q=headpt(a_,t_); n_=nz(V(q[0]*1.6,q[1]-.01,0)); q=q+n_*o_; P_.append(V(q[0]*s,q[1],q[2]))
    tube(f'mstrand{s}','hair',P_,[(.013,.005),(.014,.006),(.0125,.006),(.011,.0055),(.009,.005),(.006,.004),(.0008,.0008)],{'head':1},n=6,ref=Y,cap1=True,dens=1.3)
bn=V(0,.128,1.602); rs=[]
for z,r_ in((-.046,.012),(-.038,.034),(-.018,.052),(.008,.056),(.030,.044),(.044,.022),(.048,.006)): rs.append([bn+V(cos(t)*r_*(1+.06*sin(5*t+z*90)),z*.95+0*t,sin(t)*r_*.92*(1+.06*sin(5*t+z*90)))[[0,1,2]] for t in np.linspace(0,2*pi,14,endpoint=False)])
add('bun','hair',rs,{'head':1},cap0=True,cap1=True,dens=1.4)
tube('mpin','brass',[bn+V(-.085,.030,.050),bn+V(.085,.030,-.040)],[.0035,.0035],{'head':1},n=5,cap0=True,cap1=True); slab('mpinb','glow2',bn+V(-.090,.030,.053),X,Y,Z,.009,.009,.009,{'head':1},bev=.3)
'''
def flow(az,mid,tip,w_,mat='hair',o=.014,part=-10,top=78):
    # one section of hair: from the parting over the crown, down the skull, then hanging free to its tip
    d=V(sin(radians(az)),-cos(radians(az)),0); P_=[skull(part+(az-part)*k_,e_,o_)[0] for k_,e_,o_ in((.45,top+6,o*.5),(.72,top-10,o*.95),(.92,(top+mid)/2-4,o),(1,mid,o))]; e_=P_[-1]; tip=np.asarray(tip,float); P_+=[e_*(1-q)+tip*q+d*.012*sin(pi*q)-Z*.012*sin(pi*q) for q in(.30,.60,.85,1)]
    tube('lock',mat,P_,[(.004,w_*.5),(.009,w_*.95),(.011,w_*1.1),(.012,w_*1.12),(.0115,w_*1.08),(.010,w_*.92),(.007,w_*.58),(.0012,.002)],{'fringe' if MAG else 'head':1},n=8,ref=d+Z*.25,cap0=True,cap1=True,dens=1.2)
CAP=lambda P_,name,mat,**k:add(name,mat,[[V(cos(t)*r_,cy_+sin(t)*r_*1.16,z_+.030*(sin(t)*-1)*tl) for t in np.linspace(0,2*pi,20,endpoint=False)] for r_,z_,cy_,tl in P_],{'head':1},**k)
KIDHEAD='''
for i,(az,tx,tz,w_) in enumerate(((-52,-.074,1.668,.020),(-36,-.058,1.690,.019),(-20,-.034,1.700,.019),(-4,-.010,1.690,.019),(12,.016,1.704,.018),(28,.042,1.692,.019),(46,.070,1.676,.020))): flow(az,52,(tx*1.04,-.116+7.0*tx*tx,tz),w_,'hair',.016+.006*(i%2))
for s in(1,-1):
    for i,(az,x_,y_,z_) in enumerate(((66,.092,-.030,1.640),(84,.098,.000,1.622),(104,.096,.034,1.612),(126,.082,.070,1.604),(148,.056,.096,1.600),(168,.024,.110,1.598))): flow(az*s,30,(x_*s,y_,z_),.026,'hair',.018+.008*(i%2),part=-10 if s>0 else 10)
for az,x_,y_,z_ in((150,.030,.060,1.835),(-140,-.036,.050,1.828),(40,.030,-.030,1.838),(-20,-.020,-.040,1.832)): lock(az,80,(x_,y_,z_),.016,.010,.012)
tube('kerch','band',[V(sin(t)*.076,.016-cos(t)*.070,1.474+.008*cos(t)) for t in np.linspace(0,2*pi,21)],[.015]*21,{'chest':.6,'neck':.4},n=7,ref=Z,dens=1.2)
for q in(-1,1): tube(f'kertail{q}','band',[V(0,-.064,1.468),V(.012*q,-.084,1.445),V(.026*q,-.100,1.405)],[(.008,.005),(.015,.005),(.010,.003)],{'chest':1},n=5,ref=X,cap1=True,dens=1.2)
for q in(-1,1):       # braces
    P_=[]
    for u in np.linspace(0,1,12):
        z=np.interp(u,[0,.45,.58,1],[1.03,1.455,1.455,1.03]); x=q*np.interp(u,[0,.45,.58,1],[.066,.086,.086,.040]); rx,ry,cy=TORSO(z); d=(ry+.030)*max(1-abs(x/(rx+.03))**2.3,0)**(1/2.3); P_.append(V(x,(cy-d if u<.5 else cy+d),z+(.004 if .4<u<.63 else 0)))
    tube(f'brace{q}','dbelt',P_,[(.0125,.0035)]*12,[tw(p_[2]) for p_ in P_],n=4,ref=X,dens=1.2)
'''
ELDHEAD='''
for s in(1,-1):
    for i,(az,x_,y_,z_) in enumerate(((74,.094,-.014,1.606),(90,.098,.010,1.592),(108,.094,.040,1.580),(128,.078,.074,1.572),(148,.054,.096,1.566),(168,.022,.108,1.562))): flow(az*s,18,(x_*s,y_,z_),.026,'hair',.014+.007*(i%2),part=-10 if s>0 else 10,top=50)
CAP(((.086,1.700,.004,.3),(.104,1.706,.004,.3),(.112,1.738,.006,.3),(.100,1.776,.010,.3),(.060,1.796,.012,.3)),'capb','vest',cap1=True,dens=1.2)
add('capp','vest',[[V(sin(a_)*r_,-.004-cos(a_)*r_*1.16,z_) for a_ in np.linspace(-1.0,1.0,13)] for r_,z_ in((.098,1.690),(.128,1.676),(.134,1.678),(.100,1.700))],{'head':1},closed=False,flip=False,dens=1.2)
def beard(x,y,z,tx,ty,tz,w_): a_=V(x,y,z); b_=V(tx,ty,tz); tube('lock','hair',[a_+(b_-a_)*q+V(0,-.012*sin(pi*q),0) for q in(0,.3,.65,1)],[(.005,w_*.8),(.010,w_),(.009,w_*.8),(.001,.002)],{'head':1},n=7,ref=-Y,cap0=True,cap1=True,dens=1.4)
for q in(1,-1):
    for x,y,z,tx,ty,tz,w_ in((.010,-.079,1.566,.006,-.098,1.462,.016),(.030,-.071,1.570,.024,-.092,1.474,.017),(.048,-.050,1.584,.044,-.070,1.500,.017),(.060,-.026,1.606,.060,-.042,1.530,.016)): beard(x*q,y,z,tx*q,ty,tz,w_)
    tube(f'lock','hair',[V(.002*q,-.098,1.6035),V(.014*q,-.097,1.602),V(.028*q,-.088,1.592),V(.036*q,-.080,1.576)],[(.005,.006),(.006,.0065),(.005,.006),(.001,.001)],{'head':1},n=6,ref=Z,cap0=True,cap1=True,dens=1.5)
'''
VENHEAD='''
for s in(1,-1):
    for i,(az,x_,y_,z_) in enumerate(((58,.086,-.044,1.650),(74,.092,-.016,1.624),(92,.095,.012,1.608),(110,.090,.044,1.596),(130,.074,.078,1.588),(150,.050,.098,1.584),(170,.020,.108,1.580))): flow(az*s,24,(x_*s,y_,z_),.025,'hair',.012+.005*(i%2),part=-10 if s>0 else 10,top=56)
CAP(((.100,1.700,.004,.15),(.190,1.690,.004,.5),(.194,1.695,.004,.5),(.112,1.712,.004,.15)),'hatbrim','apron',flip=False,dens=1.0); CAP(((.113,1.704,.004,.15),(.114,1.734,.004,.15)),'hatband','band',flip=False,dens=1.2); CAP(((.112,1.728,.004,.15),(.106,1.790,.006,.1),(.078,1.818,.006,.0),(.03,1.824,.006,0)),'hattop','apron',cap1=True,dens=1.1)
for q in(1,-1): tube(f'lock','hair',[V(.001*q,-.0985,1.603),V(.015*q,-.099,1.603),V(.032*q,-.088,1.600),V(.044*q,-.076,1.610)],[(.006,.007),(.007,.008),(.006,.006),(.001,.001)],{'head':1},n=6,ref=Z,cap0=True,cap1=True,dens=1.5)
g_=[]          # apron over the shirt
for z,w_ in((.70,.150),(.72,.152),(.80,.150),(.90,.146),(1.00,.138),(1.03,.132),(1.10,.104),(1.20,.096),(1.30,.088),(1.36,.080)):
    rx,ry,cy=TORSO(max(z,.95)); g_.append([V(q*w_,cy-(ry+(.040 if z>1.0 else .036))*max(1-abs(q*w_/(rx+.036))**2.3,.02)**(1/2.3)-.006*np.clip((1-z)/.3,0,1),z) for q in np.linspace(-1,1,11)])
add('apron','apron',g_,[({'hips':.6,'thigh.L':.2,'thigh.R':.2} if z<.95 else tw(z)) for z in(.70,.72,.80,.90,1.0,1.03,1.10,1.20,1.30,1.36)],closed=False,flip=False,dens=1.1)
add('mband','apron',[trow(z,20,o_) for z,o_ in((1.000,.036),(1.006,.042),(1.034,.042),(1.040,.030))],{'hips':.7,'spine':.3},flip=False,dens=1.2)
'''
GALHEAD='''
for z0_,o_ in((1.030,.014),(1.052,.018)): tube(f'mcord{o_}','sash',[V(sin(t)*(.131+o_),.006-cos(t)*(.097+o_),z0_) for t in np.linspace(0,2*pi,25)],[(.007,.013)]*25,{'hips':.7,'spine':.3},n=6,ref=Z,dens=1.2)
for i,(az,tx,tz,w_) in enumerate(((-58,-.080,1.628,.020),(-44,-.066,1.664,.019),(-28,-.044,1.692,.019),(-10,-.014,1.706,.018),(30,.050,1.690,.020),(46,.070,1.660,.019),(60,.082,1.624,.020))): flow(az,50,(tx*1.03,-.112+6.0*tx*tx,tz),w_,'hair',.013+.005*(i%2),part=12)
for s in(1,-1):
    for i,(az,x_,y_,z_) in enumerate(((74,.092,-.030,1.520),(90,.098,.000,1.500),(108,.094,.034,1.490),(128,.080,.068,1.480),(148,.054,.096,1.474),(168,.022,.110,1.470))): flow(az*s,16,(x_*s,y_,z_),.027,'hair',.016+.006*(i%2),part=12)
flow(180,16,(0,.114,1.468),.028,'hair',.022)
'''
MAGE='''
# black robe to the ankles, wide sleeves, a deep hood. Three helper bones let the game take the hood down:
# hood (up, over the head) / cowl (down, lying on the shoulders) / shade (the shadow over her face) / fringe (her hair, tucked in while the hood is up)
SK=smooth([(0,.132,.098,.006),(.05,.142,.110,.008),(.16,.166,.132,.012),(.35,.188,.156,.014),(.7,.222,.194,.016),(1,.262,.234,.018)]); rs=[];ws=[]
for v in(0,.03,.08,.16,.28,.42,.58,.76,.92,1.0):
    rx,ry,cy=SK(v); z=1.050-.975*v; row=[];wr=[]
    for q in range(36):
        t=2*pi*q/36; k=1+.06*v**.7*sin(q*pi/2+.6*sin(q*.9)); x,y=sin(t)*rx*k,cy-cos(t)*ry*k; row.append(V(x,y,z+(.010*sin(q*1.7) if v==1 else 0)))
        f=np.clip((v-.10)/.5,0,1)*.62; a_=np.clip(.5+x/.16,0,1); wr.append({k_:w_ for k_,w_ in {'hips':1-f,'thigh.L':f*a_,'thigh.R':f*(1-a_)}.items() if w_>1e-3})
    rs.append(row);ws.append(wr)
add('mskirt','mskirt',rs[::-1],ws[::-1],dens=.9)
add('mhem','mhem',[[V(q[0]*k,.018+(q[1]-.018)*k,z) for q in rs[-1]] for k,z in((.93,.115),(.955,.060),(.99,.072))],[ws[-1]]*3,flip=False,dens=.6)
for z0_,o_ in((1.040,.012),(1.062,.016)): tube(f'mcord{o_}','sash',[V(sin(t)*(.131+o_),.006-cos(t)*(.097+o_),z0_+.004*sin(3*t)) for t in np.linspace(0,2*pi,25)],[.0085]*25,{'hips':.7,'spine':.3},n=6,ref=Z,dens=1.2)
for q in(-1,1): tube(f'mtassel{q}','sash',[V(.030+q*.012,-.112,1.045),V(.032+q*.018,-.124,.96),V(.032+q*.022,-.134,.86),V(.032+q*.022,-.140,.80)],[.007,.006,.006,.012],{'hips':.7,'thigh.L':.3},n=6,ref=X,cap1=True,dens=1.2)
for s,n in((1,'L'),(-1,'R')):
    a,b,c=side(SH,s),side(EL,s),side(WR,s); k=.523; P=lambda t:a+(b-a)*(t/k) if t<=k else b+(c-b)*((t-k)/(1-k)); inn=side(V(.108,.014,1.428),s)
    aw=lerpw((-.2,{'chest':.8,f'shoulder.{n}':.2}),(0,{'chest':.15,f'shoulder.{n}':.35,f'upperarm.{n}':.5}),(.12,{f'upperarm.{n}':1}),(.44,{f'upperarm.{n}':1}),(.523,{f'upperarm.{n}':.5,f'forearm.{n}':.5}),(.6,{f'forearm.{n}':1}),(1,{f'forearm.{n}':1}))
    ts=[0,.08,.20,.34,.46,.523,.60,.72,.84,.93,.985,.96,.86,.74]; rr=[.050,.053,.053,.052,.053,.055,.058,.066,.076,.085,.090,.080,.066,.050]
    tube('msleeve.'+n,'dshirt',[inn]+[P(t)+V(0,0,-.0) for t in ts],[(.036,.034)]+[(r_*1.08,r_*.94) for r_ in rr],[aw(-.2)]+[aw(t) for t in ts],n=14,dens=1.1)
    tube('mcuff.'+n,'sash',[P(.950),P(.955),P(.985),P(.990)],[(.092,.080),(.0965,.084),(.0995,.087),(.094,.082)],{f'forearm.{n}':1},n=14,dens=1.2)
# hood up: an arch swept from the rim in front to the back of the head, its lower ends running down to the collar
g=[];HU=((-.140,.086,.112,1.672),(-.118,.101,.130,1.672),(-.070,.113,.142,1.670),(-.010,.119,.146,1.668),(.050,.118,.142,1.664),(.100,.104,.128,1.655),(.138,.078,.102,1.640),(.158,.044,.066,1.625))
for j,(y,wx,hz,zc) in enumerate(HU):
    row=[]
    for q in np.linspace(-1,1,21):
        u=abs(q); sg=1 if q>0 else -1
        if u<=.62: t=u/.62*pi/2; p_=V(sin(t)*wx*sg,y+.012*(1-cos(t)),zc+cos(t)*hz)
        else:
            e=(u-.62)/.38; bot=np.interp(j,[0,2,4,7],[.046,.088,.098,.040]); p_=V((wx+(bot-wx)*e**1.3)*sg,y+(np.interp(j,[0,3,5,7],[-.086,.016,.090,.118])-y)*e*.9,zc+(1.468-zc)*e)
        row.append(p_)
    g.append(row)
shell('mhood',g,[{'hood':1}]*8,th=.009,dens=1.0)
add('mhoodb','dshirt',[g[-1],[V(0,.166,q[2]*.55+1.60*.45) for q in g[-1]]],{'hood':1},closed=False,flip=False,dens=.8)
tube('mrim','sash',[p_+V(0,-.004,0) for p_ in g[0]],[.0062]*21,{'hood':1},n=6,ref=Y,dens=1.1)
# the shadow the hood throws over her eyes
add('mshade','shade',[[V(sin(radians(a_))*rx_,cy_-cos(radians(a_))*ry_,z_) for a_ in np.linspace(-128,128,37)] for z_,rx_,ry_,cy_ in((1.462,.060,.068,.020),(1.500,.054,.056,.022),(1.535,.053,.058,.014),(1.543,.052,.075,.002))]+[[headpt(a_,t_)+nz(V(sin(radians(a_)),-cos(radians(a_)),0))*o_ for a_ in np.linspace(-128,128,37)] for t_,o_ in((.02,.007),(.06,.006),(.11,.0055),(.155,.0055),(.19,.0055),(.225,.0055),(.262,.0055),(.29,.0055),(.325,.005),(.375,.005),(.42,.005),(.48,.0055),(.53,.0055),(.585,.0055),(.66,.006),(.75,.006),(.84,.006),(.93,.006),(.985,.006))],{'shade':1},closed=False,flip=False,dens=.5)
# hood down: soft roll round the neck, the empty bag behind
R_=[V(sin(t)*np.interp(abs(t),[.35,1.6,pi],[.066,.104,.090]),.018-cos(t)*np.interp(abs(t),[.35,1.6,pi],[.092,.080,.098]),np.interp(abs(t),[.35,1.6,2.4,pi],[1.440,1.476,1.488,1.492])) for t in np.linspace(-pi,pi,33)[:-1] if abs(t)>=.33]
for s in(1,-1):
    q_=[p_ for p_ in R_ if p_[0]*s>=-1e-6]; q_=sorted(q_,key=lambda p_:p_[1]); tube(f'mcowl{s}','dshirt',q_,[(np.interp(i,[0,4,len(q_)-1],[.012,.022,.034]),np.interp(i,[0,4,len(q_)-1],[.010,.019,.026])) for i in range(len(q_))],{'cowl':1},n=9,ref=Z,cap0=True,cap1=True,dens=1.1)
rs=[]
for v,w_,d_,z_ in((0,.070,.012,1.508),(.15,.098,.026,1.490),(.4,.104,.036,1.440),(.7,.080,.034,1.375),(.9,.045,.024,1.325),(1,.014,.010,1.305)):
    rs.append([V(sin(t)*w_,.112+.018*v-cos(t)*d_,z_-.012*(cos(t)>0)) for t in np.linspace(0,2*pi,16,endpoint=False)])
add('mbag','dshirt',rs[::-1],{'cowl':1},cap0=True,cap1=True,dens=1.0)
c=V(0,-.082,1.452); slab('mclasp','brass',c,X,Z,-Y,.020,.012,.005,{'chest':1},dens=2); slab('mgem','glow2',c+V(0,-.007,0),X,Z,-Y,.007,.007,.004,{'chest':1},bev=.4,dens=2)
# hair: soft bangs and a long bob, longest in front
FR='fringe'; hl=lambda *a_,**k_:lock(*a_,**k_)
_add=add
def add(name,mat,rings,wts,**k_): _add(name,mat,rings,{'fringe':1} if name=='lock' else wts,**k_)
for i,(az,tx,tz,w_) in enumerate(((-50,-.070,1.630,.019),(-36,-.055,1.643,.018),(-22,-.036,1.651,.018),(-9,-.016,1.646,.017),(5,.006,1.654,.017),(18,.027,1.648,.018),(32,.047,1.649,.018),(47,.067,1.632,.019))): flow(az,50,(tx,-.112+7.0*tx*tx,tz+.024+.010*(i in(2,5))),w_,'pale' if i==3 else 'hair',.012 if i%2 else .017)
for s in(1,-1):
    for i,(az,x_,y_,z_,w_) in enumerate(((62,.086,-.060,1.492,.019),(76,.097,-.034,1.476,.023),(92,.102,-.004,1.494,.025),(108,.098,.028,1.506,.026),(126,.084,.060,1.510,.027),(146,.060,.088,1.512,.028),(166,.028,.106,1.510,.028))): flow(az*s,16,(x_*s,y_,z_),w_,'pale' if i==0 and s>0 else 'hair',.016 if i%2 else .021,part=-10 if s>0 else 10)
flow(180,16,(0,.112,1.508),.028,'hair',.024)
add=_add
'''
# ---------- shirt, slacks and shoes, worn by Dax, by the hero at home and (part of it) by his mother --------------
if ALT and not KNI:
    OPEN[0]=True
    zs=[1.012,1.035,1.08,1.15,1.24,1.32,1.39,1.44,1.468]; of=[.008,.022,.025,.018,.014,.013,.012,.011,.006]
    if MOM:
        of=[-.012,-.010,-.012,-.010,-.002,.002,.0,.0,.0]; bust=lambda q:q+V(0,-.034*np.exp(-((q[2]-1.292)/.052)**2)*np.exp(-((abs(q[0])-.066)/.052)**2)*(q[1]<.01),0)
        add('dshirt','dshirt',[[bust(q) for q in trow(z,22,o)] for z,o in zip(zs,of)],[tw(z) for z in zs],dens=1.3)
    else: add('dshirt','dshirt',[trow(z,18,o) for z,o in zip(zs,of)],[tw(z) for z in zs],dens=1.3)
    rs=[]
    if CAS: add('neckband','dshirt',[ell(V(0,.017,z),-Y,X,a,b,16) for z,b,a in((1.455,.100,.078),(1.482,.082,.070),(1.490,.080,.068),(1.484,.070,.060))],{'chest':1},dens=1.6)
    for k,(z,rx,ry) in enumerate(() if CAS else ((1.448,.098,.074),(1.500,.076,.066),(1.508,.082,.072),(1.466,.112,.090))):   # stand, then folded over
        rs.append([V(sin(p)*rx,.016-cos(p)*ry-(.010 if k==3 and min(p,2*pi-p)<.75 else 0),z-(.030 if k==3 else .010)*np.clip(1.25-min(p,2*pi-p),0,1)) for p in np.linspace(.42,2*pi-.42,15)])
    if not CAS: shell('dcollar',rs,[{'chest':1},{'chest':.8,'neck':.2},{'chest':.8,'neck':.2},{'chest':1}],th=.005,dens=1.4)
    add('dbelt','dbelt',[trow(z,18,.013) for z in(.990,.992,1.024,1.026)],{'hips':.9,'spine':.1},dens=1.2) if DAX else 0
    c=V(0,TORSO(1.008)[2]-TORSO(1.008)[1]-.014,1.008); 0 if MOM else slab('dbuck','brass',c,X,Z,-Y,.022,.019,.004,{'hips':.9,'spine':.1},dens=2)
    R0=smooth([(-.10,.060,.058),(-.05,.080,.078),(0,.091,.093),(.1,.093,.094),(.25,.084,.084),(.4,.074,.075),(.5,.070,.071),(.62,.069,.067),(.78,.066,.063),(.9,.066,.062),(1,.071,.064)])
    for s,n in((1,'L'),(-1,'R')):
        a,b,c=side(HIP+V(0,0,-.005),s),side(KN,s),side(V(.108,.018,.072),s); k=.5
        lw=lerpw((-.10,{'hips':1}),(0,{'hips':.5,f'thigh.{n}':.5}),(.12,{f'thigh.{n}':1}),(.44,{f'thigh.{n}':1}),(.5,{f'thigh.{n}':.5,f'shin.{n}':.5}),(.56,{f'shin.{n}':1}),(1,{f'shin.{n}':1}))
        ts=[-.10,-.05,0,.06,.12,.24,.36,.45,.5,.55,.66,.80,.92,1.0]
        if not MOM and not KING: tube('dleg.'+n,'dpants',[a+(b-a)*(t/k) if t<=k else b+(c-b)*((t-k)/(1-k)) for t in ts],[R0(t) for t in ts],[lw(t) for t in ts],n=12,p=2.2,dens=1.0)
        if CAS: tube('dhem.'+n,'dpants',[side(V(.108,.018,z),s) for z in(.118,.112,.168,.174)],[(.066,.060),(.075,.068),(.072,.066),(.064,.058)],{f'shin.{n}':1},n=12,p=2.2,dens=1.2)
        # dress shoe: low vamp, slim waist, long almond toe, stacked heel
        rs=[];ws=[]
        for y,w,h,dx in((.083,.024,.074,0),(.072,.038,.086,0),(.030,.042,.100,0),(-.030,.044,.088,.002),(-.085,.050,.068,.006),(-.128,.049,.058,.007),(-.160,.037,.048,.005),(-.176,.018,.034,.003)) if CAS else ((.083,.020,.066,0),(.072,.034,.078,0),(.030,.038,.094,0),(-.030,.039,.084,.002),(-.085,.045,.060,.006),(-.135,.043,.046,.007),(-.180,.031,.036,.005),(-.203,.014,.026,.003)):
            prof=[(-1,0),(-1.05,.22),(-.92,.58),(-.46,.94),(0,1.03),(.46,.94),(.92,.58),(1.05,.22),(1,0),(0,0)]; lift=.013 if y>.0 else .003
            rs.append([side(V(.108+dx+w*q,y,lift+(h-lift)*r+(.005 if y<-.17 else 0)),s) for q,r in prof]); ws.append({f'toe.{n}':1} if y<-.12 else {f'toe.{n}':.4,f'foot.{n}':.6} if y<-.08 else {f'foot.{n}':1})
        add('dshoe.'+n,'dshoe',rs,ws,cap0=True,cap1=True,dens=1.5)
        slab('dheel.'+n,'dshoe',side(V(.108,.050,.010),s),X,Y,Z,.034,.034,.010,{f'foot.{n}':1},bev=.96)
        tube('dsock.'+n,'dpants',[side(V(.108,.026,z),s) for z in(.06,.15)],[.042,.044],[{f'foot.{n}':.6,f'shin.{n}':.4},{f'shin.{n}':1}],n=8)
        # short sleeve rolled above the elbow, bare forearm
        slim=.84 if MOM else 1; tube=(lambda *a_,_t=TUBE,**k_:_t(*a_[:3],[q*slim if np.isscalar(q) else (q[0]*slim,q[1]*slim) for q in a_[3]],*a_[4:],**k_)) if MOM else TUBE
        a,b,c=side(SH,s),side(EL,s),side(WR,s); inn=side(V(.108,.014,1.428),s); k=.523; P=lambda t:a+(b-a)*(t/k) if t<=k else b+(c-b)*((t-k)/(1-k))
        aw=lerpw((-.2,{'chest':.8,f'shoulder.{n}':.2}),(0,{'chest':.15,f'shoulder.{n}':.35,f'upperarm.{n}':.5}),(.12,{f'upperarm.{n}':1}),(.44,{f'upperarm.{n}':1}),(.523,{f'upperarm.{n}':.5,f'forearm.{n}':.5}),(.6,{f'forearm.{n}':1}),(1,{f'forearm.{n}':1}))
        ts=[0,.08,.18,.28,.38]; tube('dsleeve.'+n,'dshirt',[inn]+[P(t) for t in ts],[(.040,.036),(.052,.052),(.059,.058),(.060,.057),(.058,.054),(.057,.053)],[aw(-.2)]+[aw(t) for t in ts],n=10,dens=1.2)
        tube('dcuff.'+n,'dshirt',[P(.36),P(.355),P(.425),P(.43)],[(.054,.050),(.065,.061),(.063,.059),(.050,.046)],{f'upperarm.{n}':1},n=10,dens=1.2)
        ts=[.34,.42,.48,.523,.57,.64,.74,.86,.96,1.03]; tube('darm.'+n,'skin',[P(t) for t in ts],[(.049,.046),(.046,.043),(.042,.040),(.041,.039),(.044,.042),(.047,.043),(.043,.039),(.035,.031),(.031,.026),(.031,.024)],[aw(t) for t in ts],n=9,dens=1.2)
    tube=TUBE
    if DAX: exec(DAXHEAD)
    if CAS: exec(CASUAL)
    if MOM: exec(MAGE if MAG else MOTHER.split('# apron:')[0]+GALHEAD if GAL else MOTHER)
    if KING: exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sculpt_castle.py')).read())
    if KID or ELD or VEN: exec(KIDHEAD if KID else ELDHEAD if ELD else VENHEAD)
    OPEN[0]=False
if KNI or MAG: OPEN[0]=True; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sculpt_castle.py')).read()); OPEN[0]=False
# ---------- proportions ---------------------------------------------------------
# Long legs, compact torso, broad shoulders, small low-set head. Each vertex and joint is moved
# by its bones; M.v keeps the drawing-board pose that the texture is painted in.
SHD=.054 if MOM or KID else .076      # how far the shoulders sit below the base of the neck
_ss=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
LIFT=.095; HEAD=1.0 if DAX else 1.20 if KID else .94; NECK=.040 if DAX else .034
ARMS=('shoulder','upperarm','forearm','hand','fingers','fmid','ftip','fend','thumb','weapon')
WIDE,ARMX=(-.095,-.026) if MOM else (-.13,-.032) if KID else (-.06,-.020) if ELD else (-.015,-.010) if DAX else (-.03,-.014)
SLIM=.86 if MOM or DAX else .80 if KID else .82      # arm thickness
_AX={n:(np.array(BONES[n][0],float),np.array(BONES[n][1],float)) for q in'LR' for n in(f'upperarm.{q}',f'forearm.{q}')}
def remap(p,bone):
    if bone in _AX: a_,b_=_AX[bone]; u_=(b_-a_)/np.linalg.norm(b_-a_); c_=a_+u_*np.dot(np.asarray(p,float)-a_,u_); p=c_+(np.asarray(p,float)-c_)*SLIM
    x,y,z=p; k=bone.split('.')[0]; s=-1 if (bone.endswith('.R') or bone=='weapon') else 1
    if k in ARMS: return V(x+ARMX*s,y,z+LIFT-SHD)
    if k in('head','hair_tail','hair_front','tail2','hood','shade','fringe'): return V(x*HEAD*(1.05 if KID else 1),(y-.014)*HEAD+.004,1.55+(z-1.55)*HEAD*(.90 if KID else 1)+LIFT-NECK)
    if k=='neck': return V(x,y-.005,z+LIFT-NECK*.5)
    if k=='root': return V(x,y,z)
    b=np.clip((z-1.15)/.22,0,1); b=b*b*(3-2*b)*(1-np.clip((z-1.44)/.03,0,1))
    return V(x*(1+WIDE*b),y,np.interp(z,[-1,0,.12,.95,1.05,1.25,3],[-1,0,.12,1.075,1.175,1.25+LIFT,3+LIFT])-SHD*_ss(.045,.175,abs(x))*_ss(1.22,1.42,z))
FINAL=[sum(remap(v,b)*w for b,w in ws.items())/sum(ws.values()) for v,ws in zip(M.v,M.w)]
BONES={n:(remap(h,n),remap(t,n),p) for n,(h,t,p) in BONES.items() if not(ALT and n.startswith('coat'))}
V_=np.array(FINAL); print('height',round(V_[[i for i,w in enumerate(M.w) if 'weapon' not in w]][:,2].max(),3))
print('verts',len(M.v),'faces',len(M.f),'tris',sum(len(f)-2 for f in M.f),'parts',len(M.parts))
