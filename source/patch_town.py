"""Small repairs on the baked village without baking it again (run once after town.py): the washing on the line shaded itself, and hidden step sides came out black."""
import json,sys,numpy as np
from PIL import Image
d=sys.argv[1]+'/'; J=json.load(open(d+'town.json')); B=bytearray(open(d+'town.bin','rb').read())
def A(k):
    o,t,n=J['at'][k]; return np.frombuffer(B,dtype=t,count=n,offset=o)
P=A('pos').reshape(-1,3)/J.get('ps',400); far=A('far'); U=A('uv2').reshape(-1,2); im=np.asarray(Image.open(d+'town_light.jpg').convert('L')).astype(float); H,W=im.shape
def box(a,b): return (far==0)&(P>=np.array(a)-1e-3).all(1)&(P<=np.array(b)+1e-3).all(1)&(U.min(1)<65535)
def flat(v):      # an evenly lit patch of brightness v
    from scipy.ndimage import uniform_filter
    m=uniform_filter(im,9); s=uniform_filter(im**2,9)-m**2; q=np.where(s<2,abs(m-v),1e9); y,x=np.unravel_index(q.argmin(),q.shape); return np.array([(x+.5)/W*65535,(y+.5)/H*65535]).astype('uint16')
m=box((17.27,2.0,2.0),(17.43,3.18,4.77)); U[m]=flat(92); print('washing',m.sum())
I=A('idx').reshape(-1,3); T=P[I]; k=(abs(T[...,0]-8.85)<.006).all(1)&(T[...,2]>-13.0).all(1)&(T[...,2]<-10.9).all(1)&(T[...,1]<1.02).all(1); v=np.unique(I[k]); U[v]=flat(125); print('step sides',k.sum())
if '-v' in sys.argv:
    m=box((8.4,-.1,-12.7),(10.8,1.05,-10.6)); u=U[m]/65535; print(np.c_[P[m],[im[min(int(b*H),H-1),min(int(a*W),W-1)] for a,b in u]].round(2)[np.argsort(P[m][:,0])][:70])
else: open(d+'town.bin','wb').write(B)
# no surface is ever pitch black: a floor for the light (the last corner stays black, leaves without baked light point there)
L=Image.open(d+'town_light.jpg').convert('RGB'); a=np.asarray(L).astype(float); keep=a[-24:,-24:].copy(); l=a.max(2,keepdims=True); a=np.where(l<50,np.array([42,46,54.])*(.75+.25*l/50)+a*.12,a); a[-24:,-24:]=keep
if '-v' not in sys.argv: Image.fromarray(np.clip(a,0,255).astype('uint8')).save(d+'town_light.jpg',quality=90); print('light floor set')
