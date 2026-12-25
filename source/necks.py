"""Shorter necks. Every body here was sculpted with the same neck, and it was too long. This lowers the head (and all that hangs from it) onto the shoulders of a finished .glb: points, bones
and animations together. The neck tube itself stays where it is, so its open top ends up well inside the skull and never shows, whichever way the head turns. pack.py runs it."""
import json,struct
import numpy as np
DOWN={'hero':.018,'casual':.034,'dax':.040,'mage':.036,'mom':.034,'gal':.034,'elder':.036,'vendor':.036,'king':.014,'kid':.036}
T_={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};N_={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def shorten(b,d,log=print):
    n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=bytearray(b[28+n:])
    def arr(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];t=np.dtype(T_[a['componentType']]);k=N_[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride') or t.itemsize*k
        return np.ndarray((a['count'],k),t,B,o,(st,t.itemsize))
    nm=[x.get('name') for x in J['nodes']];H=nm.index('head');sk=J['skins'][0];jo=sk['joints'];fam=[];todo=[H]
    while todo: q=todo.pop();fam.append(q);todo+=J['nodes'][q].get('children',[])
    ib=arr(sk['inverseBindMatrices']);mat=lambda q:ib[jo.index(q)].reshape(4,4).T.astype(float)      # column-major in the file
    W0=np.linalg.inv(mat(nm.index('neck')))[:3,:3];loc=np.linalg.solve(W0,np.array([0,-d,0.]))
    up=np.eye(4);up[1,3]=d
    for q in fam:
        if q in jo: ib[jo.index(q)]=(mat(q)@up).T.reshape(16)
    J['nodes'][H]['translation']=[float(x) for x in np.array(J['nodes'][H]['translation'])+loc]
    seen=set()
    for a in J['animations']:
        for c in a['channels']:
            if c['target'].get('node')==H and c['target']['path']=='translation':
                o=a['samplers'][c['sampler']]['output']
                if o not in seen: seen.add(o);v=arr(o);v[:]=v+loc
    for m in J['meshes']:
        for p in m['primitives']:
            A=p['attributes'];P=arr(A['POSITION']);I=arr(A['JOINTS_0']);W=arr(A['WEIGHTS_0']).astype(float);W/=W.sum(1,keepdims=True)
            isf=np.isin(np.arange(len(jo)),[jo.index(q) for q in fam if q in jo]);w=(W*isf[I]).sum(1);wn=(W*(I==jo.index(nm.index('neck')))).sum(1)
            # islands of the mesh, joined where points share a place: the neck tube is the slim one that is part neck, part head
            _,wl=np.unique(np.round(P,4),axis=0,return_inverse=True);wl=wl.ravel();par=np.arange(wl.max()+1);F=wl[arr(p['indices']).ravel()].reshape(-1,3)
            while True:
                lo=par[F].min(1);q=par.copy()
                for k in range(3): np.minimum.at(q,F[:,k],lo)
                q=q[q]
                if (q==par).all(): break
                par=q
            isl=par[wl];tube=None
            for i in np.unique(isl[(wn>.3)&(w>.2)]):
                s=isl==i;e=np.ptp(P[s],axis=0)
                if w[s].max()>.99 and e[0]<.2 and e[2]<.2 and e[1]<.25: tube=s if tube is None else tube|s
            assert tube is not None,'no neck'
            old=P.copy();P[:,1]-=(d*np.where(tube,0,w)).astype('f4');log('   neck tube',int(tube.sum()),'points, top',round(float(old[tube,1].max()),3),'head lowered',d)
            acc=J['accessors'][A['POSITION']];acc['min']=[float(x) for x in P.min(0)];acc['max']=[float(x) for x in P.max(0)]
    s=json.dumps(J,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
    return struct.pack('<4sII',b'glTF',2,28+len(s)+len(B))+struct.pack('<I4s',len(s),b'JSON')+s+struct.pack('<I4s',len(B),b'BIN\0')+bytes(B)
def even_hem(b,log=print):
    """The hero's coat was cut with its left tail longer than the right, which read as a tear down the back. Takes the left side up to the length of the right one, a little more the lower down."""
    n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=bytearray(b[28+n:])
    def arr(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];t=np.dtype(T_[a['componentType']]);k=N_[a['type']];return np.ndarray((a['count'],k),t,B,v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride') or t.itemsize*k,t.itemsize))
    A=J['meshes'][0]['primitives'][0]['attributes'];P=arr(A['POSITION']);I=arr(A['JOINTS_0']);W=arr(A['WEIGHTS_0']).astype(float);W/=W.sum(1,keepdims=True);jo=[J['nodes'][q]['name'] for q in J['skins'][0]['joints']]
    side=lambda s:(W*np.isin(I,[i for i,q in enumerate(jo) if q.startswith('coat') and q.endswith(s)])).sum(1)>.05
    ang=np.abs(np.arctan2(P[:,0],-P[:,2]));L,R=side('L'),side('R')      # 0 at the middle of the back, growing towards the front
    bins=np.linspace(0,np.pi,25);mid=(bins[1:]+bins[:-1])/2
    def hem(m): q=np.array([P[m&(ang>=a-.10)&(ang<=c+.10),1].min() if (m&(ang>=a-.10)&(ang<=c+.10)).any() else np.nan for a,c in zip(bins,bins[1:])]);ok=~np.isnan(q);return np.interp(ang,mid[ok],q[ok])
    hl,hr=hem(L),hem(R);top=P[L,1].max();up=np.clip(hr-hl,0,.08)*np.clip((top-P[:,1])/(top-hl),0,1);P[L,1]+=up[L].astype('f4');log('   left tail raised by up to',round(float(up[L].max()),3))
    s=json.dumps(J,separators=(',',':')).encode();s+=b' '*(-len(s)%4);return struct.pack('<4sII',b'glTF',2,28+len(s)+len(B))+struct.pack('<I4s',len(s),b'JSON')+s+struct.pack('<I4s',len(B),b'BIN\0')+bytes(B)
