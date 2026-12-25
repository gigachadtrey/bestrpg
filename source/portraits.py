"""Talking portraits: WHO=dax [HOOD=up|down] python3 -B portraits.py <who.blend> <out.webp> <clip> [palette]
Five frames side by side: mouth closed, small, open, round, and eyes shut. The game shows the top of one frame and the bottom of another."""
import os,sys
os.environ.setdefault('SZ','2048'); os.environ['STILL']='1'
import bpy,numpy as np,math
from mathutils import Vector
from PIL import Image
import sculpt as K,paint as T
SRC,OUT,CLIP=sys.argv[1:4]; PALN=int(sys.argv[4]) if len(sys.argv)>4 else 0; W,H=400,460; TMP=f'/tmp/pt{os.getpid()}'
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(SRC)); sc=bpy.context.scene; ob=[o for o in bpy.data.objects if o.type=='MESH'][0]; rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; me=ob.data
assert len(me.vertices)==len(K.M.v),(len(me.vertices),len(K.M.v))
UV=np.array([c for f in T.UV for c in f],dtype=np.float32).ravel(); me.uv_layers[0].data.foreach_set('uv',UV)
T.PAL[0]=T.PALS[K.WHO][PALN]; ims=[]
BASE=[None]
def tex(m,b):      # only the face changes from frame to frame
    T.MOUTH[0]=m; T.BLINK[0]=b; col,ok,ID=T.paint()
    if BASE[0] is None: BASE[0]=col; T.ONLY.add('face')
    else: fm=np.isin(np.array([p['mat'] for p in K.M.parts]+[''])[ID],['face']); col=np.where(fm[...,None],col,BASE[0])
    p=f'{TMP}_{m}{b}.png'; Image.fromarray(np.clip(T.bleed(col,ok)*1.0,0,255).astype(np.uint8)).save(p); return bpy.data.images.load(p)
nt=me.materials[0].node_tree; tx=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0]; tx.interpolation='Cubic'
bs=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; bs.inputs['Roughness'].default_value=.62; bs.inputs['Specular IOR Level'].default_value=.18
nt.links.new(tx.outputs[0],bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=.16
act=bpy.data.actions[CLIP]; rig.animation_data_create(); rig.animation_data.action=act
if act.slots: rig.animation_data.action_slot=act.slots[0]
sc.frame_set(0)
if os.environ.get('HOOD'):
    for n,k in (dict(hood=1,shade=1,fringe=.01,cowl=.01) if os.environ['HOOD']=='up' else dict(hood=.01,shade=.01,fringe=1,cowl=1)).items(): rig.pose.bones[n].scale=(k,k,k)
bpy.context.view_layer.update(); pb=rig.pose.bones['head']; Q=pb.matrix@pb.bone.matrix_local.inverted()
rest=np.array([v.co for v in me.vertices]); g=ob.vertex_groups['head'].index
P=np.array(K.M.v); hd=[i for i,p in enumerate(P) if 1.50<p[2]<1.80 and any(q.group==g and q.weight>.5 for q in me.vertices[i].groups)]
F=[p for p in K.M.parts if p['name']=='head']; tt=(P[:,2]-K.CH)/K.HT
c0=rest[hd]; z0=np.percentile(rest[hd][:,2],50); face=Q@Vector((0,-.05,float(np.mean([rest[i][2] for i in hd if .3<tt[i]<.6]))))
f=(Q.to_3x3()@Vector((0,-1,0))); f.z=0; f.normalize(); a=math.radians(float(os.environ.get('AZ','-20'))); d=Vector((f.x*math.cos(a)-f.y*math.sin(a),f.x*math.sin(a)+f.y*math.cos(a),0))
S=float(os.environ.get('SPAN','.50')); DZ=float(os.environ.get('DZ','-.035')); at=face+Vector((0,0,DZ))-d*.03
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.angle=2*math.atan(S/2/1.9); cam.location=at+d*1.9+Vector((0,0,.05)); cam.rotation_euler=(at-cam.location).to_track_quat('-Z','Y').to_euler()
side=d.cross(Vector((0,0,1)))   # camera right is -side... picked by eye below
def light(p,e,c,s):
    L=bpy.data.objects.new('l',bpy.data.lights.new('l','AREA')); L.data.energy=e; L.data.color=c; L.data.size=s; sc.collection.objects.link(L); L.location=at+p; L.rotation_euler=(at-L.location).to_track_quat('-Z','Y').to_euler()
R=(-side).normalized(); U=Vector((0,0,1))
light(d*1.3+R*1.0+U*1.0,34,(1,.93,.84),.7); light(d*1.2-R*1.3+U*.1,9,(.72,.82,1),1.2); light(-d*1.0-R*.9+U*.7,46,(.70,.84,1),.5)
w=sc.world or bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]; bg.inputs[0].default_value=(.62,.66,.78,1); bg.inputs[1].default_value=.42
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=32; sc.cycles.use_denoising=True; sc.cycles.seed=1; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=100; sc.render.threads_mode='FIXED'; sc.render.threads=2
inhead=np.zeros(len(P),bool)
for i,p in enumerate(P): inhead[i]=-.03<tt[i]<.19 and p[1]<.0 and any(q.group==g and q.weight>.9 for q in me.vertices[i].groups) and abs(p[0])<.066
if os.environ.get('HOOD')=='up' or K.ELD: inhead[:]=False
k_=np.clip((-P[:,1]-.0)/.05,0,1)*inhead
for m,b in((0,0),(1,0),(2,0),(3,0),(0,1)):
    tx.image=tex(m,b); D=[0,.0025,.0065,.0045][m]
    v=rest.copy(); v[:,2]-=D*k_; me.vertices.foreach_set('co',v.ravel()); me.update()
    if ims: sc.render.use_border=True; sc.render.use_crop_to_border=False; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=.22,.78,.22,.80
    sc.render.filepath=f'{TMP}.png'; bpy.ops.render.render(write_still=True); im=Image.open(f'{TMP}.png').convert('RGBA'); bx=(int(W*.24),int(H*.22),int(W*.76),int(H*.76)); ims.append(im.copy() if not ims else (lambda o:(o.paste(im.crop(bx),bx[:2]),o)[1])(ims[0].copy()))
O=Image.new('RGBA',(W*5,H)); [O.paste(i,(W*k,0)) for k,i in enumerate(ims)]; O.save(OUT,quality=86,method=6)
fp=lambda t:None
from bpy_extras.object_utils import world_to_camera_view as wv
nz_=Q@Vector((0,-.09,float(np.mean([rest[i][2] for i in hd if .20<tt[i]<.36])))); print('split',round(1-wv(sc,cam,nz_).y,3),os.path.getsize(OUT))
