"""clipcheck.py [file.blend] -- how far the coat skirt sinks into the legs, per animation (real skinned mesh)."""
import bpy,sys,os,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.environ.get('SRC'): sys.path.insert(0,os.environ['SRC'])
import sculpt as K
bpy.ops.wm.open_mainfile(filepath=sys.argv[1] if len(sys.argv)>1 else HERE+'/hero.blend'); sc=bpy.context.scene
ob=bpy.data.objects['Hero'];rig=bpy.data.objects['HeroRig']; nm=[p['name'] for p in K.M.parts]
F=lambda f:[K.M.f[i] for i,p in enumerate(K.M.part) if f(nm[p])]
solids=[F(lambda n,k=k,s=s:n==f'{k}.{s}') for k in('leg','boot') for s in 'LR']
sk=np.array([(list(f)+[f[-1]])[:4] for f in F(lambda n:n.startswith('skirt') and 'rim' not in n)])
g=[(a,b) for a in(.0,.25,.5,.75,1.) for b in(.0,.25,.5,.75,1.)]
W=np.array([[(1-a)*(1-b),a*(1-b),a*b,(1-a)*b] for a,b in g])
def depth():
    e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); V=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',V); V=V.reshape(-1,3); e.to_mesh_clear()
    S=np.einsum('gk,fkc->fgc',W,V[sk]).reshape(-1,3); d=np.zeros(len(S))
    for f in solids:
        ix=np.unique(np.concatenate([np.array(x) for x in f])); lo,hi=V[ix].min(0),V[ix].max(0); near=np.where(((S>lo)&(S<hi)).all(1))[0]
        t=BVHTree.FromPolygons([Vector(v) for v in V],f)
        for i in near:
            p,n,_,q=t.find_nearest(Vector(S[i]))
            if (Vector(S[i])-p).dot(n)<0: d[i]=max(d[i],q)
    return d
if __name__=='__main__':
    tot=0
    for a in[x.name for x in bpy.data.actions]:
        act=bpy.data.actions[a]; rig.animation_data.action=act; rig.animation_data.action_slot=act.slots[0]; r=[]
        fr=range(0,int(act.frame_range[1])+1,2 if a!='Victory' else 4)
        for f in fr: sc.frame_set(f); r.append(depth())
        r=np.array(r); w=r.max(1); print(f'{a:8s} worst {r.max()*1000:5.1f} mm (frame {list(fr)[int(w.argmax())]:3d})   coat inside leg by >3mm: {(r>.003).mean()*100:5.2f}%   frames affected {(w>.003).mean()*100:3.0f}%')
