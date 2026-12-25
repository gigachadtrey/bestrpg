"""shot.py out.png  view,view...  [action:frame]  -- quick Cycles contact sheet"""
import bpy,sys,os,math
from mathutils import Vector
from PIL import Image
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.ops.wm.open_mainfile(filepath=HERE+'/'+os.environ.get('BLEND','hero.blend')); sc=bpy.context.scene
V={'fist':(-60,1.42,3,.85),'fistb':(30,1.42,3,.85),'fr':(0,1.3,4.2,2.1),'sd':(-75,1.3,4.2,2.1),'hnd':(-35,1.42,2,.8),'cast':(-40,1.25,6,3.5),'wq':(-40,.75,6,2.7),'ws':(-90,.75,6,2.7),'wf':(-15,.75,6,2.4),'whead':(-40,1.02,3,1.0),'wheadf':(-8,1.02,3,1.0),'full':(-30,.95,5,2.5),'fulls':(-90,.95,5,2.5),'mid':(-15,1.1,5,2.15),'midL':(50,1.1,5,2.15),'up':(-20,1.25,5,2.2),'upb':(155,1.25,5,2.2),'ups':(-100,1.25,5,2.2),'hipf':(-25,.85,3,1.25),'hipl':(50,.85,3,1.25),'hips':(-90,.85,3,1.25),'hipb':(150,.85,3,1.25),'front':(0,.9,3.6,1.95),'q':(-35,.9,3.6,1.95),'side':(-90,.9,3.6,1.95),'back':(180,.9,3.6,1.95),'bq':(145,.9,3.6,1.95),'ql':(40,.9,3.6,1.95),
'face':(0,1.67,1.2,.36),'fq':(-35,1.67,1.2,.36),'fql':(40,1.67,1.2,.36),'fs':(-90,1.67,1.2,.36),'fb':(160,1.67,1.2,.36),'chest':(-20,1.28,1.6,.7),'wide':(-30,.95,5,2.9),'wideL':(35,.95,5,2.9)}
sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.transparent_max_bounces=64; sc.cycles.use_denoising=False; sc.render.resolution_x=480; sc.render.resolution_y=620
sc.view_settings.view_transform='Standard'
w=sc.world or bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]; bg.inputs[0].default_value=(.42,.45,.5,1); bg.inputs[1].default_value=1
for m in bpy.data.materials:   # show it unlit, like the game texture
    nt=m.node_tree; tx=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0]; e=nt.nodes.new('ShaderNodeEmission'); o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; nt.links.new(tx.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0])
    if 'Wolf' in m.name:
        mx=nt.nodes.new('ShaderNodeMixShader'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); gt=nt.nodes.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.5; nt.links.new(tx.outputs[1],gt.inputs[0]); nt.links.new(gt.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'
rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ims=[]
jobs=[(v,a) for a in (sys.argv[3:] or [None]) for v in sys.argv[2].split(',')]
for v,a in jobs:
    if a:
        n,f=a.split(':'); act=bpy.data.actions[n]; rig.animation_data_create(); rig.animation_data.action=act
        if act.slots: rig.animation_data.action_slot=act.slots[0]
        sc.frame_set(int(f))
        if os.environ.get('HOOD'):
            for n,k in (dict(hood=1,shade=1,fringe=.01,cowl=.01) if os.environ['HOOD']=='up' else dict(hood=.01,shade=.01,fringe=1,cowl=1)).items(): rig.pose.bones[n].scale=(k,k,k)
    elif rig.animation_data: rig.animation_data.action=None; [setattr(b,'matrix_basis',b.matrix_basis.Identity(4)) for b in rig.pose.bones]; sc.frame_set(0)
    az,z,d,s=V[v]; ty=float(os.environ.get('TY','0'))*('head' in v); r=math.radians(az); cam.location=(math.sin(r)*d,ty-math.cos(r)*d,z); cam.rotation_euler=(Vector((0,ty,z))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.ortho_scale=s
    sc.render.filepath=f'/tmp/_s{os.getpid()}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(f'/tmp/_s{os.getpid()}.png').convert('RGB'))
c=min(4,len(ims)); W=Image.new('RGB',(480*c,620*((len(ims)+c-1)//c)))
for i,m in enumerate(ims): W.paste(m,(480*(i%c),620*(i//c)))
W.save(sys.argv[1])
