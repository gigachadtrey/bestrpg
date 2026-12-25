import bpy,sys,os,numpy as np
from mathutils import Vector,Matrix
from PIL import Image
import sculpt as K,paint as T
M=K.M; WHO=os.environ.get('WHO','hero'); HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
me=bpy.data.meshes.new('Hero'); me.from_pydata([tuple(v) for v in K.FINAL],[],M.f); ob=bpy.data.objects.new('Hero',me); sc.collection.objects.link(ob)
uvl=me.uv_layers.new(name='UVMap'); uvl.data.foreach_set('uv',np.array([c for f in T.UV for c in f],dtype=np.float32).ravel())
me.polygons.foreach_set('use_smooth',[not f for f in M.flat])
for n in K.BONES: ob.vertex_groups.new(name=n)
for i,w in enumerate(M.w):
    top=sorted(w.items(),key=lambda t:-t[1])[:4]; s=sum(x for _,x in top)
    for n,x in top: ob.vertex_groups[n].add([i],x/s,'REPLACE')
me.update(); bad=me.validate(verbose=False); print('validate changed:',bad)
# --- bake ambient occlusion with Cycles, then multiply into the hand painting
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=int(os.environ.get('AO','10'))
if sc.world is None: sc.world=bpy.data.worlds.new('W')
sc.world.light_settings.distance=.16
im=bpy.data.images.new('ao',T.SZ,T.SZ); mat=bpy.data.materials.new('Hero'); mat.use_nodes=True; nt=mat.node_tree
tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=im; nt.nodes.active=tx; me.materials.append(mat)
bpy.context.view_layer.objects.active=ob; ob.select_set(True); sc.render.bake.margin=4
bpy.ops.object.bake(type='AO')
ao=np.array(im.pixels[:]).reshape(T.SZ,T.SZ,4)[::-1,:,0]
col,ok,ID=T.paint()
a=np.clip(ao,0,1)**.8; a=.34+.66*a
mats=np.array([p['mat'] for p in M.parts]+['']); face=np.isin(mats[ID],['face']); a=np.where(face,.62+.38*a,a)
a=np.where(np.isin(mats[ID],['trouser','shirt','dpants','dshirt','mskirt','apron','vest']),.52+.48*a,a)
hipz=np.clip((T.raster()[0][...,2]-.74)/.10,0,1); a=np.where(np.isin(mats[ID],['trouser','dpants']),a*(1-hipz)+(.86+.14*a)*hipz,a)
nms=np.array([p['name'] for p in M.parts]+['']); a=np.where(np.isin(nms[ID],['skirt.L','skirt.R']),.60+.40*a,a)
a=np.where(np.isin(mats[ID],['hair','pale','skin','face']),.80+.20*a,a) if K.MAG else a      # her hood is only a guest: its shadow must not stay on her hair and face
warm=np.stack([a**.86,a,a**.94],-1); out=T.bleed(col*warm,ok)
out=np.clip(out*1.10,0,255).astype(np.uint8); Image.fromarray(out).save(HERE+f'/{WHO}_texture.png')
if os.environ.get('STILL')!='1':
    for k,p_ in enumerate(T.PALS[WHO][1:],1): T.PAL[0]=p_; c_,ok,_=T.paint(); Image.fromarray(np.clip(T.bleed(c_*warm,ok)*1.10,0,255).astype(np.uint8)).save(HERE+f'/{WHO}_{k}.jpg',quality=86)
nt.nodes.remove(tx); tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=bpy.data.images.load(HERE+f'/{WHO}_texture.png'); tx.image.pack()
bs=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; nt.links.new(tx.outputs[0],bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=1; bs.inputs['Specular IOR Level'].default_value=0
# --- armature
arm=bpy.data.armatures.new('Rig'); rig=bpy.data.objects.new('HeroRig',arm); sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
for n,(h,t,p) in K.BONES.items():
    b=arm.edit_bones.new(n); b.head=Vector(h); b.tail=Vector(t); b.use_deform=n!='root'
    if p: b.parent=arm.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
ob.parent=rig; md=ob.modifiers.new('Rig','ARMATURE'); md.object=rig; arm.display_type='STICK'; rig.show_in_front=True
if os.environ.get('STILL')!='1':
    import animate; animate.run(rig,sc)
bpy.ops.wm.save_as_mainfile(filepath=HERE+f'/{WHO}.blend')
bpy.ops.export_scene.gltf(filepath=HERE+f'/{WHO}.glb',export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_yup=True,export_optimize_animation_size=True)
print('glb',os.path.getsize(HERE+f'/{WHO}.glb')//1024,'KB')
