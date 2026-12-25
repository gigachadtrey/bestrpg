"""WHO=dax python3 source/armcheck.py GetUp,Talk : can a real arm do this? For every frame, from the chest:
 roll  = how far the upper arm is turned about its own length from where it falls naturally (elbow behind). Inward is +; people manage about +80 / -90
 fore  = how far the forearm is twisted (about +-85)      wrist = how far the hand is bent against the forearm (about 75)      bend = elbow angle (180 straight)"""
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,sculpt as K,animate as A
from math import degrees
C=A.CLIPS
if K.DAX: import dax_moves as X; C=X.CLIPS
if K.KNI: import castle_moves as X; C=X.KNIGHT
if K.CAS or K.MOM: import home_moves as X; C=X.CLIPS
nz=lambda v:v/(np.linalg.norm(v)+1e-9); B=K.BONES
def swing(a,b,v):
    c=np.cross(a,b); d=np.dot(a,b); return v+np.cross(c,v)+np.cross(c,np.cross(c,v))/(1+d+1e-6)
def ang(ax,a,b): a=nz(a-ax*np.dot(a,ax)); b=nz(b-ax*np.dot(b,ax)); return degrees(np.arctan2(np.dot(ax,np.cross(a,b)),np.dot(a,b)))
def measure(q,mem):
    R,H=A.solve(q,mem); o={}
    for s,n in((1,'L'),(-1,'R')):
        Rc=R['chest'].T; M=np.diag([s,1,1]); g=lambda v:M@(Rc@v)
        sj,el,wr=H[f'upperarm.{n}'],H[f'forearm.{n}'],H[f'hand.{n}']; u=nz(g(el-sj)); d=nz(g(wr-el)); bend=180-degrees(np.arccos(np.clip(np.dot(u,d),-1,1)))
        apex=nz(nz(g(sj-el))*-1-0*u) ; ap=-(d-u*np.dot(d,u)); nt=swing(np.array([0,0,-1.]),u,np.array([0,1.,0])); roll=ang(u,nt,ap) if bend<172 else 0
        w,h,f,nn=K.handframe(s); Rh=R[f'hand.{n}']; hd=nz(g(Rh@h)); th=nz(g(Rh@f)); fl=-(u-d*np.dot(u,d)); neutral=-fl if bend<172 else None      # neutral grip: the thumb lies on the inner side of the elbow
        o[n]=(roll,ang(d,fl,th) if neutral is not None else 0,degrees(np.arccos(np.clip(np.dot(hd,d),-1,1))),bend)
    return o
if __name__=='__main__':
    for c in sys.argv[1].split(','):
        fr=C[c](); mem={}; r=[measure(q,mem) for q in fr]; st=int(os.environ.get('STEP','0'))
        for n in 'LR':
            a=np.array([x[n] for x in r]); print(f'{c:9s}{n} roll {a[:,0].min():5.0f}..{a[:,0].max():4.0f}  fore {a[:,1].min():5.0f}..{a[:,1].max():4.0f}  wrist {a[:,2].max():3.0f}  bend {a[:,3].min():3.0f}'+(f'  bad frames {[i for i in range(0,len(a),4) if not(-95<a[i,0]<85) or abs(a[i,1])>95 or a[i,2]>75]}'))
            if st: [print('   ',i,np.round(a[i]).astype(int).tolist()) for i in range(0,len(a),st)]
