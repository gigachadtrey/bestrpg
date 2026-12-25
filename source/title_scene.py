"""Title picture: his sword planted in the snow above a valley of cloud, at first light. Two layers, so the game can drift them apart.
python3 -B title_scene.py <hero.blend> <outdir> [width] [samples]"""
import bpy,sys,os,math,numpy as np
from mathutils import Vector,Matrix
from PIL import Image,ImageFilter
SRC,OUT=sys.argv[1:3]; W=int(sys.argv[3]) if len(sys.argv)>3 else 960; SPP=int(sys.argv[4]) if len(sys.argv)>4 else 24; H=W*9//16; LAYER=os.environ.get('LAYER','far,near').split(','); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(11); G=rng.random((256,256))
def noise(x,y):
    xi=np.floor(x).astype(int); yi=np.floor(y).astype(int); u=x-xi; v=y-yi; u=u*u*u*(u*(u*6-15)+10); v=v*v*v*(v*(v*6-15)+10); g=lambda a,b:G[a&255,b&255]
    return (g(xi,yi)*(1-u)+g(xi+1,yi)*u)*(1-v)+(g(xi,yi+1)*(1-u)+g(xi+1,yi+1)*u)*v
def fbm(x,y,o=5,g=.5): return sum(g**k*noise(x*2**k+17*k,y*2**k+31*k) for k in range(o))/sum(g**k for k in range(o))
def ridged(x,y,o=7):
    s=0;a=1;w=1;t=0
    for k in range(o): n=1-np.abs(2*noise(x*2**k+13*k,y*2**k+7*k)-1); n=n*n; s=s+a*n*w; t+=a; w=np.clip(n*1.7,0,1); a*=.5
    return s/t
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def grid(name,X,Y,Z,mat):
    n,m=X.shape; v=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(n*m).reshape(n,m); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); me.validate()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); me.materials.append(mat); return o
def nodes(name): m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); return m,nt
class N:
    def __init__(s,nt): s.nt=nt
    def __call__(s,t,**k):
        n=s.nt.nodes.new('ShaderNode'+t)
        for a,b in k.items():
            if a.startswith('i'): s.set(n.inputs[int(a[1:])],b)
            else: setattr(n,a,b)
        return n
    def set(s,i,b): s.nt.links.new(b,i) if isinstance(b,bpy.types.NodeSocket) else setattr(i,'default_value',b)
    def m(s,op,a,b=0.,c=0.): n=s.nt.nodes.new('ShaderNodeMath'); n.operation=op; s.set(n.inputs[0],a); s.set(n.inputs[1],b); s.set(n.inputs[2],c); return n.outputs[0]
    def mix(s,f,a,b): n=s.nt.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; s.set(n.inputs[0],f); s.set(n.inputs[6],a); s.set(n.inputs[7],b); return n.outputs[2]
    def rng(s,v,a,b): return s.m('SMOOTH_MIN',s.m('MAXIMUM',s.m('DIVIDE',s.m('SUBTRACT',v,a),b-a),0.),1.,.0)
# --- far mountains: rock and snow by slope, haze by distance, a sea of cloud in the valley
mt,nt=nodes('peaks'); n=N(nt); geo=n('NewGeometry'); xyz=n('SeparateXYZ',i0=geo.outputs['Position']); nz_=n('SeparateXYZ',i0=geo.outputs['Normal']).outputs[2]; cd=n('CameraData').outputs['View Distance']
ns=n('TexNoise',i2=.035,i3=6.); ns.inputs['Vector'].default_value=(0,0,0); nt.links.new(geo.outputs['Position'],ns.inputs['Vector']); nv=ns.outputs[0]
snow=n.rng(n.m('ADD',nz_,n.m('MULTIPLY',n.m('SUBTRACT',nv,.5),.55)),.46,.60); col=n.mix(snow,(.070,.078,.125,1),(.80,.86,.97,1))
sh=n('BsdfDiffuse'); n.set(sh.inputs[0],col)
haze=n.m('SUBTRACT',1.,n.m('EXPONENT',n.m('DIVIDE',cd,-2100.)))
cl=n('TexNoise',i2=.006,i3=5.); nt.links.new(geo.outputs['Position'],cl.inputs['Vector'])
low=n.m('SUBTRACT',1.,n.rng(n.m('ADD',xyz.outputs[2],n.m('MULTIPLY',n.m('SUBTRACT',cl.outputs[0],.5),-120.)),-55.,40.)); hz=n.m('MAXIMUM',n.m('MULTIPLY',haze,.86),n.m('MULTIPLY',low,n.rng(cd,60.,420.)))
ang=n.rng(n.m('DIVIDE',xyz.outputs[0],xyz.outputs[1]),-.42,.30); fogc=n.mix(ang,(1.0,.60,.42,1),(.36,.34,.62,1)); em=n('Emission'); n.set(em.inputs[0],fogc); em.inputs[1].default_value=.86
ms=n('MixShader'); n.set(ms.inputs[0],hz); nt.links.new(sh.outputs[0],ms.inputs[1]); nt.links.new(em.outputs[0],ms.inputs[2]); nt.links.new(ms.outputs[0],n('OutputMaterial').inputs[0])
# --- near snow
ms_,nt=nodes('snow'); n=N(nt); p=n('BsdfPrincipled'); p.inputs['Base Color'].default_value=(.80,.86,.96,1); p.inputs['Roughness'].default_value=.55; p.inputs['Subsurface Weight'].default_value=.25; p.inputs['Subsurface Radius'].default_value=(.05,.07,.12); g=n('NewGeometry'); a=n('TexNoise',i2=160.,i3=3.); nt.links.new(g.outputs['Position'],a.inputs['Vector']); b=n('Bump'); b.inputs['Strength'].default_value=.35; b.inputs['Distance'].default_value=.006; nt.links.new(a.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],p.inputs['Normal']); nt.links.new(p.outputs[0],n('OutputMaterial').inputs[0])
rk,nt=nodes('rock'); n=N(nt); p=n('BsdfPrincipled'); g=n('NewGeometry'); a=n('TexNoise',i2=9.,i3=8.); nt.links.new(g.outputs['Position'],a.inputs['Vector']); up=n('SeparateXYZ',i0=g.outputs['Normal']).outputs[2]; sn=n.rng(n.m('ADD',up,n.m('MULTIPLY',n.m('SUBTRACT',a.outputs[0],.5),.8)),.55,.72); n.set(p.inputs['Base Color'],n.mix(sn,n.mix(a.outputs[0],(.03,.032,.05,1),(.17,.165,.20,1)),(.82,.88,.97,1))); p.inputs['Roughness'].default_value=.8; b=n('Bump'); b.inputs['Strength'].default_value=.6; b.inputs['Distance'].default_value=.03; nt.links.new(a.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],p.inputs['Normal']); nt.links.new(p.outputs[0],n('OutputMaterial').inputs[0])
SX,SY=.70,4.3      # where the sword stands
def near(x,y): r=np.hypot(x-SX,y-SY); return .02+.16*(fbm(x*.55+4,y*.55+9,4)-.5)+.025*(fbm(x*2.6,y*7,3)-.5)-.045*np.maximum(0,y-5.2)**1.7+.10*np.exp(-(r/.34)**2)-.03*np.exp(-(r/.10)**2)-.10*np.abs(x)**1.5*.12
def ground(name,x0,x1,y0,y1,nx,ny,fn,mat):
    ys=y0*(y1/y0)**np.linspace(0,1,ny); X=np.linspace(x0,x1,nx)[None,:]*(ys/y1)[:,None]; Y=np.repeat(ys[:,None],nx,1); return grid(name,X,Y,fn(X,Y),mat)
if 'far' in LAYER:
    q=2 if W<1500 else 1
    def range_(y0,y1,h,f,seed,cut,valley):
        def fn(x,y): 
            e=np.clip((y-y0)/(y1-y0),0,1); env=np.sin(np.pi*np.clip(e*1.15,0,1))**.8; v=1-valley*np.exp(-((x/y+.10)/.16)**2); return -95+h*env*v*np.clip(ridged(x*f+seed,y*f+seed*2)*1.75-cut,0,2)
        ground(f'r{seed}',-y1*.75,y1*.75,y0,y1,1500//q,700//q,fn,mt)
    range_(190,560,125,.0050,3.3,.30,.92); range_(700,1700,225,.0021,8.1,.24,.60); range_(1900,4200,520,.00085,5.7,.22,.20)
    s=60; grid('cloud',*np.meshgrid(np.linspace(-4000,4000,s),np.linspace(120,5200,s)),np.full((s,s),-88.),mt)
def rock(x,y,r,seed):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1); o=bpy.context.object; v=np.array([q.co for q in o.data.vertices]); d=.72+.62*ridged(v[:,0]*.9+seed+v[:,2]*.7,v[:,1]*.9+seed*3,5); pl=np.array([[.6,-.7,.4],[-.8,-.4,.5],[.1,.3,.95],[.9,.3,.2]]); 
    v=v*d[:,None]
    for k in pl: k=k/np.linalg.norm(k); t=v@k; v-=np.maximum(t-.72,0)[:,None]*k*.85
    v=v*np.array([1.25,1,.72])*r+np.array([x,y,float(near(np.array(x),np.array(y)))+r*.18]); o.data.vertices.foreach_set('co',v.astype(np.float32).ravel()); o.data.materials.append(rk); [setattr(p_,'use_smooth',True) for p_ in o.data.polygons]
if 'near' in LAYER:
    ground('snow',-7.4,7.4,1.5,9.5,900,520,near,ms_)
    for a in((-1.75,5.3,.30,2.1),(-2.25,4.9,.17,5.2),(2.05,5.45,.34,7.7),(1.62,5.0,.13,3.1),(2.3,4.7,.10,9.4),(.18,5.3,.08,4.4)): rock(*a)
    with bpy.data.libraries.load(os.path.abspath(SRC)) as(a,b_): b_.objects=[o for o in a.objects if o=='Hero']
    src=b_.objects[0]; g=src.vertex_groups['weapon'].index; keep={v.index for v in src.data.vertices if any(q.group==g and q.weight>.9 for q in v.groups)}; me=src.data; P=np.array([v.co for v in me.vertices]); idx=sorted(keep); mp={k:i for i,k in enumerate(idx)}; F=[p for p in me.polygons if all(v in keep for v in p.vertices)]; uv=me.uv_layers[0].data
    s=bpy.data.meshes.new('sword'); Q=P[idx]; c=Q.mean(0); u,_,vt=np.linalg.svd(Q-c,full_matrices=False); ax,wd,th=vt; ax=ax if ax[1]<0 else -ax     # ax runs from hilt to tip
    L=np.stack([(Q-c)@wd,(Q-c)@np.cross(ax,wd),-(Q-c)@ax],1); L[:,2]-=L[:,2].min()
    s.from_pydata([tuple(v) for v in L],[],[[mp[v] for v in p.vertices] for p in F]); ul=s.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv',np.array([uv[i].uv for p in F for i in p.loop_indices],np.float32).ravel()); o=bpy.data.objects.new('sword',s); sc.collection.objects.link(o)
    m,nt=nodes('steel'); n=N(nt); p=n('BsdfPrincipled'); t=n('TexImage'); t.image=[i for i in bpy.data.images if i.size[0]>=1024 and 'texture' in i.name][0]; nt.links.new(t.outputs[0],p.inputs['Base Color']); p.inputs['Metallic'].default_value=.55; p.inputs['Roughness'].default_value=.32; nt.links.new(p.outputs[0],n('OutputMaterial').inputs[0]); s.materials.append(m)
    o.scale=(1.12,)*3; o.rotation_euler=(math.radians(-5),math.radians(9),math.radians(float(os.environ.get('SPIN','18')))); o.location=(SX-.055,SY,float(near(np.array(SX),np.array(SY)))-.34)
    m=o.modifiers.new('b','BEVEL'); m.width=.0015; m.segments=2; m.limit_method='ANGLE'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.location=(0,0,.62); cam.data.clip_end=9000; cam.data.angle=math.radians(40); cam.rotation_euler=(math.radians(91.6),0,0)
if 'near' in LAYER: cam.data.dof.use_dof=True; cam.data.dof.focus_distance=4.35; cam.data.dof.aperture_fstop=2.2
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); sc.collection.objects.link(sun); sun.data.energy=2.9 if 'far' in LAYER else 8.5; sun.data.color=(1,.60,.36); sun.data.angle=math.radians(1.2); sun.rotation_euler=Vector((.80,-.50,-.30)) if 'far' in LAYER else Vector((.86,-.42,-.27)).to_track_quat('-Z','Y').to_euler()
if 'near' in LAYER:
    f=bpy.data.objects.new('f',bpy.data.lights.new('f','AREA')); f.data.energy=110; f.data.size=2.2; f.data.color=(.62,.76,1); f.location=(2.6,.6,2.6); f.rotation_euler=(Vector((SX,SY,.6))-f.location).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(f)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=[x for x in nt.nodes if x.type=='BACKGROUND'][0]; bg.inputs[0].default_value=(.30,.38,.74,1); bg.inputs[1].default_value=.34 if 'far' in LAYER else .50
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.image_settings.color_depth='16'
f=f'{OUT}/{"_".join(LAYER)}.png'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); im=Image.open(f).convert('RGBA')
if 'far' in LAYER:
    a=np.asarray(im,float)/255; y,x=np.mgrid[0:H,0:W]; v=y/H; u=x/W; stops=[(0,(10,16,46)),(.14,(26,34,88)),(.27,(74,66,140)),(.37,(156,102,156)),(.46,(236,146,128)),(.56,(255,200,150))]; sky=np.stack([np.interp(v,[q[0] for q in stops],[q[1][k] for q in stops]) for k in range(3)],-1)/255
    cool=np.stack([np.interp(v,[0,.22,.46,.6],[q[k]/255 for q in((8,14,40),(24,36,88),(92,88,158),(150,124,176))]) for k in range(3)],-1); k_=np.clip((u-.15)/.75,0,1)[...,None]; k_=k_*k_*(3-2*k_); sky=sky*(1-k_*.8)+cool*k_*.8
    sky+=np.exp(-(((u-.13)/.34)**2+((v-.48)/.24)**2))[...,None]*np.array([.34,.20,.08])
    c=fbm(u*3.2+v*2.4+3,v*15+2,6); c=np.clip((c-.52)/.22,0,1)*np.exp(-((v-.32)/.13)**2); sky=sky*(1-c[...,None]*.5)+np.array([1,.66,.56])*c[...,None]*.5*(1-.55*k_)+np.array([.38,.36,.62])*c[...,None]*.5*.55*k_
    out=sky*(1-a[...,3:])+a[...,:3]*a[...,3:]; Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save(f'{OUT}/far.webp',quality=88,method=6)
else: im.save(f'{OUT}/near.webp',quality=88,method=6)
from bpy_extras.object_utils import world_to_camera_view as wv
print('done',LAYER,os.path.getsize(f'{OUT}/{LAYER[0]}.webp')//1024,'KB sword foot at',tuple(round(q,3) for q in wv(sc,cam,Vector((SX,SY,0)))))
