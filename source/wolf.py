"""Ashfang wolf. Sculpted as one solid from blended muscle volumes, reduced to a game mesh, painted lock by lock, rigged and animated.
Faces -Y, Z up, metres. Run: python3 -B source/wolf.py"""
import os,sys,bpy,bmesh,numpy as np
from math import sin,cos,pi,radians
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates,gaussian_filter,distance_transform_edt
from skimage.measure import marching_cubes
from PIL import Image
V=lambda *a:np.array(a,float); X,Y,Z=np.eye(3); nz=lambda v:np.asarray(v,float)/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
S=lambda p,s:V(p[0]*s,p[1],p[2]); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); mix=lambda a,b,t:a+(b-a)*np.asarray(t)[...,None]
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SZ=1024
# ------------------------------------------------------------------ joints
FL=[V(.105,-.24,.80),V(.116,-.15,.505),V(.106,-.225,.20),V(.106,-.245,.058),V(.106,-.335,.030)]
HL=[V(.092,.37,.78),V(.122,.245,.50),V(.097,.50,.285),V(.100,.455,.055),V(.100,.365,.030)]
TL=[V(0,.50,.815),V(0,.62,.72),V(0,.73,.57),V(0,.81,.41),V(0,.86,.26)]
BONES={'root':(V(0,0,0),V(0,-.3,0),None),'pelvis':(V(0,.42,.80),V(0,.20,.80),'root'),'spine':(V(0,.20,.80),V(0,-.05,.80),'pelvis'),'chest':(V(0,-.05,.80),V(0,-.34,.84),'spine'),
 'neck':(V(0,-.34,.84),V(0,-.58,.99),'chest'),'head':(V(0,-.58,.99),V(0,-.98,1.0),'neck'),'jaw':(V(0,-.70,.975),V(0,-.95,.95),'head')}
for s,n in((1,'L'),(-1,'R')):
    BONES[f'ear.{n}']=(S(V(.048,-.64,1.085),s),S(V(.070,-.63,1.19),s),'head')
    for k,J,p in(('f',FL,'chest'),('h',HL,'pelvis')):
        for i,b in enumerate(('up','low','foot','toe')): BONES[f'{k}{b}.{n}']=(S(J[i],s),S(J[i+1],s),f"{k}{('up','low','foot')[i-1]}.{n}" if i else p)
for i in range(4): BONES[f'tail{i}']=(TL[i],TL[i+1],f'tail{i-1}' if i else 'pelvis')
# ------------------------------------------------------------------ sculpt: volumes blended with a smooth union, mirrored through |x|
def el(P,c,r,rx=0):
    q=P-V(*c)
    if rx: a=radians(rx); q=np.stack([q[...,0],q[...,1]*cos(a)+q[...,2]*sin(a),-q[...,1]*sin(a)+q[...,2]*cos(a)],-1)
    r=V(*r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/(k1+1e-9)
def rc(P,a,b,ra,rb,sq=1.):       # tapered capsule; sq<1 flattens it sideways
    a,b=V(*a),V(*b); q=P-a; d=b-a; t=np.clip((q@d)/(d@d),0,1); e=q-t[...,None]*d; e=e*V(1/sq,1,1); return (np.linalg.norm(e,axis=-1)-(ra+(rb-ra)*t))*min(1,sq)
def su(k,*ds):
    o=ds[0]
    for d in ds[1:]: h=np.maximum(k-abs(o-d),0)/k; o=np.minimum(o,d)-h*h*k*.25
    return o
def sub(o,d,k): h=np.maximum(k-abs(o+d),0)/k; return np.maximum(o,-d)+h*h*k*.25
def head(P):
    x,y,z=P[...,0],P[...,1],P[...,2]
    h=su(.030,el(P,(0,-.655,1.024),(.076,.105,.074)),el(P,(.046,-.685,.995),(.045,.068,.050)),rc(P,(.018,-.755,1.003),(.0135,-.945,.988),.041,.0265),rc(P,(0,-.70,1.045),(0,-.965,1.0065),.036,.0165))
    h=su(.030,h,rc(P,(.017,-.792,1.041),(.058,-.738,1.054),.0125,.0125),rc(P,(.050,-.80,1.0),(.066,-.72,.993),.012,.020))       # brow, cheekbone
    h=sub(h,el(P,(.057,-.782,1.033),(.017,.022,.012)),.012)                                                                    # eye socket
    h=su(.010,h,el(P,(.0145,-.955,.983),(.0155,.026,.019)))                                                                     # lip pads
    h=np.maximum(h,(.9745-.010*ss(-.80,-.95,y)-z)*(1.)+(y>-.725)*9*0-1e3*(y>-.735)) if False else sub(h,np.maximum(z-(.973-.006*ss(-.78,-.95,y)),y+.735),.004)
    return h
def jaw(P):
    z,y=P[...,2],P[...,1]; j=su(.020,rc(P,(.034,-.690,.968),(.014,-.925,.953),.022,.0145),rc(P,(0,-.70,.955),(0,-.935,.950),.020,.0125)); return np.maximum(j,z-(.966-.006*ss(-.78,-.95,y)))
def limb_f(P): return su(.030,rc(P,(.080,-.165,.855),(.112,-.325,.640),.052,.074,.8),rc(P,(.112,-.325,.640),(.118,-.150,.515),.074,.050,.8),rc(P,(.116,-.150,.515),(.110,-.205,.320),.050,.0335),rc(P,(.110,-.205,.320),(.106,-.225,.20),.0335,.0265),el(P,(.106,-.226,.198),(.029,.032,.034)),rc(P,(.106,-.225,.20),(.106,-.247,.075),.0255,.026))
def limb_h(P): return su(.030,rc(P,(.080,.390,.745),(.112,.262,.520),.115,.062,.68),rc(P,(.082,.475,.700),(.104,.405,.435),.075,.030,.75),rc(P,(.120,.245,.505),(.100,.475,.310),.056,.027),rc(P,(.104,.405,.435),(.097,.520,.295),.026,.0185),el(P,(.097,.508,.287),(.024,.026,.032)),rc(P,(.097,.500,.280),(.100,.458,.075),.0245,.0245))
def paw(P,y): return su(.012,el(P,(.105,y-.028,.040),(.037,.056,.037)),*[el(P,(.105+dx,y-.080-dy,.023),(.0145,.030,.0225)) for dx,dy in((-.033,-.012),(-.012,.006),(.012,.006),(.033,-.012))])
def trunk(P): return su(.085,el(P,(0,-.185,.690),(.128,.225,.215)),el(P,(0,.020,.725),(.130,.260,.172)),el(P,(0,.235,.752),(.094,.200,.112)),el(P,(0,.400,.785),(.100,.155,.108)),rc(P,(0,-.12,.875),(0,-.30,.865),.052,.070),
    rc(P,(0,-.300,.790),(0,-.590,.985),.150,.086),el(P,(0,-.385,.700),(.095,.105,.135)),el(P,(0,-.480,.850),(.112,.115,.145),-30))
def tail(P): return su(.05,rc(P,(0,.49,.815),(0,.62,.72),.040,.052),rc(P,(0,.62,.72),(0,.73,.57),.052,.072),rc(P,(0,.73,.57),(0,.81,.41),.072,.058),rc(P,(0,.81,.41),(0,.865,.245),.058,.006))
def solid(P):
    Q=np.concatenate([abs(P[...,:1]),P[...,1:]],-1); b=su(.055,trunk(Q),limb_f(Q),limb_h(Q)); b=su(.045,b,tail(Q)); b=su(.022,b,paw(Q,-.247),paw(Q,.458)); b=su(.050,b,head(Q))
    # keep the blend from filling the mouth back in
    x,y,z=Q[...,0],Q[...,1],Q[...,2]; return sub(b,np.maximum.reduce([z-(.973-.006*ss(-.78,-.95,y)),y+.735,.90-z]),.004)
G0=V(-.26,-1.02,-.02); H=.0072; N=np.ceil((V(.26,.93,1.16)-G0)/H).astype(int)
def grid(f):
    o=np.empty(N,np.float32); yy,zz=np.meshgrid(G0[1]+H*np.arange(N[1]),G0[2]+H*np.arange(N[2]),indexing='ij')
    for i in range(N[0]): o[i]=f(np.stack([np.full(yy.shape,G0[0]+H*i),yy,zz],-1))
    return o
def mesh_of(F): v,f,_,_=marching_cubes(F,0.); return G0+v*H,f[:,::-1]
def reduce(v,f,n,keep=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('m'); me.from_pydata(v.tolist(),[],f.tolist()); ob=bpy.data.objects.new('m',me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob
    m=ob.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=2
    if keep is not None:           # thin the body harder than the head and feet
        g=ob.vertex_groups.new(name='k')
        for q in np.unique(np.round(keep,1)): g.add(np.where(np.round(keep,1)==q)[0].tolist(),float(q),'REPLACE')
    m=ob.modifiers.new('d','DECIMATE'); m.ratio=n/len(f); m.use_symmetry=True; m.symmetry_axis='X'
    if keep is not None: m.vertex_group='k'; m.vertex_group_factor=1.; m.invert_vertex_group=True
    e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); return np.array([x.co[:] for x in e.vertices]),np.array([t.vertices[:] for t in e.loop_triangles])
P_,F_,MT,W_=[],[],[],[]        # verts, tris, material per tri, weights per vert
def put_mesh(v,f,mat,w):
    o=len(P_); P_.extend(np.asarray(v,float)); F_.extend((np.asarray(f)+o).tolist()); MT.extend([mat]*len(f)); W_.extend(w if isinstance(w,list) else [w]*len(v))
def seg(p,a,b): d=b-a; t=np.clip(((p-a)@d)/(d@d),0,1); return np.linalg.norm(p-a-t[:,None]*d,axis=1)
RAD={'pelvis':.12,'spine':.135,'chest':.17,'neck':.125,'head':.075}
def skin(v):
    ns=[n for n in BONES if n not in('root','jaw') and n[:3]!='ear']; D=[]
    for n in ns:
        a,b,_=BONES[n]; r=RAD.get(n) or (.062 if n[:4]=='tail' else {'up':.062,'low':.036,'foot':.026,'toe':.034}[n.split('.')[0][1:]]); d=seg(v,a,b)-r
        if n[-2:]=='.L': d=d+np.where(v[:,0]<.012,9,0)
        if n[-2:]=='.R': d=d+np.where(v[:,0]>-.012,9,0)
        if 'up.' in n: d=d+.030*ss(.62,.84,v[:,2])+.02
        if n[:3]in('hup','fup'): d=d+.05*ss(.075,.02,abs(v[:,0]))
        if n[:4]=='tail': d=d+9*(v[:,1]<.46)
        if n=='head': d=d-.05*ss(-.60,-.70,v[:,1])
        D.append(d)
    D=np.array(D).T; D-=D.min(1,keepdims=True); W=np.exp(-D/.020); W[W<.04]=0; W/=W.sum(1,keepdims=True); I=np.argsort(-W,1)[:,:4]; return [{ns[j]:float(W[i,j]) for j in I[i] if W[i,j]>0} for i in range(len(v))]
def loft(rs,mat,w,cap=True):
    n=len(rs[0]); v=np.concatenate(rs); f=[]
    for i in range(len(rs)-1):
        for j in range(n): a,b,c,d=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j; f+=[(a,b,c),(a,c,d)]
    if cap: f+=[((len(rs)-1)*n,(len(rs)-1)*n+j,(len(rs)-1)*n+j+1) for j in range(1,n-1)]
    # face outward
    c=v.mean(0); t=np.array(f); q=v[t]; nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); 
    if (nn*(q.mean(1)-c)).sum()<0: t=t[:,::-1]
    put_mesh(v,t,mat,w)
def cone(mat,a,b,r,w,n=5,flat=1.):
    a,b=V(*a),V(*b); d=nz(b-a); u=nz(np.cross(d,X if abs(d[0])<.8 else Y)); v=np.cross(d,u); m=a+(b-a)*.55+V(0,.12*np.linalg.norm(b-a),0); loft([np.array([c+(u*cos(t)+v*sin(t)*flat)*q for t in np.arange(n)*2*pi/n]) for c,q in((a,r),(m,r*.62),(b,r*.06))],mat,w)
print('sculpting'); FB=grid(solid); hv,hf=mesh_of(FB); keep=np.clip(np.maximum(ss(-.56,-.68,hv[:,1]),.55*ss(.12,.06,hv[:,2])),0,1)*.9
bv,bf=reduce(hv,hf,5600,keep); FJ=grid(lambda P:jaw(np.concatenate([abs(P[...,:1]),P[...,1:]],-1))); jv,jf=reduce(*mesh_of(FJ),420)
put_mesh(bv,bf,0,skin(bv)); put_mesh(jv,jf,1,{'jaw':1})
def lip(y): return .973-.006*float(ss(-.78,-.95,y))
for s in(1,-1):
    n='L' if s>0 else 'R'
    for y,x,l,r in((-.952,.0195,.036,.0062),(-.966,.012,.012,.0036),(-.972,.004,.010,.0034),(-.925,.0235,.012,.0045),(-.900,.026,.013,.005),(-.872,.029,.017,.0062),(-.842,.031,.013,.0055)): cone(2,(x*s,y,lip(y)+.004),(x*s*1.02,y+.001,lip(y)-l),r,{'head':1})
    for y,x,l,r in((-.936,.0145,.027,.0052),(-.944,.005,.009,.0032),(-.910,.019,.010,.004),(-.885,.022,.011,.0045),(-.857,.0255,.013,.0052)): cone(2,(x*s,y,lip(y)-.010),(x*s*1.05,y+.001,lip(y)-.006+l),r,{'jaw':1})
    # eyeball, set under the brow and looking forward
    c=V(.0465*s,-.7735,1.0310); o=nz(V(.70*s,-.71,.0)); u=nz(np.cross(o,Z)); w=np.cross(u,o); w=w if w[2]>0 else -w; rs=[]
    for a in(80,55,30,10): rs.append(np.array([c+(o*cos(radians(a))+(u*cos(t)+w*sin(t))*sin(radians(a)))*.0140 for t in np.arange(8)*pi/4]))
    loft(rs,3,{'head':1})
    # ears: upright, leaf shaped and cupped, thick at the base
    b0=V(.047*s,-.628,1.062); fw=nz(V(.42*s,-.90,.05)); sd=nz(np.cross(Z,fw)); rs=[]
    for q,wd,dp in((0,.037,.026),(.22,.038,.020),(.5,.031,.013),(.78,.017,.007),(1,.0015,.0015)):
        c=b0+V(.022*s*q,.018*q+.014*q*q,.128*q); rs.append(np.array([c+sd*wd,c+sd*wd*.55+fw*dp*.15,c-fw*dp*.45*(q>0)+fw*dp*.2,c-sd*wd*.55+fw*dp*.15,c-sd*wd,c-sd*wd*.6-fw*dp*.85,c-fw*dp*1.15,c+sd*wd*.6-fw*dp*.85]))
    loft(rs,4,[{'head':.8,f'ear.{n}':.2}]*8+[{f'ear.{n}':1}]*32)
    for k,y in(('f',-.247),('h',.458)):
        for dx,dy in((-.033,-.012),(-.012,.006),(.012,.006),(.033,-.012)): cone(5,((.105+dx)*s,y-.102-dy,.024),((.105+dx*1.05)*s,y-.130-dy,.006),.0058,{f'{k}toe.{n}':1},4)
loft([np.array([V(.008*cos(t)*k+.0,-.735-.19*q,.962-.006*float(ss(-.78,-.95,-.735-.19*q))+.005*sin(t)*k)*V(2.2,1,1) for t in np.arange(6)*pi/3]) for q,k in((0,1.1),(.5,1),(.85,.8),(1,.2))],6,{'jaw':1})
NB=len(F_)                      # everything after this is fur cards
# ------------------------------------------------------------------ fur: direction, length and markings are functions of position
def grad(P):
    q=((P-G0)/H).T; f=lambda d:map_coordinates(FB,q+d[:,None],order=1,mode='nearest'); return nz(np.stack([f(V(*e))-f(-V(*e)) for e in((1.5,0,0),(0,1.5,0),(0,0,1.5))],-1))
def leg(P): x,y,z=abs(P[:,0]),P[:,1],P[:,2]; return ss(.56,.40,z)*(y<.62)*(1-ss(.50,.60,y)*ss(.30,.36,z))
def tl(P): return ss(.50,.60,P[:,1])*ss(.18,.3,P[:,2]+(P[:,1]-.5))
def flow(P,n):
    x,y,z=P.T; f=np.stack([x*.3,np.ones(len(P)),-.25-.55*ss(.86,.60,z)-.5*ss(-.20,-.45,y)*ss(.95,.7,z)],-1); f=mix(f,np.stack([x*0,.22+0*x,-1+0*x],-1),leg(P)); t=np.stack([x*2,.55+0*x,-.95+0*x],-1); f=mix(f,t,tl(P))
    hd=ss(-.60,-.68,y); h=np.stack([np.sign(x)*(.15+.5*ss(-.80,-.68,y)*ss(1.03,.98,z)),np.ones(len(P)),.15-.7*ss(-.78,-.66,y)*ss(1.04,.97,z)+.25*ss(1.02,1.06,z)],-1); f=mix(f,h,hd); f=f-n*(f*n).sum(1,keepdims=True); return nz(f)
def flen(P):
    x,y,z=P.T; L=.050+.060*ss(-.02,-.25,y)*ss(.52,.70,z)+.020*ss(.84,.90,z)+.02*ss(.22,.40,y); L=L*(1-leg(P))+.030*leg(P); L=np.maximum(L,.085*tl(P)); f=ss(-.62,-.72,y); L=L*(1-f)+f*(.024+.034*ss(-.755,-.66,y)*ss(1.05,.98,z)+.014*ss(-.76,-.66,y)); return L*(1-.6*ss(.12,.04,z))
D0,D1,A0,A1,C0,C1=[V(*c) for c in((30,31,40),(58,58,70),(84,82,92),(128,124,132),(176,166,160),(226,217,208))]
def tone(P,n):
    """0 charcoal saddle .. 1 ash flank .. 2 pale underside and mask"""
    x,y,z=abs(P[:,0]),P[:,1],P[:,2]; wob=.035*np.sin(y*23+x*31)+.025*np.sin(y*47+z*29); t=1.05*ss(.86,.66,z+wob+.10*ss(-.05,-.35,y)*0)+.95*ss(.60,.47,z+wob)*(1-ss(.10,.13,x)*.55*ss(.55,.3,z)); t=t+.75*ss(-.36,-.50,y)*ss(.93,.74,z+wob); t=mix(t[:,None],(1.30-.70*ss(.100,.135,x))[:,None],ss(.46,.30,z)*(1-tl(P)))[:,0]
    ta=tl(P); t=t*(1-ta)+ta*(.25+1.0*ss(.70,.40,z)*(1-ss(.36,.30,z))-.2*ss(.36,.28,z)); hd=ss(-.60,-.67,y)
    m=.30+1.5*ss(1.022,.990,z+.25*(y+.75)*(y>-.75)); m=m-.55*np.exp(-(x/.020)**2)*ss(1.0,1.02,z); m=np.maximum(m,1.55*np.exp(-((x-.030)/.013)**2-((y+.765)/.020)**2)*(z>1.045)); m=np.maximum(m,1.75*ss(-.80,-.86,y)*ss(1.012,.995,z)); m=m-1.0*np.exp(-((y+.905)/.10)**2)*ss(.996,1.008,z)
    return np.clip(t*(1-hd)+hd*m,0,2)
def ramp(t,k):
    k=np.asarray(k); lo=mix(mix(np.broadcast_to(D0,(len(t),3)),A0,np.clip(t,0,1)),C0,np.clip(t-1,0,1)); hi=mix(mix(np.broadcast_to(D1,(len(t),3)),A1,np.clip(t,0,1)),C1,np.clip(t-1,0,1)); return mix(lo,hi,np.clip(k,0,1))
rng=np.random.default_rng(4)
# cards: flat locks with cut-out edges that break up the outline
pv=np.array(bv); pn=grad(pv); tri=pv[bf]; ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1); CU=[]
def surf(n,wt):
    c=tri.mean(1); p=ar*wt(c); i=rng.choice(len(bf),n*6,p=p/p.sum()); a,b=rng.random((2,n*6)); k=a+b>1; a[k],b[k]=1-a[k],1-b[k]; q=tri[i,0]+(tri[i,1]-tri[i,0])*a[:,None]+(tri[i,2]-tri[i,0])*b[:,None]; o=[]
    for x in q:                 # spread them out
        if len(o)>=n: break
        if all(np.linalg.norm(x-y)>.026 for y in o): o.append(x)
    return np.array(o)
def region(c): x,y,z=c.T; w=1.5*ss(-.06,-.22,y)*(y>-.66)*(z>.58)+1.3*(tl(c)>.6)+.8*ss(.80,.87,z)*(y>-.2)*(y<.5)+.8*ss(.36,.46,y)*(z>.46)*(z<.74)+.55*(z<.60)*(z>.48)*(y>-.35)*(y<.25)*(abs(x)<.09); w=w+3.2*(y<-.57)*(y>-.715)*(z<1.040)*(abs(x)>.040)+1.6*(y<-.56)*(y>-.655)*(z>1.045); return w*(1-(y<-.72))+1e-6
cp=surf(400,region); cn=grad(cp); cf=flow(cp,cn); cl=flen(cp); ct=tone(cp,cn); kd=cKDTree(bv); wn=kd.query(cp)[1]
for p,n,f,l,t,wi in zip(cp,cn,cf,cl,ct,wn):
    l=l*rng.uniform(1.35,2.0); tl_=tl(p[None])[0]; f=nz(f+n*(.26+.20*rng.random()+.15*tl_)+rng.normal(size=3)*.10); sd=nz(np.cross(n,f)); a=rng.uniform(-.7,.7); sd=nz(sd*cos(a)+np.cross(f,sd)*sin(a)); wd=l*rng.uniform(.26,.36); o=len(P_); up=n
    for q in(0,.5,1):
        c=p-n*.010+f*l*q-up*.0+V(0,0,-1)*l*.16*q*q+n*l*.10*sin(pi*q)
        for e in(-1,1): P_.append(c+sd*wd*e*(1 if q<1 else .9)); W_.append(W_[wi])
    F_.extend([[o,o+1,o+3],[o,o+3,o+2],[o+2,o+3,o+5],[o+2,o+5,o+4]]); MT.extend([7]*4); g=rng.integers(2)+2*int(np.clip(round(t/.4+rng.normal()*.35),0,5)); CU.append((g,rng.random()<.5))
print('wolf tris',len(F_))
# ------------------------------------------------------------------ texture
def unwrap(me):
    bpy.context.view_layer.objects.active=me; me.select_set(True); d=me.data; d.uv_layers.new(name='UVMap'); c=np.array([np.mean([P_[i] for i in p.vertices],0) for p in d.polygons]); hd=(c[:,1]<-.60)
    m=np.array(MT)
    for sel in(hd&(m!=7),~hd&(m!=7)):
        bpy.ops.object.mode_set(mode='OBJECT'); d.polygons.foreach_set('select',sel); bpy.ops.object.mode_set(mode='EDIT'); bpy.context.tool_settings.mesh_select_mode=(False,False,True); bpy.ops.uv.smart_project(angle_limit=radians(62),island_margin=.004,scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT'); uv=np.empty(len(d.loops)*2,np.float32); d.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,3,2)
    vs=np.array([v.co[:] for v in d.vertices]); T=np.array([p.vertices[:] for p in d.polygons]); A3=np.linalg.norm(np.cross(vs[T[:,1]]-vs[T[:,0]],vs[T[:,2]]-vs[T[:,0]]),axis=1); q=uv[:,1:]-uv[:,:1]; A2=abs(q[:,0,0]*q[:,1,1]-q[:,0,1]*q[:,1,0])
    for sel,k in((hd&(m!=7),2.1),(~hd&(m!=7),1.)): uv[sel]*=k*(.8 if k>1 else 1)*np.sqrt(A3[sel].sum()/A2[sel].sum())      # the head gets about four times the texels
    d.uv_layers[0].data.foreach_set('uv',uv.ravel()); d.polygons.foreach_set('select',m!=7); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.003,rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
    uv=np.empty(len(d.loops)*2,np.float32); d.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,3,2); b=uv[m!=7]; uv[m!=7]=(b-b.min((0,1)))/(b.max((0,1))-b.min((0,1)))*V(.994,.864)+V(.003,.133)
    for i,(g,fl) in enumerate(CU):
        x0,x1=(g+.04)/12,(g+.96)/12; x0,x1=(x1,x0) if fl else (x0,x1); c=[V(x0,.004),V(x1,.004),V(x0,.062),V(x1,.062),V(x0,.120),V(x1,.120)]
        for j,t in enumerate(((0,1,3),(0,3,2),(2,3,5),(2,5,4))): uv[NB+i*4+j]=[c[k] for k in t]
    d.uv_layers[0].data.foreach_set('uv',uv.astype(np.float32).ravel()); return uv
def raster(uv,vn):
    P=np.zeros((SZ,SZ,3)); N=np.zeros((SZ,SZ,3)); I=np.full((SZ,SZ),-1); v=np.array(P_); T=np.array(F_)
    for i in range(NB):
        t=uv[i]*SZ-.5; lo=np.maximum(np.floor(t.min(0)-1),0).astype(int); hi=np.minimum(np.ceil(t.max(0)+1),SZ-1).astype(int); xs,ys=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); d=(t[1,1]-t[2,1])*(t[0,0]-t[2,0])+(t[2,0]-t[1,0])*(t[0,1]-t[2,1])
        if abs(d)<1e-9: continue
        a=((t[1,1]-t[2,1])*(xs-t[2,0])+(t[2,0]-t[1,0])*(ys-t[2,1]))/d; b=((t[2,1]-t[0,1])*(xs-t[2,0])+(t[0,0]-t[2,0])*(ys-t[2,1]))/d; c=1-a-b; m=(a>-.02)&(b>-.02)&(c>-.02); B=np.stack([a,b,c],-1)[m]; y_,x_=ys[m],xs[m]; P[y_,x_]=B@v[T[i]]; N[y_,x_]=B@vn[T[i]]; I[y_,x_]=i
    return P,nz(N),I
def locks(P,n):
    """overlapping pointed locks: each texel belongs to whichever lock has its tip furthest over it"""
    sd=[]
    for k,(cnt,wt) in enumerate(((13000,lambda c:(c[:,1]>-.62)*1.),(4200,lambda c:(c[:,1]<=-.60)*1.))): c=tri.mean(1); p=ar*wt(c); i=rng.choice(len(bf),cnt,p=p/p.sum()); a,b=rng.random((2,cnt)); q=a+b>1; a[q],b[q]=1-a[q],1-b[q]; sd.append(tri[i,0]+(tri[i,1]-tri[i,0])*a[:,None]+(tri[i,2]-tri[i,0])*b[:,None])
    sd=np.concatenate(sd); sn=grad(sd); sf=flow(sd,sn); sl=(flen(sd)*1.35+.022)*rng.uniform(.8,1.25,len(sd)); sr=rng.random(len(sd)); best=np.full(len(P),-1.); val=np.full(len(P),.25)
    idx=cKDTree(sd).query(P-flow(P,n)*((flen(P)*1.35+.022)*.40)[:,None],k=40)[1]
    for j in range(40):
        i=idx[:,j]; d=P-sd[i]; u=(d*sf[i]).sum(1)/sl[i]; sv=np.cross(sn[i],sf[i]); v=(d*sv).sum(1)/sl[i]; hw=.21*np.clip(1-u,0,1)**.65*ss(-.05,.12,u)+1e-6; inside=(u>0)&(u<1)&(abs(v)<hw)&((n*sn[i]).sum(1)>.3); pr=u+.25*sr[i]; e=abs(v)/hw
        sh=.10+.62*u+.30*(sr[i]-.5)-.34*e**4+.16*np.sin(v/hw*7+sr[i]*40)*(1-e); m=inside&(pr>best); best[m]=pr[m]; val[m]=sh[m]
    return val
def paint(uv,vn,ao):
    P,N,I=raster(uv,vn); ok=I>=0; out=np.zeros((SZ,SZ,4)); mt=np.array(MT); M=np.where(ok,mt[np.maximum(I,0)],-1); L=nz(V(-.35,-.40,.85))
    m=(M==0)|(M==1); p=P[m]; n=np.where((M[m]==0)[:,None],grad(p),N[m]); x,y,z=abs(p[:,0]),p[:,1],p[:,2]; k=locks(p,n); lit=.80+.30*np.clip(n@L,-.7,1); c=ramp(tone(p,n),k*.85+.08)*lit[:,None]
    head_=y<-.62; e=np.sqrt(((y+.7785-(z-1.0335)*.35)/.030)**2+((z-1.0335)/.0145)**2); c=mix(c,V(14,11,15),ss(1.35,.85,e)*(x>.028)*(M[m]==0)*head_)              # eye liner
    c=mix(c,V(24,20,26),np.exp(-((z-1.026+(y+.80)*-.35)/.0045)**2)*ss(-.86,-.81,y)*ss(-.785,-.80,y)*(x>.02)*.8)                                              # tear line
    c=mix(c,V(18,15,19),ss(.0155,.0115,np.sqrt(x**2*.75+(y+.980)**2*.8+(z-1.0025)**2*1.5))*(M[m]==0)*(y<-.955))                                                          # nose leather
    c=mix(c,V(20,14,18),ss(.0055,.0015,abs(z-(.973-.006*ss(-.78,-.95,y))))*(y<-.735)*(M[m]==0)*(N[m][:,2]>-.40)*.85); c=mix(c,V(92,26,32),((M[m]==0)&(N[m][:,2]<-.40)&(y<-.742)&(z<.979)&(z>.955))*1.); c=mix(c,V(112,30,36),((M[m]==1)&(z>.9625-.006*ss(-.78,-.95,y)))*1.); c=mix(c,V(24,18,22),((M[m]==1)&(z>.9575-.006*ss(-.78,-.95,y))&(z<=.9625-.006*ss(-.78,-.95,y)))*.85)
    for q in(-.852,-.868,-.884): c=mix(c,V(20,18,22),np.exp(-(((y-q)-(z-1.0)*.35)/.0016)**2)*(z>.997)*(z<1.016)*(x>.012)*.55)                                 # snarl creases
    c=mix(c,V(22,20,25),np.exp(-(np.sin((x-.105)*pi/.0245+pi/2)/.22)**2)*(z<.045)*ss(-.02,.04,-(y-(-.300 if False else np.where(y<0,-.300,.405))))*.7); out[m,:3]=c
    def simple(i,f): m=M==i; out[m,:3]=f(P[m],N[m])
    simple(2,lambda p,n:mix(np.broadcast_to(V(214,200,172),p.shape),V(246,240,224),ss(0,.02,abs(p[:,2]-.968)))); simple(5,lambda p,n:np.broadcast_to(V(38,34,38),p.shape)*(1+.5*np.clip(n[:,2:3],0,1))); simple(6,lambda p,n:mix(np.broadcast_to(V(158,58,64),p.shape),V(110,34,42),np.exp(-(p[:,0]/.003)**2)))
    def eye(p,n):
        o=nz(np.stack([np.sign(p[:,0])*.62,-.78+0*p[:,0],0*p[:,0]],-1)); c=np.stack([np.sign(p[:,0])*.0475,-.7745+0*p[:,0],1.0335+0*p[:,0]],-1); r=np.linalg.norm(np.cross(nz(p-c),o),axis=1); k=mix(np.broadcast_to(V(255,52,30),p.shape),V(150,8,10),ss(.25,.70,r)); k=mix(k,V(16,4,6),ss(.24,.17,r)); q=p-c; h=q[:,2]/.014; a=(np.sign(p[:,0])*q[:,0]*.71+q[:,1]*.70)/.014      # a: + toward the outer corner
        lid=np.maximum(ss(.26,.36,h-.42*a),ss(-.34,-.44,h-.18*a)); return mix(k,V(15,11,15),lid)
    simple(3,eye)
    def ear(p,n):
        s=np.sign(p[:,0]); f=(n*nz(np.stack([.42*s,-.90+0*s,.05+0*s],-1))).sum(1); q=(p[:,2]-1.062)/.128; st=.5+0*q; b=ramp(.30+0*q,.30+.35*st*(1-.6*q)); i=mix(np.broadcast_to(V(64,52,58),p.shape),V(104,90,92),.85-.7*abs(q-.45)); return mix(b,i,ss(.15,.45,f)*ss(1.0,.75,q))
    simple(4,ear)
    a=.45+.55*np.clip(ao,0,1)**.8; a=np.where(M==3,1,a); out[...,:3]*=np.stack([a**.93,a,a**.95],-1)
    i=distance_transform_edt(~ok,return_indices=True)[1]; out=out[i[0],i[1]]; out[...,3]=255
    # card strip: twelve tufts, four each in charcoal, ash and pale
    h=int(SZ*.124); out[:h+3]=0; yy,xx=np.mgrid[0:h,0:SZ]; cw=SZ/12
    for g in range(12):
        t=(g//2)*.4; r=np.random.default_rng(40+g); u=yy/h; vv=(xx-g*cw)/cw*2-1
        for j in range(15):
            x0=r.uniform(-.55,.55); x1=x0*r.uniform(.2,1.25)+r.uniform(-.12,.12); ln=r.uniform(.60,.99)*(1-.25*abs(x0)); w0=r.uniform(.10,.20); q=u/ln; cx=x0+(x1-x0)*q**1.4; w=w0*np.clip(1-q,0,1)**.7; mm=(abs(vv-cx)<w)&(q<1)&(vv>-.98)&(vv<.98); sh=.12+.70*q+.25*(r.random()-.5)-.25*(abs(vv-cx)/(w+1e-6))**3; out[:h][mm,:3]=ramp(np.full(mm.sum(),float(t)),sh[mm]*.9); out[:h][mm,3]=255
    # colour bleeds under the cut-out so filtering leaves no halo
    s=out[:h]; i=distance_transform_edt(s[...,3]==0,return_indices=True)[1]; s[...,:3]=s[i[0],i[1],:3]; out[:h]=s
    out[...,:3]=np.clip(out[...,:3]*1.10,0,255); return out.astype(np.uint8)[::-1]
# ------------------------------------------------------------------ animation
import animate as A
Rx,Ry,Rz,E,frame,ik=A.Rx,A.Ry,A.Rz,A.E,A.frame,A.ik
D=dict(hp=(0,0,0),pv=(0,0,0),sp=(0,0,0),ch=(0,0,0),nk=(0,0,0),hd=(0,0,0),jaw=(0,),ear=(0,),tail=(0,0,0,0),
  fL=(0,0,0,0),fR=(0,0,0,0),hL=(0,0,0,0),hR=(0,0,0,0))      # feet: dx, dy, lift, pitch (from the rest stance). Pitch + = nose down
def solve(q):
    q={k:np.array(q.get(k,D[k]),float) for k in D}; B=BONES;Rr={};H={}
    def put(n,R,h): Rr[n]=R;H[n]=h
    def child(n,p,R=np.eye(3)): put(n,Rr[p]@R,H[p]+Rr[p]@(B[n][0]-B[p][0]))
    put('root',np.eye(3),V(0,0,0)); put('pelvis',E(q['pv']),B['pelvis'][0]+q['hp'])
    for n,p,k in(('spine','pelvis','sp'),('chest','spine','ch'),('neck','chest','nk'),('head','neck','hd')): child(n,p,E(q[k]))
    child('jaw','head',Rx(q['jaw'][0]))
    for s,n in((1,'L'),(-1,'R')): child('ear.'+n,'head',Rx(q['ear'][0]))
    for i in range(4): child(f'tail{i}',f'tail{i-1}' if i else 'pelvis',Rz(q['tail'][2]*(.6+.4*i)+q['tail'][3]*i*i*.25)@Rx(q['tail'][0]+q['tail'][1]*i*.5))
    for k,J,par,pole in(('f',FL,'chest',V(0,1,0)),('h',HL,'pelvis',V(0,-1,0))):
        for s,n in((1,'L'),(-1,'R')):
            dx,dy,lf,pt=q[k+n]; Jn=[S(p,s) for p in J]; hj=H[par]+Rr[par]@(Jn[0]-B[par][0]); foot=Jn[3]+V(dx*s,dy,lf); Rf=Rx(pt); hock=foot+Rf@(Jn[2]-Jn[3])
            l1,l2=np.linalg.norm(Jn[1]-Jn[0]),np.linalg.norm(Jn[2]-Jn[1]); kn,hk=ik(hj,hock,l1,l2,pole+V(.10*s,0,0)); p0=pole
            hn=-np.cross(nz(hk-hj),nz(pole+V(.10*s,0,0))); hn0=-np.cross(nz(Jn[2]-Jn[0]),p0)
            put(f'{k}up.{n}',frame(kn-hj,hn)@frame(Jn[1]-Jn[0],hn0).T,hj); put(f'{k}low.{n}',frame(hk-kn,hn)@frame(Jn[2]-Jn[1],hn0).T,kn)
            put(f'{k}foot.{n}',frame(foot-hk,X)@frame(Jn[3]-Jn[2],X).T,hk); child(f'{k}toe.{n}',f'{k}foot.{n}',Rx(-pt*(.8 if lf<.06 else .1)))
    return Rr,H
def spl(keys,F,loop):
    full=[{**D,**p} for _,p in keys]; ts=[t for t,_ in keys]; I=A.CubicSpline if loop else A.PchipInterpolator
    fs={k:I(ts,np.array([f[k] for f in full],float),axis=0,**({'bc_type':'periodic'} if loop else {})) for k in D}; return [{k:f(t) for k,f in fs.items()} for t in range(F+1)]
up=lambda a,**k:{**a,**k}
# stalking stance: chest low, head level under the shoulders, eyes up
ST=dict(hp=(0,.02,-.055),pv=(5,0,0),sp=(2,0,0),ch=(2,0,0),nk=(16,0,0),hd=(-20,0,0),jaw=(8,),ear=(-22,),tail=(-6,4,0,0),fL=(.02,-.07,0,0),fR=(.02,.06,0,0),hL=(.02,.07,0,0),hR=(.02,-.05,0,0))
def idle():
    a=up(ST,tail=(-6,4,7,3)); b=up(ST,hp=(0,.02,-.068),ch=(3,0,1.5),nk=(18,0,3),hd=(-22,2,2),jaw=(13,),tail=(-3,5,-7,-3),ear=(-28,)); c=up(ST,hp=(.006,.02,-.058),nk=(15,0,-3),hd=(-19,-2,-3),jaw=(6,),tail=(-7,4,6,-2))
    return spl([(0,a),(18,b),(36,c),(54,up(b,nk=(17,0,-1),hd=(-21,0,0))),(72,a)],72,True)
def run():
    F=14;o=[]
    def ft(p,y0,y1,l,st,fr):
        p%=1
        if p<st: k=p/st; return (-.03,y0+(y1-y0)*k,.012*sin(pi*k)*0,(-6+46*k*k) if not fr else (-10+48*k*k))
        k=(p-st)/(1-st); e=k*k*(3-2*k); return (-.03,y1+(y0-y1)*e+.10*sin(pi*k)*(1-2*k),l*sin(pi*k)**.9,(40+45*sin(pi*min(k*1.3,1)))*(1-e)-10*e)
    for i in range(F+1):
        p=i/F; c=cos(2*pi*(p-.08)); s=sin(2*pi*(p-.08)); q={}
        q['hL']=ft(p,-.42,.36,.20,.30,False); q['hR']=ft(p-.09,-.42,.36,.20,.30,False); q['fL']=ft(p-.46,-.40,.38,.24,.30,True); q['fR']=ft(p-.57,-.40,.38,.24,.30,True)
        q['hp']=(0,.0,-.045+.035*cos(2*pi*(p-.42))); q['pv']=(-13*c-1,0,0); q['sp']=(12*c,0,0); q['ch']=(9*c+2,0,0); q['nk']=(8-7*c,0,0); q['hd']=(-8-3*c,0,0); q['jaw']=(14+6*s,); q['ear']=(-38,); q['tail']=(46+10*s,4+8*c,4*s,0); o.append(q)
    return o
def bite():
    cr=up(ST,hp=(0,.16,-.17),pv=(-3,0,0),sp=(4,0,0),ch=(9,0,0),nk=(10,0,0),hd=(-24,0,0),jaw=(4,),ear=(-40,),tail=(12,-4,0,0))
    lp=dict(hp=(0,-.30,.20),pv=(-24,0,0),sp=(-4,0,0),ch=(4,0,0),nk=(-6,0,0),hd=(10,0,0),jaw=(48,),ear=(-40,),tail=(26,4,0,0),fL=(.03,-.50,.52,-30),fR=(.03,-.42,.42,-20),hL=(.02,.10,.0,38),hR=(.02,.02,.0,34))
    bt=dict(lp,hp=(0,-.52,.16),pv=(-8,0,0),ch=(8,0,0),nk=(14,0,0),hd=(4,0,8),jaw=(50,),fL=(.03,-.72,.30,0),fR=(.03,-.62,.26,0),hL=(.02,-.10,.16,60),hR=(.02,-.16,.12,55))
    sn=dict(bt,hp=(0,-.56,.05),jaw=(2,),nk=(20,0,-10),hd=(-6,10,-20),fL=(.03,-.68,.06,0),fR=(.03,-.58,.04,0),hL=(.02,-.38,.05,30),hR=(.02,-.44,.02,20))
    ld=up(ST,hp=(0,-.40,-.10),nk=(20,0,8),hd=(-14,-8,14),jaw=(6,),fL=(.02,-.60,0,0),fR=(.02,-.46,0,0),hL=(.02,-.30,0,0),hR=(.02,-.40,0,0),tail=(4,6,8,0))
    bk=up(ST,hp=(0,-.18,.0),fL=(.02,-.30,.08,0),fR=(.02,-.14,.05,0),hL=(.02,-.08,.05,15),hR=(.02,-.22,.0,0))
    return spl([(0,ST),(10,cr),(14,up(cr,hp=(0,.18,-.18))),(18,lp),(21,bt),(23,sn),(27,ld),(35,bk),(42,ST)],42,False)
def howl():
    pr=up(ST,hp=(0,.04,-.06),nk=(24,0,0),hd=(4,0,0),jaw=(4,),tail=(-8,4,0,0)); h=up(ST,hp=(0,.07,-.02),pv=(-6,0,0),ch=(-7,0,0),nk=(-26,0,0),hd=(-42,0,0),jaw=(34,),ear=(-44,),tail=(8,2,0,0)); h2=up(h,nk=(-29,0,4),hd=(-44,3,0),jaw=(38,),hp=(0,.07,-.012),tail=(12,2,6,0))
    return spl([(0,ST),(10,pr),(20,h),(30,h2),(40,h),(50,h2),(64,ST)],64,False)
def hurt():
    """whips the head round and up, stumbles back onto the haunches, shakes it off low"""
    h=up(ST,hp=(.05,.20,-.05),pv=(-9,-4,9),sp=(-5,-3,8),ch=(-7,-4,12),nk=(-22,0,26),hd=(2,18,26),jaw=(38,),ear=(-46,),tail=(-26,-8,18,6),fL=(.05,.04,.13,14),fR=(.02,.16,.02,0),hL=(.03,.12,0,0),hR=(.03,.10,0,0))
    d=up(ST,hp=(.02,.19,-.15),pv=(7,0,2),ch=(5,2,-2),nk=(26,0,-12),hd=(-8,-10,-14),jaw=(20,),ear=(-46,),tail=(-24,0,-6,0),fL=(.03,.08,0,0),fR=(.03,.18,0,0),hL=(.03,.16,0,0),hR=(.03,.10,0,0))
    k=up(d,hp=(.0,.16,-.13),nk=(22,0,10),hd=(-10,8,12),jaw=(12,),fL=(.03,.06,0,0)); return spl([(0,ST),(3,h),(9,d),(14,k),(19,up(ST,hp=(0,.08,-.08),nk=(18,0,-3),fL=(.02,.0,.03,8),fR=(.02,.12,0,0))),(26,ST)],26,False)
def die():
    """rears from the blow, front legs fold, rolls onto his side"""
    a=up(ST,hp=(.02,.14,.03),pv=(-15,0,6),ch=(-10,0,8),nk=(-22,0,14),hd=(-14,12,14),jaw=(44,),ear=(-40,),tail=(20,0,16,0),fL=(.04,-.12,.28,-10),fR=(.04,.0,.20,0))
    b=up(ST,hp=(.03,.05,-.26),pv=(10,14,4),sp=(2,4,0),ch=(4,6,0),nk=(24,0,8),hd=(4,8,8),jaw=(22,),fL=(.05,-.30,.01,20),fR=(.02,-.12,.01,30),hL=(.08,-.02,0,0),hR=(.0,-.10,0,0),tail=(-10,-6,12,0))
    c=dict(hp=(.10,.05,-.640),pv=(2,82,4),sp=(0,3,2),ch=(0,2,4),nk=(8,0,6),hd=(2,-4,4),jaw=(16,),ear=(-10,),tail=(28,10,8,2),fL=(.56,-.26,.20,30),fR=(-.30,-.16,.05,24),hL=(.54,.04,.19,24),hR=(-.30,-.06,.05,20))
    return spl([(0,ST),(6,a),(17,b),(27,c),(30,up(c,hp=(.10,.05,-.620),nk=(2,0,8))),(35,c),(48,c)],48,False)
def growl():
    """lowers his head, bares his teeth and trembles, eyes never leaving you"""
    g=up(ST,hp=(0,.05,-.105),pv=(2,0,0),ch=(9,0,0),nk=(27,0,0),hd=(-36,0,0),jaw=(20,),ear=(-46,),tail=(6,-4,0,0),fL=(.04,-.13,0,0),fR=(.03,.03,0,0)); K_=[(0,ST),(11,g)]
    for i in range(9): e=1 if i%2 else -1; K_.append((14+i*3,up(g,nk=(27+1.4*e,0,1.6*e),hd=(-36-1.6*e,2.2*e,2*e),jaw=(23+5*e,),ch=(9+.8*e,0,.7*e))))
    return spl(K_+[(44,g),(56,ST)],56,False)
def dodge():
    """springs back and to the side as the blow passes, lands low and glares"""
    a=up(ST,hp=(-.03,-.04,-.16),pv=(3,0,0),ch=(8,0,0),nk=(20,0,0),hd=(-28,0,0),ear=(-46,),jaw=(14,)); b=up(ST,hp=(.34,.46,.16),pv=(-10,-12,10),sp=(-4,0,6),ch=(-6,-5,8),nk=(-8,0,-14),hd=(-6,6,-20),jaw=(26,),ear=(-46,),tail=(22,4,-16,-4),fL=(.36,.30,.34,10),fR=(-.28,.34,.30,14),hL=(.32,.46,.16,24),hR=(-.30,.52,.12,20))
    c=up(ST,hp=(.46,.60,-.17),pv=(3,-3,6),ch=(8,-2,2),nk=(24,0,-10),hd=(-32,0,-12),jaw=(28,),ear=(-46,),tail=(10,-2,10,2),fL=(.52,.46,0,0),fR=(-.42,.56,0,0),hL=(.48,.64,0,0),hR=(-.44,.56,0,0)); d=up(ST,hp=(.16,.24,-.02),fL=(.20,.12,.10,8),fR=(-.14,.24,.03,0),hL=(.18,.26,.03,8),hR=(-.14,.18,.08,14))
    return spl([(0,ST),(4,a),(10,b),(15,c),(27,up(c,hp=(.46,.59,-.13),jaw=(20,))),(35,d),(43,ST)],43,False)
def lunge():
    """gathers himself, then springs with both forepaws out; ends in the air, the battle cuts in"""
    cr=up(ST,hp=(0,.20,-.20),pv=(-4,0,0),sp=(4,0,0),ch=(10,0,0),nk=(14,0,0),hd=(-28,0,0),jaw=(12,),ear=(-46,),tail=(14,-4,0,0)); of=dict(hp=(0,-.16,.12),pv=(-26,0,0),sp=(-6,0,0),ch=(0,0,0),nk=(-6,0,0),hd=(6,0,0),jaw=(40,),ear=(-46,),tail=(24,4,0,0),fL=(.04,-.42,.50,-24),fR=(.04,-.34,.42,-16),hL=(.02,.22,.0,42),hR=(.02,.14,.0,38))
    a=dict(of,hp=(0,-.10,.62),pv=(-14,0,0),ch=(4,0,0),hd=(0,0,0),jaw=(54,),fL=(.06,-.66,.98,-34),fR=(.06,-.56,.88,-30),hL=(.03,.40,.50,70),hR=(.03,.34,.46,66)); return spl([(0,ST),(9,cr),(14,up(cr,hp=(0,.23,-.22))),(18,of),(24,a),(32,up(a,hp=(0,-.10,.56),pv=(-4,0,0),jaw=(58,)))],32,False)
def stomp():
    """the alpha: head up, lifts a forepaw high, brings it down once, then leans in over it"""
    l0=up(ST,hp=(-.02,.05,-.03),pv=(1,0,0),nk=(-2,0,0),hd=(-10,0,0),jaw=(8,),ear=(-20,)); up_=up(ST,hp=(-.035,.09,.0),pv=(-7,0,-3),ch=(-6,0,-3),nk=(-8,0,3),hd=(-4,0,0),jaw=(12,),ear=(-34,),fL=(.03,-.24,.40,-12),fR=(.03,.05,0,0),tail=(8,4,0,0)); dn=up(ST,hp=(.01,-.05,-.13),pv=(5,0,2),ch=(8,0,3),nk=(20,0,0),hd=(-28,0,0),jaw=(26,),ear=(-46,),fL=(.03,-.30,0,0),fR=(.03,.05,0,0),tail=(16,-2,0,0))
    return spl([(0,ST),(12,l0),(26,up_),(32,up(up_,fL=(.03,-.25,.43,-14))),(36,dn),(38,up(dn,hp=(.01,-.05,-.105))),(42,up(dn,hp=(.01,-.04,-.115))),(64,up(dn,hp=(0,-.02,-.09),jaw=(18,))),(80,ST)],80,False)
CLIPS={'Dodge':dodge,'Growl':growl,'Lunge':lunge,'Stomp':stomp,'Idle':idle,'Run':run,'Bite':bite,'Howl':howl,'Hurt':hurt,'Die':die}
def animate(rig,sc):
    import bpy
    from mathutils import Matrix
    sc.render.fps=30; rest={b.name:b.matrix_local.copy() for b in rig.data.bones}; rig.animation_data_create()
    for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
    for name,fn in CLIPS.items():
        act=bpy.data.actions.new(name); act.use_fake_user=True; rig.animation_data.action=act; last={}
        for i,q in enumerate(fn()):
            Rr,H=solve(q); PM={}
            for n in BONES:
                PM[n]=Matrix.Translation(H[n].tolist())@Matrix(Rr[n].tolist()).to_4x4()@Matrix.Translation((-BONES[n][0]).tolist())@rest[n]; p=BONES[n][2]
                b=(PM[p]@rest[p].inverted()@rest[n]).inverted()@PM[n] if p else rest[n].inverted()@PM[n]; pb=rig.pose.bones[n]; l,r,_=b.decompose()
                if n in last and last[n].dot(r)<0: r=-r
                last[n]=r.copy(); pb.rotation_quaternion=r; pb.keyframe_insert('rotation_quaternion',frame=i)
                if n=='pelvis': pb.location=l; pb.keyframe_insert('location',frame=i)
    rig.animation_data.action=bpy.data.actions['Idle']; sc.frame_end=72
# ------------------------------------------------------------------ build
def fin(p,k=1.):
    q=np.array(p,float); m=float(ss(-.74,-.86,q[1])); q[2]=.985+(q[2]-.985)*(1+.30*m); q[0]*=1+.20*m; q[1]=q[1] if q[1]>-.77 else -.77+(q[1]+.77)*.84; c=V(0,-.56,.96); return np.array(p,float)*(1-k)+(c+(q-c)*1.30)*k
FV=[fin(v,min(1,sum(x for n,x in w.items() if n in('head','jaw') or n[:3]=='ear')/sum(w.values()))) for v,w in zip(P_,W_)]
for n in('jaw','ear.L','ear.R'): BONES[n]=(fin(BONES[n][0]),fin(BONES[n][1]),BONES[n][2])
print('EYE',fin(V(.0465,-.7735,1.031)+nz(V(.70,-.71,0))*.014).round(4))
def build():
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; me=bpy.data.meshes.new('Wolf'); me.from_pydata([tuple(v) for v in FV],[],F_); ob=bpy.data.objects.new('Wolf',me); sc.collection.objects.link(ob); uv=unwrap(ob)
    me.polygons.foreach_set('use_smooth',[m not in(2,5) for m in MT]); me.update(); vn=np.array([v.normal[:] for v in me.vertices])
    # cards borrow the body's normals, so they shade as part of the coat
    vn[len(P_)-6*len(CU):]=grad(np.array(P_[len(P_)-6*len(CU):])); me.normals_split_custom_set_from_vertices([tuple(n) for n in vn])
    for n in BONES: ob.vertex_groups.new(name=n)
    for i,w in enumerate(W_):
        t=sum(w.values())
        for n,x in w.items(): ob.vertex_groups[n].add([i],x/t,'REPLACE')
    # ambient occlusion from the solid parts only
    sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('AO','10')); sc.world=bpy.data.worlds.new('W'); sc.world.light_settings.distance=.16; am=bpy.data.meshes.new('ao'); am.from_pydata([tuple(v) for v in P_],[],F_[:NB]); am.uv_layers.new(name='UVMap').data.foreach_set('uv',uv[:NB].ravel()); am.polygons.foreach_set('use_smooth',[True]*NB); ao=bpy.data.objects.new('ao',am); sc.collection.objects.link(ao); ob.hide_render=True
    im=bpy.data.images.new('ao',SZ,SZ); mat=bpy.data.materials.new('b'); mat.use_nodes=True; tx=mat.node_tree.nodes.new('ShaderNodeTexImage'); tx.image=im; mat.node_tree.nodes.active=tx; am.materials.append(mat); bpy.ops.object.select_all(action='DESELECT'); ao.select_set(True); bpy.context.view_layer.objects.active=ao; bpy.ops.object.bake(type='AO',margin=4); A_=np.array(im.pixels[:]).reshape(SZ,SZ,4)[...,0]
    bpy.data.objects.remove(ao); bpy.data.materials.remove(mat); bpy.data.images.remove(im); ob.hide_render=False
    Image.fromarray(paint(uv,vn,A_)).save(HERE+'/wolf_texture.png')
    mat=bpy.data.materials.new('Wolf'); mat.use_nodes=True; nt=mat.node_tree; me.materials.append(mat); tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=bpy.data.images.load(HERE+'/wolf_texture.png'); tx.image.pack(); bs=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; nt.links.new(tx.outputs[0],bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=1; bs.inputs['Specular IOR Level'].default_value=0
    gt=nt.nodes.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.5; nt.links.new(tx.outputs[1],gt.inputs[0]); nt.links.new(gt.outputs[0],bs.inputs['Alpha'])      # cut-out fur edges
    arm=bpy.data.armatures.new('WolfRig'); rig=bpy.data.objects.new('WolfRig',arm); sc.collection.objects.link(rig); bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
    for n,(h,t,p) in BONES.items():
        b=arm.edit_bones.new(n); b.head=Vector(h); b.tail=Vector(t); b.use_deform=n!='root'
        if p: b.parent=arm.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); ob.parent=rig; md=ob.modifiers.new('Rig','ARMATURE'); md.object=rig; animate(rig,sc)
    bpy.ops.wm.save_as_mainfile(filepath=HERE+'/wolf.blend'); bpy.ops.export_scene.gltf(filepath=HERE+'/wolf.glb',export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_yup=True); print('glb',os.path.getsize(HERE+'/wolf.glb')//1024,'KB')
if __name__=='__main__': build()
