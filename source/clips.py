"""WHO=dax ONLY=Combo,Waltz python3 source/clips.py : rebuilds only these moves of a character and puts them into raw/models (then run pack_models.py WHO)"""
import bpy,os,subprocess,sys
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,H+'/source');W=os.environ['WHO'];bpy.ops.wm.open_mainfile(filepath=f'{H}/{W}.blend');rig=bpy.data.objects['HeroRig']
rig.animation_data_clear()
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
import animate;animate.run(rig,bpy.context.scene);t=f'/tmp/clips_{W}.glb'
bpy.ops.export_scene.gltf(filepath=t,export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_yup=True,export_optimize_animation_size=True)
r=f'{H}/raw/models/{W}.glb';subprocess.run([sys.executable,H+'/source/graft.py',r,t,r+'.new',os.environ['ONLY']],check=True);os.replace(r+'.new',r);print('grafted',os.path.getsize(r))
